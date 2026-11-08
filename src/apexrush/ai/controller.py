import math

from panda3d.core import Vec3


class AIController:

    def __init__(
        self,
        game,
        car,
        waypoints,
        target_speed=28.0,
        waypoint_threshold=5.0,
        difficulty_settings=None,
        lane_offset=0.0
    ):
        self.game = game
        self.car = car
        self.initial_position = car.getPos()
        self.initial_heading = car.getH()
        self.waypoints = waypoints

        self.target_speed = target_speed
        self.waypoint_threshold = waypoint_threshold
        self.lookahead_points = 2
        self.lane_offset = lane_offset

        # Predictive traffic avoidance state.
        self.current_lane_offset = lane_offset
        self.avoidance_lane_change_rate = 4.0
        self.avoidance_lateral_clearance = 2.8

        self.speed = 0.0
        self.collision_slowdown_timer = 0.0
        self.collision_speed_limit = None
        self.finished = False
        self.race_started = False
        self.paused = False
        self.launch_delay = 0.0
        self.launch_delay_remaining = 0.0

        settings = difficulty_settings or {}

        self.acceleration = settings.get("acceleration", 12.0)
        self.braking = settings.get("braking", 24.0)
        self.max_steering = settings.get("max_steering", 140.0)
        self.steering_angle_scale = settings.get(
            "steering_angle_scale", 18.0
        )
        self.turn_thresholds = settings.get(
            "turn_thresholds", (60, 40, 25)
        )
        self.turn_speed_factors = settings.get(
            "turn_speed_factors", (0.55, 0.75, 0.90)
        )

        self.following_distance = settings.get(
            "following_distance", 15.0
        )
        self.minimum_following_distance = settings.get(
            "minimum_following_distance", 6.0
        )
        self.following_lateral_range = settings.get(
            "following_lateral_range", 3.6
        )
        self.following_speed_floor = settings.get(
            "following_speed_floor", 0.35
        )
        self.closing_speed_factor = settings.get(
            "closing_speed_factor", 0.45
        )
        self.traffic_reaction_time = settings.get(
            "traffic_reaction_time", 0.35
        )
        self.traffic_braking_factor = settings.get(
            "traffic_braking_factor", 0.75
        )

        self.current_waypoint = (
            waypoints.find_nearest_waypoint(car.getPos())
        )

        self.game.taskMgr.add(
            self.update,
            f"ai-controller-{id(self)}"
        )

    def start_race(self):
        self.launch_delay_remaining = self.launch_delay
        self.race_started = True

    def pause(self):
        if not self.finished:
            self.paused = True

    def resume(self):
        if not self.finished:
            self.paused = False

    def stop(self):
        self.finished = True
        self.speed = 0.0

    def destroy(self):
        self.game.taskMgr.remove(
            f"ai-controller-{id(self)}"
        )
        self.car.removeNode()

    def reset_race_state(self):
        self.speed = 0.0
        self.collision_slowdown_timer = 0.0
        self.collision_speed_limit = None
        self.finished = False
        self.race_started = False
        self.paused = False
        self.launch_delay_remaining = 0.0
        self.current_lane_offset = self.lane_offset

        self.car.setPos(self.initial_position)
        self.car.setH(self.initial_heading)

        self.current_waypoint = (
            self.waypoints.find_nearest_waypoint(
                self.car.getPos()
            )
        )

    def get_traffic_speed_limit(self):
        """Calculate a safe speed limit using every relevant vehicle ahead."""

        render = self.game.render
        candidates = []

        # Include the player car.
        controls = getattr(self.game, "controls", None)
        player_car = getattr(controls, "car", None)

        if player_car is not None and not getattr(controls, "finished", False):
            candidates.append((
                player_car,
                abs(getattr(controls, "speed", 0.0))
            ))

        # Include all other active AI cars.
        manager = getattr(self, "ai_manager", None)

        if manager is not None:
            for other_controller in manager.controllers:
                if other_controller is self:
                    continue

                if getattr(other_controller, "finished", False):
                    continue

                candidates.append((
                    other_controller.car,
                    abs(other_controller.speed)
                ))

        quat = self.car.getQuat(render)

        forward = quat.getForward()
        forward.z = 0

        if forward.lengthSquared() < 0.000001:
            return None

        forward.normalize()

        right = quat.getRight()
        right.z = 0

        if right.lengthSquared() < 0.000001:
            return None

        right.normalize()

        position = self.car.getPos(render)
        safest_speed_limit = None

        for other_car, other_speed in candidates:

            if other_car is self.car:
                continue

            delta = other_car.getPos(render) - position
            delta.z = 0

            longitudinal = delta.dot(forward)
            lateral = abs(delta.dot(right))

            if (
                longitudinal <= 0
                or longitudinal >= self.following_distance
                or lateral >= self.following_lateral_range
            ):
                continue

            # Calculate the usable gap to this vehicle.
            available_gap = (
                longitudinal - self.minimum_following_distance
            )

            # Calculate relative closing speed.
            closing_speed = max(
                0.0,
                self.speed - other_speed
            )

            # Reserve distance for reaction time.
            reaction_distance = (
                closing_speed * self.traffic_reaction_time
            )

            available_gap = max(
                0.0,
                available_gap - reaction_distance
            )

            # Estimate safe braking distance.
            weather = getattr(
                self.game,
                "weather_manager",
                None
            )

            ai_braking_factor = (
                weather.get_setting("ai_braking")
                if weather else 1.0
            )

            effective_braking = max(
                1.0,
                self.braking
                * ai_braking_factor
                * self.traffic_braking_factor
            )

            safe_closing_speed = math.sqrt(
                2.0 * effective_braking * available_gap
            )

            vehicle_speed_limit = (
                other_speed + safe_closing_speed
            )

            vehicle_speed_limit = max(
                0.0,
                min(self.target_speed, vehicle_speed_limit)
            )

            # The most restrictive vehicle determines our speed.
            if (
                safest_speed_limit is None
                or vehicle_speed_limit < safest_speed_limit
            ):
                safest_speed_limit = vehicle_speed_limit

        return safest_speed_limit

    def get_predictive_lane_offset(self, dt, lane_normal):
        """Select a safe lane using current and predicted traffic positions."""

        if lane_normal.lengthSquared() < 0.000001:
            return self.current_lane_offset

        lane_normal = Vec3(lane_normal)
        lane_normal.normalize()

        render = self.game.render
        position = self.car.getPos(render)

        quat = self.car.getQuat(render)

        forward = quat.getForward()
        forward.z = 0

        if forward.lengthSquared() < 0.000001:
            return self.current_lane_offset

        forward.normalize()

        vehicles = []

        # Include the active player vehicle and its current speed.
        controls = getattr(self.game, "controls", None)
        player_car = getattr(controls, "car", None)

        if (
            player_car is not None
            and player_car is not self.car
            and not getattr(controls, "finished", False)
        ):
            vehicles.append((
                player_car,
                getattr(controls, "speed", 0.0)
            ))

        # Include all other active AI vehicles.
        manager = getattr(self, "ai_manager", None)

        if manager is not None:
            for controller in manager.controllers:
                if controller is self or controller.finished:
                    continue

                vehicles.append((
                    controller.car,
                    controller.speed
                ))

        # Predict traffic positions at three short time intervals.
        prediction_times = (0.0, 0.35, 0.70)

        own_velocity = forward * self.speed

        predicted_vehicles = []

        for other_car, other_speed in vehicles:
            other_position = other_car.getPos(render)

            other_forward = other_car.getQuat(render).getForward()
            other_forward.z = 0

            if other_forward.lengthSquared() < 0.000001:
                continue

            other_forward.normalize()

            other_velocity = other_forward * other_speed

            future_positions = [
                other_position + other_velocity * prediction_time
                for prediction_time in prediction_times
            ]

            predicted_vehicles.append(future_positions)

        base_offset = self.lane_offset
        current_offset = self.current_lane_offset

        base_shift = base_offset - current_offset

        # Check whether traffic will occupy the original lane.
        base_lane_blocked = False

        for future_positions in predicted_vehicles:
            for prediction_time, other_position in zip(
                prediction_times,
                future_positions
            ):
                own_future_position = (
                    position + own_velocity * prediction_time
                )

                delta = other_position - own_future_position
                delta.z = 0

                longitudinal = delta.dot(forward)
                lateral = delta.dot(lane_normal)

                if (
                    -2.5 < longitudinal < self.following_distance + 5.0
                    and abs(lateral - base_shift)
                    < self.avoidance_lateral_clearance
                ):
                    base_lane_blocked = True
                    break

            if base_lane_blocked:
                break

        target_offset = base_offset

        if base_lane_blocked:
            alternatives = [
                base_offset - 3.0,
                base_offset + 3.0,
            ]

            safe_alternatives = []

            boundary = getattr(
                self.game,
                "track_boundary",
                None
            )

            for candidate_offset in alternatives:
                if abs(candidate_offset) > 4.5:
                    continue

                candidate_shift = (
                    candidate_offset - current_offset
                )

                candidate_position = (
                    position + lane_normal * candidate_shift
                )

                # Never choose a lane outside the usable track.
                if (
                    boundary is not None
                    and not boundary.is_car_position_valid(
                        self.car,
                        candidate_position
                    )
                ):
                    continue

                occupied = False

                # Check the candidate lane against predicted traffic.
                for future_positions in predicted_vehicles:
                    for prediction_time, other_position in zip(
                        prediction_times,
                        future_positions
                    ):
                        own_future_position = (
                            position + own_velocity * prediction_time
                        )

                        delta = other_position - own_future_position
                        delta.z = 0

                        longitudinal = delta.dot(forward)
                        lateral = delta.dot(lane_normal)

                        if (
                            -7.0 < longitudinal
                            < self.following_distance + 5.0
                            and abs(lateral - candidate_shift)
                            < self.avoidance_lateral_clearance
                        ):
                            occupied = True
                            break

                    if occupied:
                        break

                if not occupied:
                    safe_alternatives.append(candidate_offset)

            if safe_alternatives:
                target_offset = min(
                    safe_alternatives,
                    key=lambda value: abs(value - current_offset)
                )
            else:
                # Keep the current lane if neither alternative is safe.
                target_offset = current_offset

        # Smoothly transition between lanes.
        maximum_step = self.avoidance_lane_change_rate * max(0.0, dt)
        difference = target_offset - current_offset

        if abs(difference) <= maximum_step:
            self.current_lane_offset = target_offset
        else:
            self.current_lane_offset += (
                maximum_step if difference > 0 else -maximum_step
            )

        return self.current_lane_offset

    def update(self, task):

        if not self.race_started:
            self.speed = 0.0
            return task.cont

        if self.finished or self.paused:
            return task.cont

        dt = min(self.game.clock.getDt(), 0.05)

        if self.launch_delay_remaining > 0:
            self.launch_delay_remaining = max(
                0.0, self.launch_delay_remaining - dt
            )
            self.speed = 0.0
            return task.cont

        if self.collision_slowdown_timer > 0:
            self.collision_slowdown_timer = max(
                0.0, self.collision_slowdown_timer - dt
            )
            if self.collision_slowdown_timer <= 0:
                self.collision_speed_limit = None

        weather = getattr(
            self.game,
            "weather_manager",
            None
        )

        ai_speed_factor = (
            weather.get_setting("ai_speed")
            if weather else 1.0
        )

        ai_grip = (
            weather.get_setting("ai_grip")
            if weather else 1.0
        )

        ai_acceleration_factor = (
            weather.get_setting("ai_acceleration")
            if weather else 1.0
        )

        ai_braking_factor = (
            weather.get_setting("ai_braking")
            if weather else 1.0
        )

        effective_acceleration = (
            self.acceleration * ai_acceleration_factor
        )

        effective_braking = (
            self.braking * ai_braking_factor
        )

        position = self.car.getPos()

        # Advance through waypoints when they are reached.
        for _ in range(self.waypoints.count):

            current_target = self.waypoints.get_waypoint(
                self.current_waypoint
            )

            distance = (
                current_target - position
            ).length()

            if distance < self.waypoint_threshold:
                self.current_waypoint = (
                    self.current_waypoint + 1
                ) % self.waypoints.count
            else:
                break

        # Aim ahead instead of steering directly at the nearest point.
        target_index = (
            self.current_waypoint + self.lookahead_points
        ) % self.waypoints.count

        target = self.waypoints.get_waypoint(target_index)

        angle = (
            2.0 * math.pi * target_index
        ) / self.waypoints.count

        normal = Vec3(
            math.cos(angle) / self.waypoints.radius_x,
            math.sin(angle) / self.waypoints.radius_y,
            0.0
        )

        if normal.lengthSquared() > 0.000001:
            normal.normalize()

            effective_lane_offset = (
                self.get_predictive_lane_offset(dt, normal)
            )

            target = target + normal * effective_lane_offset

        direction = target - position

        desired_heading = math.degrees(
            math.atan2(-direction.x, direction.y)
        )

        current_heading = self.car.getH()

        angle_difference = (
            desired_heading - current_heading + 180
        ) % 360 - 180

        # Stronger steering response for smoother cornering.
        steering = max(
            -1.0,
            min(1.0, angle_difference / self.steering_angle_scale)
        )

        self.car.setH(
            current_heading
            + steering * self.max_steering * ai_grip * dt
        )

        # Reduce speed for sharp turns.
        turn_angle = abs(angle_difference)

        high_threshold, medium_threshold, low_threshold = self.turn_thresholds
        high_factor, medium_factor, low_factor = self.turn_speed_factors

        if turn_angle > high_threshold:
            turn_speed_factor = high_factor
        elif turn_angle > medium_threshold:
            turn_speed_factor = medium_factor
        elif turn_angle > low_threshold:
            turn_speed_factor = low_factor
        else:
            turn_speed_factor = 1.0

        desired_speed = (
            self.target_speed
            * ai_speed_factor
            * turn_speed_factor
        )

        traffic_speed_limit = self.get_traffic_speed_limit()

        if traffic_speed_limit is not None:
            desired_speed = min(
                desired_speed,
                traffic_speed_limit
            )

        if (
            self.collision_slowdown_timer > 0
            and self.collision_speed_limit is not None
        ):
            desired_speed = min(
                desired_speed, self.collision_speed_limit
            )

        # Weather-aware acceleration and braking.
        if self.speed < desired_speed:
            self.speed = min(
                desired_speed,
                self.speed + effective_acceleration * dt
            )
        else:
            self.speed = max(
                desired_speed,
                self.speed - effective_braking * dt
            )

        # Move car while respecting the track boundary.
        forward = self.car.getQuat().getForward()
        displacement = forward * self.speed * dt

        boundary = getattr(self.game, "track_boundary", None)

        if boundary:
            moved = boundary.move_car(self.car, displacement)

            movement_ratio = boundary.last_move_ratio

            if not moved:
                movement_ratio = 0.0

            speed_loss = 2.0 * dt * (1.0 - movement_ratio)
            self.speed *= max(0.0, 1.0 - speed_loss)

        else:
            self.car.setPos(
                position + displacement
            )

        return task.cont



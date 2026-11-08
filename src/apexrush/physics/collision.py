from panda3d.core import Vec3


class CollisionSystem:

    HALF_WIDTH = 1.25
    HALF_LENGTH = 2.20
    RELEASE_MARGIN = 0.35
    PUSH_DISTANCE = 0.18
    SPEED_RETAIN_FACTOR = 0.65
    SLOWDOWN_DURATION = 1.5
    MIN_OVERLAP_DEPTH = 0.15

    PAIR_COOLDOWN = 1.5
    SOUND_COOLDOWN = 1.5

    def __init__(self, game, player_car, ai_manager):

        self.game = game
        self.player_car = player_car
        self.ai_manager = ai_manager

        self.collision_sound = game.loader.loadSfx(
            "assets/audio/collision.wav"
        )

        print(
            "Collision sound loaded:",
            self.collision_sound is not None
        )

        if self.collision_sound:
            self.collision_sound.setVolume(0.75)

        self.active_collisions = set()
        self.last_pair_collision_time = {}
        self.last_collision_sound_time = -999999.0

        self.game.taskMgr.add(
            self.update,
            "collision-detection-update"
        )

        print("Collision System Initialized")

    def get_racers(self):

        racers = [
            ("PLAYER", self.player_car, self.game.controls)
        ]

        for index, (car, controller) in enumerate(
            zip(
                self.ai_manager.cars,
                self.ai_manager.controllers
            )
        ):
            racers.append(
                (f"AI {index + 1}", car, controller)
            )

        return racers

    def get_overlap_depth(self, car_a, car_b, margin=0.0):

        render = self.game.render

        position_a = car_a.getPos(render)
        position_b = car_b.getPos(render)

        delta = Vec3(
            position_b.x - position_a.x,
            position_b.y - position_a.y,
            0
        )

        quat_a = car_a.getQuat(render)
        quat_b = car_b.getQuat(render)

        right_a = quat_a.getRight()
        forward_a = quat_a.getForward()
        right_b = quat_b.getRight()
        forward_b = quat_b.getForward()

        minimum_overlap = float("inf")

        for axis in (
            right_a,
            forward_a,
            right_b,
            forward_b
        ):
            axis = Vec3(axis.x, axis.y, 0)

            if axis.lengthSquared() < 0.000001:
                continue

            axis.normalize()

            radius_a = (
                self.HALF_WIDTH * abs(right_a.dot(axis))
                + self.HALF_LENGTH * abs(forward_a.dot(axis))
            )

            radius_b = (
                self.HALF_WIDTH * abs(right_b.dot(axis))
                + self.HALF_LENGTH * abs(forward_b.dot(axis))
            )

            overlap = (
                radius_a
                + radius_b
                + margin
                - abs(delta.dot(axis))
            )

            if overlap < 0:
                return None

            minimum_overlap = min(
                minimum_overlap,
                overlap
            )

        if minimum_overlap == float("inf"):
            return None

        return minimum_overlap

    def is_overlapping(self, car_a, car_b, margin=0.0):

        return self.get_overlap_depth(
            car_a,
            car_b,
            margin
        ) is not None

    def move_safely(self, car, displacement):

        boundary = getattr(
            self.game,
            "track_boundary",
            None
        )

        if boundary:
            boundary.move_car(car, displacement)
        else:
            car.setPos(
                self.game.render,
                car.getPos(self.game.render) + displacement
            )

    def resolve_collision(self, racer_a, racer_b, now):

        name_a, car_a, controller_a = racer_a
        name_b, car_b, controller_b = racer_b

        collision_id = (name_a, name_b)

        previous_time = self.last_pair_collision_time.get(
            collision_id,
            -999999.0
        )

        if now - previous_time < self.PAIR_COOLDOWN:
            return False

        position_a = car_a.getPos(self.game.render)
        position_b = car_b.getPos(self.game.render)

        direction = Vec3(
            position_b.x - position_a.x,
            position_b.y - position_a.y,
            0
        )

        if direction.lengthSquared() < 0.000001:
            direction = car_a.getQuat(
                self.game.render
            ).getRight()
            direction.z = 0

        direction.normalize()

        push = direction * self.PUSH_DISTANCE

        self.move_safely(car_a, -push)
        self.move_safely(car_b, push)

        speed_a_before = controller_a.speed
        speed_b_before = controller_b.speed

        controller_a.speed *= self.SPEED_RETAIN_FACTOR
        controller_b.speed *= self.SPEED_RETAIN_FACTOR

        for controller in (controller_a, controller_b):
            current_timer = getattr(controller, 'collision_slowdown_timer', 0.0)
            current_limit = getattr(controller, 'collision_speed_limit', None)
            new_limit = abs(controller.speed)
            if current_timer > 0 and current_limit is not None:
                new_limit = min(current_limit, new_limit)
            controller.collision_speed_limit = new_limit
            controller.collision_slowdown_timer = self.SLOWDOWN_DURATION

        print(
            f"COLLISION SPEED: {name_a} "
            f"{speed_a_before:.2f} -> {controller_a.speed:.2f} | "
            f"{name_b} "
            f"{speed_b_before:.2f} -> {controller_b.speed:.2f}"
        )

        self.last_pair_collision_time[collision_id] = now

        if (
            self.collision_sound
            and now - self.last_collision_sound_time
            >= self.SOUND_COOLDOWN
        ):
            self.collision_sound.play()
            self.last_collision_sound_time = now
            print("COLLISION SOUND PLAYED")

        print(
            f"COLLISION: {name_a} <-> {name_b}"
        )

        return True

    def update(self, task):

        race_manager = getattr(
            self.game,
            "race_manager",
            None
        )

        if (
            race_manager is None
            or not race_manager.race_started
            or race_manager.paused
            or race_manager.race_finished
        ):
            self.active_collisions.clear()
            return task.cont

        now = task.time
        racers = self.get_racers()
        current_collisions = set()

        for index_a in range(len(racers)):

            racer_a = racers[index_a]
            controller_a = racer_a[2]

            if controller_a.finished:
                continue

            for index_b in range(index_a + 1, len(racers)):

                racer_b = racers[index_b]
                controller_b = racer_b[2]

                if controller_b.finished:
                    continue

                collision_id = (
                    racer_a[0],
                    racer_b[0]
                )

                was_active = (
                    collision_id in self.active_collisions
                )

                margin = (
                    self.RELEASE_MARGIN
                    if was_active else 0.0
                )

                overlap_depth = self.get_overlap_depth(
                    racer_a[1],
                    racer_b[1],
                    margin
                )

                if (
                    overlap_depth is not None
                    and (
                        was_active
                        or overlap_depth >= self.MIN_OVERLAP_DEPTH
                    )
                ):
                    current_collisions.add(collision_id)

                    if not was_active:
                        distance = (
                            racer_b[1].getPos(self.game.render)
                            - racer_a[1].getPos(self.game.render)
                        ).length()

                        print(
                            f"COLLISION DIAGNOSTIC: "
                            f"{racer_a[0]} <-> {racer_b[0]} | "
                            f"Distance: {distance:.2f} | "
                            f"Overlap: {overlap_depth:.3f}"
                        )

                        self.resolve_collision(
                            racer_a,
                            racer_b,
                            now
                        )

        self.active_collisions = current_collisions

        return task.cont


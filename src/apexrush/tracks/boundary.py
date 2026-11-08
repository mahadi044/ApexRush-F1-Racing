import math

from panda3d.core import Vec3


class TrackBoundary:
    """Track limits with smooth edge sliding and recovery movement."""

    OUTER_RX = 52.0
    OUTER_RY = 34.0
    INNER_RX = 38.0
    INNER_RY = 20.0

    HALF_WIDTH = 1.25
    HALF_LENGTH = 2.45
    SAFETY_MARGIN = 0.25

    def __init__(self, game):
        self.game = game
        self.edge_samples = []
        self.last_move_ratio = 1.0

        steps = (0.0, 0.25, 0.50, 0.75, 1.0)

        for t in steps:
            x = -self.HALF_WIDTH + 2 * self.HALF_WIDTH * t
            y = -self.HALF_LENGTH + 2 * self.HALF_LENGTH * t

            self.edge_samples.extend([
                (x, -self.HALF_LENGTH),
                (x, self.HALF_LENGTH),
                (-self.HALF_WIDTH, y),
                (self.HALF_WIDTH, y),
            ])

        self.edge_samples.append((0.0, 0.0))

        print("Track Boundary System Initialized")

    def move_car(self, car, displacement):
        """Move cars safely and recover gradually from track edges."""

        self.last_move_ratio = 0.0

        current = car.getPos(self.game.render)
        movement_length = displacement.length()

        if movement_length < 0.000001:
            return True

        current_valid = self.is_car_position_valid(car, current)

        # If any part of the car is outside the road, guide it
        # gradually toward the middle of the track.
        if not current_valid:
            radius = math.hypot(current.x, current.y)

            if radius < 0.001:
                return False

            inner, outer, cos_angle, sin_angle = (
                self.get_radial_limits(current.x, current.y)
            )

            middle_radius = (inner + outer) / 2.0

            if radius > middle_radius:
                recovery_direction = Vec3(
                    -cos_angle, -sin_angle, 0
                )
            else:
                recovery_direction = Vec3(
                    cos_angle, sin_angle, 0
                )

            recovery_direction.normalize()

            # Small correction per frame; never teleport the car.
            correction = recovery_direction * 0.22
            corrected_position = current + correction

            car.setPos(self.game.render, corrected_position)

            # Once the car footprint is back on the road,
            # allow its normal forward or reverse movement.
            if self.is_car_position_valid(car, corrected_position):
                destination = corrected_position + displacement

                if self.is_car_position_valid(car, destination):
                    car.setPos(self.game.render, destination)
                    self.last_move_ratio = 0.75
                    return True

            # Keep making gradual recovery progress instead of
            # locking the car at the boundary.
            self.last_move_ratio = 0.15
            return True

        # Normal movement when the current car position is valid.
        destination = current + displacement

        if self.is_car_position_valid(car, destination):
            car.setPos(self.game.render, destination)
            self.last_move_ratio = 1.0
            return True

        # At an edge, remove only the outward movement component.
        sliding = self.project_along_boundary(
            current,
            displacement
        )

        if sliding.lengthSquared() < 0.000001:
            return False

        fraction = self.find_valid_fraction(
            car,
            current,
            sliding
        )

        if fraction <= 0.001:
            return False

        actual_movement = sliding * fraction

        car.setPos(
            self.game.render,
            current + actual_movement
        )

        self.last_move_ratio = min(
            1.0,
            actual_movement.length() / movement_length
        )

        return True

    def get_radial_limits(self, x, y):
        angle = math.atan2(y, x)
        cos_angle = math.cos(angle)
        sin_angle = math.sin(angle)

        outer_radius = 1.0 / math.sqrt(
            (cos_angle / self.OUTER_RX) ** 2
            + (sin_angle / self.OUTER_RY) ** 2
        )

        inner_radius = 1.0 / math.sqrt(
            (cos_angle / self.INNER_RX) ** 2
            + (sin_angle / self.INNER_RY) ** 2
        )

        return inner_radius, outer_radius, cos_angle, sin_angle

    def project_along_boundary(self, position, displacement):
        """Remove only the outward component of movement."""

        x = position.x
        y = position.y
        radius = math.hypot(x, y)

        if radius < 0.001:
            return displacement

        inner, outer, cos_angle, sin_angle = (
            self.get_radial_limits(x, y)
        )

        outer_gap = outer - radius
        inner_gap = radius - inner

        if outer_gap <= inner_gap:
            # Outer edge: outward movement is forbidden.
            normal = Vec3(
                cos_angle * outer / (self.OUTER_RX ** 2),
                sin_angle * outer / (self.OUTER_RY ** 2),
                0
            )
        else:
            # Inner edge: inward movement is forbidden.
            normal = Vec3(
                -cos_angle * inner / (self.INNER_RX ** 2),
                -sin_angle * inner / (self.INNER_RY ** 2),
                0
            )

        if normal.lengthSquared() < 0.000001:
            return displacement

        normal.normalize()
        outward_amount = displacement.dot(normal)

        if outward_amount > 0:
            displacement = displacement - normal * outward_amount

        return displacement

    def find_valid_fraction(self, car, current, displacement):
        """Find the largest safe fraction of a movement."""

        low = 0.0
        high = 1.0
        best = 0.0

        for _ in range(14):
            middle = (low + high) / 2.0
            candidate = current + displacement * middle

            if self.is_car_position_valid(car, candidate):
                best = middle
                low = middle
            else:
                high = middle

        return best

    def recover_car(self, car):
        """Move a slightly misplaced car toward the road interior."""

        current = car.getPos(self.game.render)
        radius = math.hypot(current.x, current.y)

        if radius < 0.001:
            return False

        inner, outer, cos_angle, sin_angle = (
            self.get_radial_limits(current.x, current.y)
        )

        middle_radius = (
            inner + outer
        ) / 2.0

        direction = Vec3(cos_angle, sin_angle, 0)

        # Move toward the road's middle in small increments.
        for step in range(1, 31):
            distance = step * 0.1

            if radius > middle_radius:
                candidate = current - direction * distance
            else:
                candidate = current + direction * distance

            if self.is_car_position_valid(car, candidate):
                car.setPos(self.game.render, candidate)
                print("TRACK RECOVERY: Car returned toward road.")
                return True

        return False

    def is_point_on_track(self, x, y):
        radius = math.hypot(x, y)

        if radius < 0.001:
            return False

        inner, outer, _, _ = self.get_radial_limits(x, y)

        return (
            radius >= inner + self.SAFETY_MARGIN
            and radius <= outer - self.SAFETY_MARGIN
        )

    def is_car_position_valid(self, car, position):
        rotation = car.getQuat(self.game.render)

        for local_x, local_y in self.edge_samples:
            offset = rotation.xform(
                Vec3(local_x, local_y, 0)
            )

            world_x = position.x + offset.x
            world_y = position.y + offset.y

            if not self.is_point_on_track(world_x, world_y):
                return False

        return True

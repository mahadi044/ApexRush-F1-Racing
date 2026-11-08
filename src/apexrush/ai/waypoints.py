import math

from panda3d.core import Vec3


class RacingWaypoints:
    """
    Generates a closed-loop racing path
    for the current ApexRush oval circuit.
    """

    def __init__(self, radius_x=45.0, radius_y=27.0, count=64):
        self.radius_x = radius_x
        self.radius_y = radius_y
        self.count = count

        self.points = self.generate_waypoints()

    def generate_waypoints(self):
        points = []

        for i in range(self.count):
            angle = (2 * math.pi * i) / self.count

            x = self.radius_x * math.cos(angle)
            y = self.radius_y * math.sin(angle)

            points.append(Vec3(x, y, 0))

        return points

    def get_waypoint(self, index):
        return self.points[index % self.count]

    def get_next_waypoint(self, index):
        return self.get_waypoint(index + 1)

    def find_nearest_waypoint(self, position):
        nearest_index = 0
        nearest_distance = float("inf")

        for index, point in enumerate(self.points):
            distance = (
                (position.x - point.x) ** 2
                + (position.y - point.y) ** 2
            )

            if distance < nearest_distance:
                nearest_distance = distance
                nearest_index = index

        return nearest_index

    def get_all_waypoints(self):
        return self.points
    
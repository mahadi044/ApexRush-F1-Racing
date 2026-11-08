from apexrush.ai.controller import AIController
from apexrush.vehicles.car import create_f1_car
import math


class AIManager:

    DIFFICULTY_MULTIPLIERS = {
    "Easy": 0.90,
    "Medium": 1.10,
    "Hard": 1.30
}

    DIFFICULTY_SETTINGS = {
        "Easy": {
            "acceleration": 9.0,
            "braking": 20.0,
            "max_steering": 120.0,
            "steering_angle_scale": 22.0,
            "turn_thresholds": (48, 32, 20),
            "turn_speed_factors": (0.50, 0.70, 0.88),
            "following_distance": 17.0,
            "minimum_following_distance": 7.5,
            "following_lateral_range": 3.8,
            "following_speed_floor": 0.40,
            "closing_speed_factor": 0.55,
            "traffic_reaction_time": 0.45,
            "traffic_braking_factor": 0.75
        },
        "Medium": {
            "acceleration": 12.0,
            "braking": 24.0,
            "max_steering": 140.0,
            "steering_angle_scale": 18.0,
            "turn_thresholds": (60, 40, 25),
            "turn_speed_factors": (0.55, 0.75, 0.90),
            "following_distance": 15.0,
            "minimum_following_distance": 6.5,
            "following_lateral_range": 3.6,
            "following_speed_floor": 0.35,
            "closing_speed_factor": 0.45,
            "traffic_reaction_time": 0.35,
            "traffic_braking_factor": 0.80
        },
        "Hard": {
            "acceleration": 14.0,
            "braking": 27.0,
            "max_steering": 155.0,
            "steering_angle_scale": 16.0,
            "turn_thresholds": (68, 46, 28),
            "turn_speed_factors": (0.62, 0.82, 0.94),
            "following_distance": 14.0,
            "minimum_following_distance": 6.0,
            "following_lateral_range": 3.5,
            "following_speed_floor": 0.30,
            "closing_speed_factor": 0.35,
            "traffic_reaction_time": 0.25,
            "traffic_braking_factor": 0.85
        }
    }

    STARTING_GRID = [
        (38, -9, -0.42),
        (46, -9, -0.42),
        (33, -15, -0.42),
        (41, -15, -0.42),
        (27, -21, -0.42),
        (34, -21, -0.42)
    ]

    def __init__(
        self,
        game,
        waypoints,
        ai_count=6,
        difficulty="Medium"
    ):
        self.game = game
        self.waypoints = waypoints
        self.ai_count = ai_count
        self.difficulty = difficulty

        self.cars = []
        self.controllers = []

        self.create_opponents()

    def create_opponents(self):

        total_points = self.waypoints.count

        multiplier = self.DIFFICULTY_MULTIPLIERS[
            self.difficulty
        ]

        for i in range(self.ai_count):

            position = self.STARTING_GRID[i]

            car = create_f1_car(
                self.game.render,
                position=position
            )

            waypoint_index = (
                self.waypoints.find_nearest_waypoint(
                    car.getPos()
                )
            )

            angle = (
                2 * math.pi * waypoint_index
            ) / total_points

            heading = math.degrees(
                math.atan2(
                    self.waypoints.radius_x * math.sin(angle),
                    self.waypoints.radius_y * math.cos(angle)
                )
            )

            car.setH(heading)

            base_speed = 25.0 + (i % 3) * 2.0
            target_speed = base_speed * multiplier

            controller = AIController(
                self.game,
                car,
                self.waypoints,
                target_speed=target_speed,
                lane_offset=(-1.5 if i % 2 == 0 else 1.5),
                difficulty_settings=self.DIFFICULTY_SETTINGS[self.difficulty]
            )

            controller.launch_delay = i * 0.20
            controller.ai_manager = self

            self.cars.append(car)
            self.controllers.append(controller)

            print(
                f"AI Opponent {i + 1} Created | "
                f"Position: {position} | "
                f"Difficulty: {self.difficulty} | "
                f"Target Speed: {target_speed:.1f}"
            )

        print(
            f"AI Manager Initialized: "
            f"{self.ai_count} Opponents"
        )

    def configure(self, ai_count, difficulty):

        if ai_count not in (2, 4, 6):
            raise ValueError("AI count must be 2, 4, or 6.")

        if difficulty not in self.DIFFICULTY_MULTIPLIERS:
            raise ValueError("Invalid AI difficulty.")

        for controller in self.controllers:
            controller.destroy()

        self.cars.clear()
        self.controllers.clear()

        self.ai_count = ai_count
        self.difficulty = difficulty

        self.create_opponents()

        print(
            f"AI CONFIGURED: {ai_count} Opponents | "
            f"{difficulty} Difficulty"
        )



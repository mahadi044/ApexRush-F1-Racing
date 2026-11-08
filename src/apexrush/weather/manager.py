class WeatherManager:

    WEATHER_MODES = ("Dry", "Wet")

    SETTINGS = {
        "Dry": {
            "player_grip": 1.0,
            "player_braking": 1.0,
            "ai_speed": 1.0,
            "ai_grip": 1.0,
            "ai_acceleration": 1.0,
            "ai_braking": 1.0,
            "track_color": (0.12, 0.13, 0.15, 1.0),
        },
        "Wet": {
            "player_grip": 0.78,
            "player_braking": 0.78,
            "ai_speed": 0.82,
            "ai_grip": 0.82,
            "ai_acceleration": 0.78,
            "ai_braking": 0.78,
            "track_color": (0.075, 0.09, 0.12, 1.0),
        },
    }

    def __init__(self, mode="Dry"):
        self.mode = "Dry"
        self.set_weather(mode)

    def set_weather(self, mode):
        if mode not in self.WEATHER_MODES:
            raise ValueError(
                "Weather mode must be Dry or Wet."
            )

        self.mode = mode
        print(f"WEATHER SELECTED: {self.mode}")

    def get_setting(self, name):
        return self.SETTINGS[self.mode][name]

    @property
    def is_wet(self):
        return self.mode == "Wet"

    def reset(self):
        # Keep the selected weather when a race restarts.
        return self.mode

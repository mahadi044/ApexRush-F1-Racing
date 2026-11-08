from direct.gui.DirectGui import DirectFrame, DirectLabel, DirectButton


class MainMenu:

    def __init__(self, game, race_manager, hud):
        self.game = game
        self.race_manager = race_manager
        self.hud = hud
        self.frame = None

        self.selected_laps = 3
        self.ai_choices = [2, 4, 6]
        self.selected_ai_index = 2
        self.difficulty_choices = ["Easy", "Medium", "Hard"]
        self.selected_difficulty_index = 1

        self.weather_choices = ["Dry", "Wet"]
        self.selected_weather_index = 0

        self.game.title.hide()
        self.game.subtitle.hide()

        self.show_main_menu()

    def create_background(self):
        self.frame = DirectFrame(
            parent=self.game.aspect2d,
            frameColor=(0.015, 0.025, 0.045, 1),
            frameSize=(-1.78, 1.78, -1, 1),
            pos=(0, 0, 0)
        )

    def add_label(self, text, position, scale, color):
        return DirectLabel(
            parent=self.frame,
            text=text,
            text_fg=color,
            text_align=0,
            scale=scale,
            pos=position,
            frameColor=(0, 0, 0, 0)
        )

    def handle_button_click(self, text, command):
        print(f"MENU BUTTON CLICKED: {text}")
        command()

    def add_button(self, text, position, command):
        return DirectButton(
            parent=self.frame,
            text=text,
            text_fg=(1, 1, 1, 1),
            text_scale=1,
            scale=0.065,
            pos=position,
            command=lambda: self.handle_button_click(text, command),
            frameColor=(0.04, 0.16, 0.19, 1),
            frameSize=(-2.5, 2.5, -0.55, 0.55),
            relief=1
        )

    def clear_menu(self):
        if self.frame:
            self.frame.destroy()
            self.frame = None

    def show_main_menu(self):
        self.clear_menu()
        self.create_background()

        self.add_label(
            "APEXRUSH",
            (0, 0, 0.58),
            0.15,
            (0, 0.95, 0.8, 1)
        )

        self.add_label(
            "FORMULA RACING",
            (0, 0, 0.42),
            0.055,
            (0.85, 0.9, 0.95, 1)
        )

        self.add_label(
            "3 LAPS  |  7 DRIVERS  |  F1 CHAMPIONSHIP",
            (0, 0, 0.27),
            0.035,
            (0.65, 0.75, 0.85, 1)
        )

        self.add_button(
            "PLAY RACE",
            (0, 0, 0.08),
            self.show_race_setup
        )

        self.add_button(
            "CONTROLS",
            (0, 0, -0.12),
            self.show_controls
        )

        self.add_button(
            "EXIT GAME",
            (0, 0, -0.32),
            self.exit_game
        )

        self.add_label(
            "APEXRUSH F1 RACING",
            (0, 0, -0.78),
            0.035,
            (0.55, 0.6, 0.7, 1)
        )

    def show_controls(self):
        self.clear_menu()
        self.create_background()

        self.add_label(
            "GAME CONTROLS",
            (0, 0, 0.62),
            0.10,
            (0, 0.95, 0.8, 1)
        )

        controls = (
            "W / UP ARROW       Accelerate\n\n"
            "S / DOWN ARROW     Brake / Reverse\n\n"
            "A / LEFT ARROW     Turn Left\n\n"
            "D / RIGHT ARROW    Turn Right\n\n"
            "SPACE              Handbrake\n\n"
            "R                  Reset Car"
        )

        self.add_label(
            controls,
            (0, 0, 0.05),
            0.05,
            (0.9, 0.95, 1, 1)
        )

        self.add_button(
            "BACK TO MENU",
            (0, 0, -0.58),
            self.show_main_menu
        )

    def show_race_setup(self):

        self.clear_menu()
        self.create_background()

        self.add_label(
            "RACE SETUP",
            (0, 0, 0.65),
            0.12,
            (0, 0.95, 0.8, 1)
        )

        self.add_label(
            "CUSTOMIZE YOUR CHAMPIONSHIP",
            (0, 0, 0.48),
            0.045,
            (0.85, 0.9, 0.95, 1)
        )

        # Lap selection
        self.add_label(
            "LAP COUNT",
            (-0.65, 0, 0.23),
            0.055,
            (1, 1, 1, 1)
        )

        self.add_button(
            "<",
            (-0.25, 0, 0.23),
            lambda: self.change_laps(-1)
        )

        self.add_label(
            str(self.selected_laps),
            (0, 0, 0.23),
            0.06,
            (0, 0.95, 0.8, 1)
        )

        self.add_button(
            ">",
            (0.25, 0, 0.23),
            lambda: self.change_laps(1)
        )

        # AI opponent selection
        self.add_label(
            "AI OPPONENTS",
            (-0.65, 0, 0.02),
            0.055,
            (1, 1, 1, 1)
        )

        self.add_button(
            "<",
            (-0.25, 0, 0.02),
            lambda: self.change_ai_count(-1)
        )

        self.add_label(
            str(self.ai_choices[self.selected_ai_index]),
            (0, 0, 0.02),
            0.06,
            (0, 0.95, 0.8, 1)
        )

        self.add_button(
            ">",
            (0.25, 0, 0.02),
            lambda: self.change_ai_count(1)
        )

        # Difficulty selection
        self.add_label(
            "AI DIFFICULTY",
            (-0.65, 0, -0.19),
            0.055,
            (1, 1, 1, 1)
        )

        self.add_button(
            "<",
            (-0.25, 0, -0.19),
            lambda: self.change_difficulty(-1)
        )

        self.add_label(
            self.difficulty_choices[
                self.selected_difficulty_index
            ],
            (0, 0, -0.19),
            0.05,
            (0, 0.95, 0.8, 1)
        )

        self.add_button(
            ">",
            (0.25, 0, -0.19),
            lambda: self.change_difficulty(1)
        )

        # Weather selection
        self.add_label(
            "WEATHER",
            (-0.65, 0, -0.36),
            0.055,
            (1, 1, 1, 1)
        )

        self.add_button(
            "<",
            (-0.25, 0, -0.36),
            lambda: self.change_weather(-1)
        )

        self.add_label(
            self.weather_choices[self.selected_weather_index],
            (0, 0, -0.36),
            0.05,
            (0, 0.95, 0.8, 1)
        )

        self.add_button(
            ">",
            (0.25, 0, -0.36),
            lambda: self.change_weather(1)
        )

        self.add_button(
            "START RACE",
            (0, 0, -0.55),
            self.start_configured_race
        )

        self.add_button(
            "BACK TO MENU",
            (0, 0, -0.76),
            self.show_main_menu
        )

    def change_laps(self, direction):

        self.selected_laps = max(
            1,
            min(5, self.selected_laps + direction)
        )

        self.show_race_setup()

    def change_ai_count(self, direction):

        self.selected_ai_index = (
            self.selected_ai_index + direction
        ) % len(self.ai_choices)

        self.show_race_setup()

    def change_difficulty(self, direction):

        self.selected_difficulty_index = (
            self.selected_difficulty_index + direction
        ) % len(self.difficulty_choices)

        self.show_race_setup()

    def change_weather(self, direction):

        self.selected_weather_index = (
            self.selected_weather_index + direction
        ) % len(self.weather_choices)

        self.show_race_setup()

    def start_configured_race(self):

        ai_count = self.ai_choices[self.selected_ai_index]
        difficulty = self.difficulty_choices[
            self.selected_difficulty_index
        ]

        self.game.weather_manager.set_weather(
            self.weather_choices[self.selected_weather_index]
        )
        self.game.apply_weather_visuals()

        self.race_manager.configure_race(
            self.selected_laps,
            ai_count,
            difficulty
        )

        self.hud.reset_race_state()
        self.clear_menu()

        self.game.title.show()
        self.game.subtitle.show()

        self.hud.show()

        self.race_manager.start_countdown()


    def exit_game(self):
        self.game.userExit()


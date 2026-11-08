from direct.gui.DirectGui import DirectFrame, DirectLabel, DirectButton


class PauseMenu:

    def __init__(self, game, race_manager, hud, main_menu):
        self.game = game
        self.race_manager = race_manager
        self.hud = hud
        self.main_menu = main_menu
        self.frame = None

        self.game.accept("escape", self.toggle_pause)

    def toggle_pause(self):
        if self.race_manager.paused:
            self.resume_race()
            return

        if (
            self.race_manager.race_started
            and not self.race_manager.race_finished
        ):
            self.pause_race()

    def pause_race(self):
        self.race_manager.pause()

        if not self.race_manager.paused:
            return

        self.game.rain_effect.pause()
        self.hud.hide()
        self.show_pause_menu()

    def clear_menu(self):
        if self.frame is not None:
            self.frame.destroy()
            self.frame = None

    def show_pause_menu(self):
        self.clear_menu()

        self.frame = DirectFrame(
            parent=self.game.aspect2d,
            frameColor=(0.015, 0.025, 0.045, 0.96),
            frameSize=(-0.65, 0.65, -0.65, 0.65),
            pos=(0, 0, 0)
        )

        DirectLabel(
            parent=self.frame,
            text="RACE PAUSED",
            text_fg=(0.0, 0.9, 0.8, 1),
            text_scale=0.085,
            frameColor=(0, 0, 0, 0),
            pos=(0, 0, 0.40)
        )

        self.add_button("RESUME", 0.18, self.resume_race)
        self.add_button("RESTART RACE", -0.02, self.restart_race)
        self.add_button("MAIN MENU", -0.22, self.return_to_main_menu)

    def add_button(self, text, z_position, command):
        DirectButton(
            parent=self.frame,
            text=text,
            text_fg=(1, 1, 1, 1),
            text_scale=0.055,
            scale=1,
            frameColor=(0.04, 0.45, 0.42, 1),
            frameSize=(-0.38, 0.38, -0.065, 0.065),
            pos=(0, 0, z_position),
            command=command
        )

    def resume_race(self):
        self.clear_menu()
        self.race_manager.resume()

        if not self.race_manager.paused:
            self.hud.show()

            if self.game.weather_manager.is_wet:
                self.game.rain_effect.resume()

    def restart_race(self):
        self.clear_menu()

        # Keep rain disabled during the restart countdown.
        self.game.rain_effect.stop()

        self.race_manager.reset_race_state()
        self.hud.reset_race_state()

        self.game.title.show()
        self.game.subtitle.show()

        self.race_manager.start_countdown()

    def return_to_main_menu(self):
        self.clear_menu()

        self.race_manager.reset_race_state()
        self.hud.reset_race_state()
        self.hud.hide()
        self.game.rain_effect.stop()

        self.game.title.hide()
        self.game.subtitle.hide()

        self.main_menu.show_main_menu()


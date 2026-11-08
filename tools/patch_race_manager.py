from pathlib import Path

path = Path("src/apexrush/race/manager.py")
code = path.read_text(encoding="utf-8")

old = "import math\n"
new = "import math\nfrom direct.gui.OnscreenText import OnscreenText\n"
assert code.count(old) == 1
code = code.replace(old, new, 1)

old = """        self.race_finished = False

        self.add_racer("PLAYER", player_car, player_controls)
"""
new = """        self.race_finished = False
        self.player_controls = player_controls

        # Race countdown state
        self.race_started = False
        self.countdown_index = 0
        self.countdown_elapsed = 0.0
        self.go_display_timer = None

        self.countdown_values = ["3", "2", "1", "GO!"]
        self.countdown_sounds = [
            self.game.loader.loadSfx("assets/audio/countdown_3.wav"),
            self.game.loader.loadSfx("assets/audio/countdown_2.wav"),
            self.game.loader.loadSfx("assets/audio/countdown_1.wav"),
            self.game.loader.loadSfx("assets/audio/countdown_go.wav"),
        ]

        for sound in self.countdown_sounds:
            if sound:
                sound.setVolume(0.9)

        self.countdown_text = OnscreenText(
            text="3",
            pos=(0, 0),
            scale=0.22,
            fg=(1, 0.85, 0.1, 1),
            align=0,
            mayChange=True
        )

        self.play_countdown_step()

        self.add_racer("PLAYER", player_car, player_controls)
"""
assert code.count(old) == 1
code = code.replace(old, new, 1)

old = """    def get_track_angle(self, car):
"""
new = """    def play_countdown_step(self):

        value = self.countdown_values[self.countdown_index]
        self.countdown_text.setText(value)

        sound = self.countdown_sounds[self.countdown_index]

        if sound:
            sound.play()

        print("COUNTDOWN:", value)

        if value == "GO!":
            self.start_race()

    def start_race(self):

        if self.race_started:
            return

        self.race_started = True
        self.elapsed_time = 0.0
        self.go_display_timer = 0.0

        self.player_controls.start_race()

        for racer in self.racers:
            controller = racer["controller"]

            if controller is not None:
                controller.start_race()

        print("RACE STARTED! GOOD LUCK!")

    def get_track_angle(self, car):
"""
assert code.count(old) == 1
code = code.replace(old, new, 1)

old = """    def update(self, task):

        if self.race_finished:
            return task.done

        dt = min(self.game.clock.getDt(), 0.05)
        self.elapsed_time += dt

        for racer in self.racers:
"""
new = """    def update(self, task):

        if self.race_finished:
            return task.done

        dt = min(self.game.clock.getDt(), 0.05)

        # Countdown phase: keep all racers stationary
        if not self.race_started:

            self.countdown_elapsed += dt

            if self.countdown_elapsed >= 1.0:
                self.countdown_elapsed -= 1.0
                self.countdown_index += 1
                self.play_countdown_step()

            return task.cont

        # Keep GO visible briefly after the race starts
        if self.go_display_timer is not None:
            self.go_display_timer += dt

            if self.go_display_timer >= 0.8:
                self.countdown_text.destroy()
                self.go_display_timer = None

        self.elapsed_time += dt

        for racer in self.racers:
"""
assert code.count(old) == 1
code = code.replace(old, new, 1)

path.write_text(code, encoding="utf-8")
print("Race countdown integrated successfully!")

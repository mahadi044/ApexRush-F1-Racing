from direct.gui.OnscreenText import OnscreenText
from direct.gui.DirectGui import DirectFrame


class RacingHUD:

    def __init__(self, game, controls, race_manager):

        self.game = game
        self.controls = controls
        self.race_manager = race_manager
        self.leaderboard_shown = False

        self.speed_text = OnscreenText(
            text="000",
            pos=(1.15, -0.82),
            scale=0.12,
            fg=(0.0, 0.95, 0.8, 1),
            align=1,
            mayChange=True
        )

        self.speed_label = OnscreenText(
            text="KM/H",
            pos=(1.15, -0.91),
            scale=0.045,
            fg=(1, 1, 1, 1),
            align=1
        )

        self.lap_text = OnscreenText(
            text="LAP  1 / 3",
            pos=(-1.28, 0.65),
            scale=0.055,
            fg=(1, 1, 1, 1),
            align=0,
            mayChange=True
        )

        self.position_text = OnscreenText(
            text="POSITION  1 / 7",
            pos=(-1.28, 0.56),
            scale=0.045,
            fg=(0.0, 0.95, 0.8, 1),
            align=0,
            mayChange=True
        )

        self.gear_text = OnscreenText(
            text="N",
            pos=(0, -0.82),
            scale=0.12,
            fg=(1, 0.25, 0.15, 1),
            align=0,
            mayChange=True
        )

        self.timer_text = OnscreenText(
            text="TIME  00:00.00",
            pos=(1.25, 0.88),
            scale=0.045,
            fg=(1, 1, 1, 1),
            align=1,
            mayChange=True
        )

        self.race_status_text = OnscreenText(
            text="",
            pos=(0, 0.65),
            scale=0.09,
            fg=(0.0, 0.95, 0.8, 1),
            align=0,
            mayChange=True
        )

        self.leaderboard_frame = DirectFrame(
            parent=game.aspect2d,
            frameColor=(0.015, 0.025, 0.045, 0.96),
            frameSize=(-0.9, 0.9, -0.78, 0.78),
            pos=(0, 0, 0)
        )

        self.leaderboard_frame.hide()

        self.leaderboard_text = None

        self.hide()

        game.taskMgr.add(
            self.update,
            "racing-hud-update"
        )

        print("Live Racing HUD Initialized")

    def hide(self):

        self.speed_text.hide()
        self.speed_label.hide()
        self.lap_text.hide()
        self.position_text.hide()
        self.gear_text.hide()
        self.timer_text.hide()
        self.race_status_text.hide()

    def show(self):

        self.speed_text.show()
        self.speed_label.show()
        self.lap_text.show()
        self.position_text.show()
        self.gear_text.show()
        self.timer_text.show()
        self.race_status_text.show()

    def reset_race_state(self):
        if self.leaderboard_text is not None:
            self.leaderboard_text.destroy()
            self.leaderboard_text = None

        self.leaderboard_frame.hide()
        self.leaderboard_shown = False

        self.speed_text.setText("000")
        self.lap_text.setText(
            f"LAP  1 / {self.race_manager.total_laps}"
        )
        self.position_text.setText(
            f"POSITION  1 / {len(self.race_manager.racers)}"
        )
        self.gear_text.setText("N")
        self.timer_text.setText("TIME  00:00.00")
        self.race_status_text.setText("")

        self.show()
        print("HUD STATE RESET")

    def show_final_leaderboard(self):

        standings = self.race_manager.get_standings()

        winner = standings[0]

        lines = [
            "APEXRUSH - FINAL CLASSIFICATION",
            "",
            "POS    DRIVER          TIME          PTS",
            "-" * 43
        ]

        for racer in standings:

            position = racer["position"]
            name = racer["name"]
            finish_time = racer["finish_time"]
            points = racer["points"]

            lines.append(
                f"{position:>2}     {name:<12}    "
                f"{finish_time:>7.2f}s       {points:>2}"
            )

        lines.extend([
            "",
            f"WINNER: {winner['name']}",
            f"WINNER TIME: {winner['finish_time']:.2f}s",
            "",
            "ALL RACERS FINISHED!"
        ])

        self.leaderboard_text = OnscreenText(
            text="\n".join(lines),
            parent=self.game.aspect2d,
            pos=(-0.68, 0.48),
            scale=0.045,
            fg=(0.9, 0.95, 1, 1),
            align=0,
            mayChange=False
        )

        self.speed_text.hide()
        self.speed_label.hide()
        self.lap_text.hide()
        self.position_text.hide()
        self.gear_text.hide()
        self.timer_text.hide()
        self.race_status_text.hide()

        self.leaderboard_frame.show()
        self.leaderboard_shown = True

        print("Final Leaderboard Displayed")

    def update(self, task):

        if self.race_manager.race_finished:

            if not self.leaderboard_shown:
                self.show_final_leaderboard()

            return task.cont

        speed = abs(self.controls.speed) * 3.6
        self.speed_text.setText(f"{speed:03.0f}")

        if self.controls.speed > 0.5:

            gear = min(
                8,
                max(1, int(self.controls.speed / 5) + 1)
            )

            self.gear_text.setText(str(gear))

        elif self.controls.speed < -0.5:

            self.gear_text.setText("R")

        else:

            self.gear_text.setText("N")

        standings = self.race_manager.get_standings()

        player = next(
            racer for racer in self.race_manager.racers
            if racer["name"] == "PLAYER"
        )

        position = next(
            index + 1
            for index, racer in enumerate(standings)
            if racer["name"] == "PLAYER"
        )

        current_lap = min(
            player["laps"] + 1,
            self.race_manager.total_laps
        )

        self.lap_text.setText(
            f"LAP  {current_lap} / {self.race_manager.total_laps}"
        )

        self.position_text.setText(
            f"POSITION  {position} / {len(standings)}"
        )

        elapsed = self.race_manager.elapsed_time

        minutes = int(elapsed // 60)
        seconds = elapsed % 60

        self.timer_text.setText(
            f"TIME  {minutes:02d}:{seconds:05.2f}"
        )

        if player["finished"]:
            self.race_status_text.setText(
                "RACE FINISHED!"
            )

        return task.cont

from pathlib import Path
import shutil

path = Path("src/apexrush/race/manager.py")
backup = Path("src/apexrush/race/manager.py.before_music")

if backup.exists():
    raise SystemExit("Backup already exists. No changes made.")

shutil.copy2(path, backup)
source = path.read_text(encoding="utf-8")

old = '''        self.race_finished = False
        self.player_controls = player_controls

        # Race countdown state
'''

new = '''        self.race_finished = False
        self.player_controls = player_controls

        # Race background and celebration audio
        self.background_music = self.game.loader.loadSfx(
            "assets/audio/race_background.wav"
        )
        self.victory_sound = self.game.loader.loadSfx(
            "assets/audio/victory.wav"
        )
        self.podium_sound = self.game.loader.loadSfx(
            "assets/audio/podium.wav"
        )

        if self.background_music:
            self.background_music.setLoop(True)
            self.background_music.setVolume(0.22)

        if self.victory_sound:
            self.victory_sound.setVolume(0.8)

        if self.podium_sound:
            self.podium_sound.setVolume(0.8)

        # Race countdown state
'''

assert source.count(old) == 1, "Could not safely locate audio initialization point."
source = source.replace(old, new, 1)

old = '''        self.race_started = True
        self.elapsed_time = 0.0
        self.go_display_timer = 0.0

        self.player_controls.start_race()
'''

new = '''        self.race_started = True
        self.elapsed_time = 0.0
        self.go_display_timer = 0.0

        if self.background_music:
            self.background_music.play()

        self.player_controls.start_race()
'''

assert source.count(old) == 1, "Could not safely locate race start point."
source = source.replace(old, new, 1)

old = '''        self.race_finished = True

        print("\\n========== FINAL RACE RESULTS ==========")
'''

new = '''        self.race_finished = True

        # Stop racing music when the race ends
        if self.background_music:
            self.background_music.stop()

        # Victory sound only when the player wins
        if results and results[0]["name"] == "PLAYER":
            if self.victory_sound:
                self.victory_sound.play()

        print("\\n========== FINAL RACE RESULTS ==========")
'''

assert source.count(old) == 1, "Could not safely locate race finalization point."
source = source.replace(old, new, 1)

old = '''        print("========================================\\n")
        print("ALL RACERS FINISHED! RACE COMPLETE!")

    def get_standings(self):
'''

new = '''        print("========================================\\n")
        print("ALL RACERS FINISHED! RACE COMPLETE!")

        # Play podium fanfare after the final standings appear
        self.game.taskMgr.doMethodLater(
            1.5,
            self.play_podium_sound,
            "podium-celebration-delay"
        )

    def play_podium_sound(self, task):

        if self.podium_sound:
            self.podium_sound.play()

        return task.done

    def get_standings(self):
'''

assert source.count(old) == 1, "Could not safely locate podium sound insertion point."
source = source.replace(old, new, 1)

path.write_text(source, encoding="utf-8")
print("Race music and celebration audio integrated successfully!")
print("Backup created:", backup)

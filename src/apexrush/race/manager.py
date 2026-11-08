import math
from direct.gui.OnscreenText import OnscreenText


class RaceManager:

    TOTAL_LAPS = 3
    TRACK_RADIUS_X = 45.0
    TRACK_RADIUS_Y = 27.0
    START_LINE_Y = 0.0
    START_LINE_X_MIN = 38.0
    START_LINE_X_MAX = 52.0

    F1_POINTS = [25, 18, 15, 12, 10, 8, 6]

    def __init__(self, game, player_car, ai_manager, player_controls):

        self.game = game
        self.player_car = player_car
        self.ai_manager = ai_manager
        self.total_laps = self.TOTAL_LAPS
        self.elapsed_time = 0.0
        self.racers = []
        self.race_finished = False
        self.paused = False
        self.background_music_time = 0.0
        self.player_controls = player_controls
        self.first_finisher_sound_played = False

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
        self.race_started = False
        self.countdown_index = 0
        self.countdown_elapsed = 0.0
        self.countdown_active = False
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

        self.countdown_text.hide()

        self.rebuild_racers()

        self.game.taskMgr.add(
            self.update,
            "race-manager-update"
        )

        print("Race Manager Initialized")
        print(f"Total Racers: {len(self.racers)}")
        print(f"Race Distance: {self.total_laps} Laps")

    def reset_race_state(self):
        water_spray = getattr(self.game, 'water_spray', None)
        if water_spray is not None:
            water_spray.stop()
        # Stop any pending celebration and currently playing audio
        self.game.taskMgr.remove("podium-celebration-delay")

        for sound in [
            self.background_music,
            self.victory_sound,
            self.podium_sound,
            *self.countdown_sounds
        ]:
            if sound:
                sound.stop()

        # Restore every racer to its initial starting-grid transform
        for racer in self.racers:
            controller = racer["controller"]

            if controller is not None:
                controller.reset_race_state()

            position = racer["car"].getPos()
            angle = self.get_track_angle(racer["car"])

            racer["progress"] = self.get_signed_track_angle(angle)
            racer["last_angle"] = angle
            racer["last_position"] = (
                float(position.x),
                float(position.y)
            )
            racer["progress_since_line"] = 0.0
            racer["start_line_crossed"] = False
            racer["laps"] = 0
            racer["finished"] = False
            racer["finish_time"] = None
            racer["position"] = None
            racer["points"] = 0

        # Reset race state
        self.elapsed_time = 0.0
        self.race_started = False
        self.race_finished = False
        self.paused = False
        self.first_finisher_sound_played = False
        self.background_music_time = 0.0

        # Reset countdown
        self.countdown_index = 0
        self.countdown_elapsed = 0.0
        self.countdown_active = False
        self.go_display_timer = None

        if self.countdown_text:
            try:
                self.countdown_text.destroy()
            except Exception:
                pass

        self.countdown_text = OnscreenText(
            text="3",
            pos=(0, 0),
            scale=0.22,
            fg=(1, 0.85, 0.1, 1),
            align=0,
            mayChange=True
        )
        self.countdown_text.hide()

        # Clear collision history
        collision_system = getattr(self.game, "collision_system", None)
        if collision_system is not None:
            collision_system.active_collisions.clear()

        # Re-register the race task, including after a completed race
        self.game.taskMgr.remove("race-manager-update")
        self.game.taskMgr.add(
            self.update,
            "race-manager-update"
        )

        print("RACE STATE RESET")

    def start_countdown(self):
        if self.race_started or self.countdown_active:
            return

        self.countdown_active = True
        self.countdown_index = 0
        self.countdown_elapsed = 0.0
        self.countdown_text.show()
        self.play_countdown_step()

    def play_countdown_step(self):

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
        self.countdown_active = False
        self.elapsed_time = 0.0
        self.go_display_timer = 0.0

        # Start rain only when the actual race begins.
        if self.game.weather_manager.is_wet:
            self.game.rain_effect.resume()
        else:
            self.game.rain_effect.stop()

        self.game.water_spray.set_racers(self.racers)

        if self.game.weather_manager.is_wet:
            self.game.water_spray.start()
        else:
            self.game.water_spray.stop()

        if self.background_music:
            self.background_music.play()

        self.player_controls.start_race()

        for racer in self.racers:
            controller = racer["controller"]

            if controller is not None:
                controller.start_race()

        print("RACE STARTED! GOOD LUCK!")

    def pause(self):
        if not self.race_started or self.race_finished or self.paused:
            return

        self.paused = True
        self.game.water_spray.pause()
        self.player_controls.pause()

        for racer in self.racers:
            controller = racer["controller"]
            if controller is not None:
                controller.pause()

        if self.background_music:
            self.background_music_time = self.background_music.getTime()
            self.background_music.stop()

        print("RACE PAUSED")

    def resume(self):
        if not self.paused or self.race_finished:
            return

        self.paused = False
        if self.game.weather_manager.is_wet:
            self.game.water_spray.resume()
        else:
            self.game.water_spray.stop()
        self.player_controls.resume()

        for racer in self.racers:
            controller = racer["controller"]
            if controller is not None:
                controller.resume()

        if self.background_music:
            self.background_music.setTime(self.background_music_time)
            self.background_music.play()

        print("RACE RESUMED")

    def get_track_angle(self, car):

        position = car.getPos()

        normalized_x = position.x / self.TRACK_RADIUS_X
        normalized_y = position.y / self.TRACK_RADIUS_Y

        angle = math.atan2(normalized_y, normalized_x)

        return angle % (2 * math.pi)

    def get_signed_track_angle(self, angle):
        if angle > math.pi:
            return angle - (2 * math.pi)

        return angle

    def add_racer(self, name, car, controller=None):

        position = car.getPos()
        angle = self.get_track_angle(car)

        self.racers.append({
            "name": name,
            "car": car,
            "controller": controller,
            "progress": self.get_signed_track_angle(angle),
            "last_angle": angle,
            "last_position": (
                float(position.x),
                float(position.y)
            ),
            "progress_since_line": 0.0,
            "start_line_crossed": False,
            "laps": 0,
            "finished": False,
            "finish_time": None,
            "position": None,
            "points": 0
        })

    def rebuild_racers(self):

        self.racers.clear()

        self.add_racer(
            "PLAYER",
            self.player_car,
            self.player_controls
        )

        for index, (car, controller) in enumerate(
            zip(self.ai_manager.cars, self.ai_manager.controllers)
        ):
            self.add_racer(
                f"AI {index + 1}",
                car,
                controller
            )

        print(f"RACER LIST UPDATED: {len(self.racers)} Racers")

    def configure_race(self, total_laps, ai_count, difficulty):

        if not isinstance(total_laps, int) or not 1 <= total_laps <= 5:
            raise ValueError("Lap count must be between 1 and 5.")

        if self.race_started or self.countdown_active:
            raise RuntimeError("Race must be inactive before configuration.")

        if ai_count not in (2, 4, 6):
            raise ValueError("AI count must be 2, 4, or 6.")

        if difficulty not in self.ai_manager.DIFFICULTY_MULTIPLIERS:
            raise ValueError("Invalid AI difficulty.")

        self.ai_manager.configure(ai_count, difficulty)
        self.total_laps = total_laps
        self.rebuild_racers()
        self.reset_race_state()

        print(
            f"RACE CONFIGURED: {self.total_laps} Laps | "
            f"{ai_count} AI | {difficulty}"
        )

    def update_racer(self, racer):

        if racer["finished"]:
            return

        car = racer["car"]
        position = car.getPos()

        current_x = float(position.x)
        current_y = float(position.y)

        previous_x, previous_y = racer["last_position"]

        current_angle = self.get_track_angle(car)
        angle_difference = current_angle - racer["last_angle"]

        if angle_difference > math.pi:
            angle_difference -= 2 * math.pi
        elif angle_difference < -math.pi:
            angle_difference += 2 * math.pi

        racer["progress"] += angle_difference

        if racer["start_line_crossed"]:
            racer["progress_since_line"] += angle_difference

        racer["last_angle"] = current_angle

        crossed_forward = (
            previous_y < self.START_LINE_Y <= current_y
        )

        if crossed_forward:
            movement_y = current_y - previous_y

            if movement_y > 0:
                fraction = (
                    self.START_LINE_Y - previous_y
                ) / movement_y

                crossing_x = (
                    previous_x
                    + fraction * (current_x - previous_x)
                )

                inside_finish_line = (
                    self.START_LINE_X_MIN
                    <= crossing_x
                    <= self.START_LINE_X_MAX
                )

                boundary = getattr(self.game, "track_boundary", None)
                inside_track_at_crossing = (
                    boundary.is_point_on_track(
                        crossing_x,
                        self.START_LINE_Y
                    )
                    if boundary else True
                )

                if inside_finish_line and inside_track_at_crossing:

                    if not racer["start_line_crossed"]:
                        racer["start_line_crossed"] = True
                        racer["progress_since_line"] = 0.0

                        print(
                            f'{racer["name"]} crossed '
                            f'the start line. Lap timing started.'
                        )

                    else:
                        minimum_lap_progress = (
                            2.0 * math.pi - 0.5
                        )

                        if (
                            racer["progress_since_line"]
                            >= minimum_lap_progress
                        ):
                            racer["laps"] += 1
                            racer["progress_since_line"] = 0.0

                            print(
                                f'{racer["name"]} completed '
                                f'Lap {racer["laps"]}'
                            )

                            if racer["laps"] >= self.total_laps:
                                racer["finished"] = True
                                racer["finish_time"] = self.elapsed_time

                                if not self.first_finisher_sound_played:
                                    self.first_finisher_sound_played = True

                                    if self.victory_sound:
                                        self.victory_sound.play()

                                    print(
                                        "FIRST FINISHER! "
                                        "VICTORY SOUND PLAYED!"
                                    )

                                controller = racer["controller"]

                                if controller is not None:
                                    controller.stop()

                                print(
                                    f'{racer["name"]} FINISHED! '
                                    f'Time: {self.elapsed_time:.2f}s'
                                )

        racer["last_position"] = (
            current_x,
            current_y
        )

    def finalize_results(self):

        # Stop rain and water spray when the race is completed.
        self.game.rain_effect.stop()
        self.game.water_spray.stop()

        results = sorted(
            self.racers,
            key=lambda racer: racer["finish_time"]
        )

        for index, racer in enumerate(results):

            racer["position"] = index + 1

            if index < len(self.F1_POINTS):
                racer["points"] = self.F1_POINTS[index]

        self.race_finished = True

        # Stop racing music when the race ends
        if self.background_music:
            self.background_music.stop()

        print("\n========== FINAL RACE RESULTS ==========")

        for racer in results:
            print(
                f'{racer["position"]}. {racer["name"]} | '
                f'Time: {racer["finish_time"]:.2f}s | '
                f'Points: {racer["points"]}'
            )

        print("========================================\n")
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

        if self.race_finished:
            return sorted(
                self.racers,
                key=lambda racer: racer["position"]
            )

        return sorted(
            self.racers,
            key=lambda racer: (
                racer["laps"],
                racer["progress"]
            ),
            reverse=True
        )

    def update(self, task):

        if self.race_finished:
            return task.done

        if self.paused:
            return task.cont

        dt = min(self.game.clock.getDt(), 0.05)

        # Countdown phase: keep all racers stationary
        if not self.race_started:
            if self.countdown_active:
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
            self.update_racer(racer)

        if all(racer["finished"] for racer in self.racers):
            self.finalize_results()
            return task.done

        return task.cont

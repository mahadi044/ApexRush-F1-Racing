
class CarControls:

    def __init__(self, game, car):
        self.game = game
        self.car = car
        self.initial_position = car.getPos()
        self.initial_heading = car.getH()

        self.speed = 0.0
        self.collision_slowdown_timer = 0.0
        self.collision_speed_limit = None
        self.finished = False
        self.race_started = False
        self.paused = False

        self.max_speed = 38.0
        self.acceleration = 18.0
        self.braking = 35.0
        self.reverse_speed = 10.0
        self.steering_rate = 75.0

        # Engine audio
        self.engine_sound = game.loader.loadSfx(
            "assets/audio/engine.wav"
        )

        if self.engine_sound:
            self.engine_sound.setLoop(True)
            self.engine_sound.setVolume(0.12)
            self.engine_sound.setPlayRate(0.75)
            self.engine_sound.play()

        # Tire screech audio
        self.tire_sound = game.loader.loadSfx(
            "assets/audio/tire_screech.wav"
        )

        self.tire_sound_playing = False

        if self.tire_sound:
            self.tire_sound.setLoop(True)
            self.tire_sound.setVolume(0)

        self.keys = {
            "forward": False,
            "backward": False,
            "left": False,
            "right": False,
            "handbrake": False,
        }

        game.accept("w", self.set_key, ["forward", True])
        game.accept("w-up", self.set_key, ["forward", False])
        game.accept("arrow_up", self.set_key, ["forward", True])
        game.accept("arrow_up-up", self.set_key, ["forward", False])

        game.accept("s", self.set_key, ["backward", True])
        game.accept("s-up", self.set_key, ["backward", False])
        game.accept("arrow_down", self.set_key, ["backward", True])
        game.accept("arrow_down-up", self.set_key, ["backward", False])

        game.accept("a", self.set_key, ["left", True])
        game.accept("a-up", self.set_key, ["left", False])
        game.accept("arrow_left", self.set_key, ["left", True])
        game.accept("arrow_left-up", self.set_key, ["left", False])

        game.accept("d", self.set_key, ["right", True])
        game.accept("d-up", self.set_key, ["right", False])
        game.accept("arrow_right", self.set_key, ["right", True])
        game.accept("arrow_right-up", self.set_key, ["right", False])

        game.accept("space", self.set_key, ["handbrake", True])
        game.accept("space-up", self.set_key, ["handbrake", False])

        game.accept("r", self.reset_car)

        game.taskMgr.add(self.update, "car-control-update")

        print("Player Keyboard Controls Initialized")
        print("Engine Audio Initialized")
        print("Tire Screech Audio Initialized")

    def start_race(self):
        self.race_started = True

        if self.engine_sound and not self.finished and not self.paused:
            self.engine_sound.play()

    def pause(self):
        if self.paused or self.finished:
            return

        self.paused = True

        for key in self.keys:
            self.keys[key] = False

        if self.engine_sound:
            self.engine_sound.stop()

        if self.tire_sound:
            self.tire_sound.stop()

        self.tire_sound_playing = False

    def resume(self):
        if not self.paused or self.finished:
            return

        self.paused = False

        if self.engine_sound and self.race_started:
            self.engine_sound.play()

    def set_key(self, key, value):
        if self.race_started and not self.finished and not self.paused:
            self.keys[key] = value

    def update_engine_sound(self):
        if not self.engine_sound:
            return

        speed_ratio = min(abs(self.speed) / self.max_speed, 1.0)

        pitch = 0.75 + speed_ratio * 1.05
        self.engine_sound.setPlayRate(pitch)

        volume = 0.12 + speed_ratio * 0.38
        self.engine_sound.setVolume(volume)

    def update_tire_sound(self, steering):
        if not self.tire_sound:
            return

        speed_ratio = min(abs(self.speed) / self.max_speed, 1.0)

        # Tire screech during sharp turns or handbrake
        turning = abs(steering) > 0
        handbraking = self.keys["handbrake"]

        should_screech = (
            abs(self.speed) >= 8
            and (turning or handbraking)
        )

        if should_screech:
            if not self.tire_sound_playing:
                self.tire_sound.play()
                self.tire_sound_playing = True

            intensity = max(
                speed_ratio * (1.0 if turning else 0.0),
                speed_ratio * (1.0 if handbraking else 0.0)
            )

            volume = min(0.65, 0.15 + intensity * 0.5)
            pitch = 0.85 + speed_ratio * 0.4

            self.tire_sound.setVolume(volume)
            self.tire_sound.setPlayRate(pitch)

        else:
            if self.tire_sound_playing:
                self.tire_sound.stop()
                self.tire_sound_playing = False

    def stop(self):
        self.finished = True
        self.speed = 0.0

        for key in self.keys:
            self.keys[key] = False

        if self.engine_sound:
            self.engine_sound.stop()

        if self.tire_sound:
            self.tire_sound.stop()

        self.tire_sound_playing = False

    def reset_race_state(self):
        self.speed = 0.0
        self.collision_slowdown_timer = 0.0
        self.collision_speed_limit = None
        self.finished = False
        self.race_started = False
        self.paused = False

        for key in self.keys:
            self.keys[key] = False

        self.car.setPos(self.initial_position)
        self.car.setH(self.initial_heading)

        if self.engine_sound:
            self.engine_sound.stop()

        if self.tire_sound:
            self.tire_sound.stop()

        self.tire_sound_playing = False

    def reset_car(self):
        if self.finished or self.paused:
            return

        self.speed = 0.0
        self.collision_slowdown_timer = 0.0
        self.collision_speed_limit = None
        self.car.setPos(self.initial_position)
        self.car.setH(self.initial_heading)

        print("Car Reset")

    def update(self, task):

        if not self.race_started:
            self.speed = 0.0
            return task.cont

        if self.finished or self.paused:
            return task.cont

        dt = min(self.game.clock.getDt(), 0.05)

        if self.collision_slowdown_timer > 0:
            self.collision_slowdown_timer = max(
                0.0, self.collision_slowdown_timer - dt
            )
            if self.collision_slowdown_timer <= 0:
                self.collision_speed_limit = None

        weather = getattr(self.game, "weather_manager", None)
        grip = weather.get_setting("player_grip") if weather else 1.0
        braking_factor = weather.get_setting("player_braking") if weather else 1.0
        effective_acceleration = self.acceleration * grip
        effective_braking = self.braking * braking_factor
        effective_steering = self.steering_rate * grip
        if self.keys["forward"]:
            self.speed += effective_acceleration * dt
        elif self.keys["backward"]:
            if self.speed > 0:
                self.speed -= effective_braking * dt
            else:
                self.speed -= effective_acceleration * dt

        else:
            if self.speed > 0:
                self.speed = max(0, self.speed - 5 * dt)
            elif self.speed < 0:
                self.speed = min(0, self.speed + 5 * dt)

        if self.keys["handbrake"]:
            self.speed *= max(0, 1 - 5 * dt)

        if (
            self.collision_slowdown_timer > 0
            and self.collision_speed_limit is not None
        ):
            limit = self.collision_speed_limit
            self.speed = max(-limit, min(limit, self.speed))

        self.speed = max(
            -self.reverse_speed,
            min(self.max_speed, self.speed)
        )

        steering = 0

        if self.keys["left"]:
            steering += 1

        if self.keys["right"]:
            steering -= 1

        if abs(self.speed) > 0.5:
            direction = 1 if self.speed >= 0 else -1
            steering_factor = min(abs(self.speed) / 8, 1)

            self.car.setH(
                self.car.getH()
                + steering * effective_steering
                * steering_factor * direction * dt
            )

        forward = self.car.getQuat().getForward()
        displacement = forward * self.speed * dt

        boundary = getattr(self.game, "track_boundary", None)

        if boundary:
            moved = boundary.move_car(self.car, displacement)

            # Gradually reduce speed when the car is blocked or
            # forced to slide along the track edge.
            movement_ratio = boundary.last_move_ratio

            if not moved:
                movement_ratio = 0.0

            speed_loss = 2.0 * dt * (1.0 - movement_ratio)
            self.speed *= max(0.0, 1.0 - speed_loss)

        else:
            self.car.setPos(
                self.car.getPos() + displacement
            )

        self.update_engine_sound()
        self.update_tire_sound(steering)

        return task.cont



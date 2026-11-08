from panda3d.core import Vec3


class FollowCamera:

    def __init__(self, game, target):
        self.game = game
        self.target = target

        self.distance = 13.0
        self.height = 6.0
        self.smoothness = 5.0

        self.camera = game.camera

        game.taskMgr.add(
            self.update,
            "follow-camera-update"
        )

        print("Third-Person Follow Camera Initialized")

    def update(self, task):
        dt = min(self.game.clock.getDt(), 0.05)

        car_position = self.target.getPos()
        car_forward = self.target.getQuat().getForward()

        desired_position = (
            car_position
            - car_forward * self.distance
            + Vec3(0, 0, self.height)
        )

        current_position = self.camera.getPos()
        blend = min(1.0, self.smoothness * dt)

        new_position = current_position + (
            desired_position - current_position
        ) * blend

        self.camera.setPos(new_position)
        self.camera.lookAt(
            car_position + Vec3(0, 0, 1.2)
        )

        return task.cont

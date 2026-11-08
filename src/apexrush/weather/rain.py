import random

from panda3d.core import (
    ClockObject,
    Geom,
    GeomLines,
    GeomNode,
    GeomVertexData,
    GeomVertexFormat,
    GeomVertexWriter,
    TransparencyAttrib,
)


class RainEffect:

    def __init__(self, game, drop_count=120):
        self.game = game
        self.drop_count = drop_count

        self.drops = []
        self.node = None
        self.vertex_data = None

        self.active = False
        self.task_running = False
        self.task_name = "apexrush-rain-update"

        self.build_effect()

    def build_effect(self):
        self.vertex_data = GeomVertexData(
            "apexrush-rain-data",
            GeomVertexFormat.getV3(),
            Geom.UHDynamic
        )

        self.vertex_data.setNumRows(self.drop_count * 2)

        writer = GeomVertexWriter(
            self.vertex_data,
            "vertex"
        )

        lines = GeomLines(Geom.UHStatic)

        for index in range(self.drop_count):
            x = random.uniform(-12, 12)
            y = random.uniform(12, 25)
            z = random.uniform(-8, 10)
            speed = random.uniform(22, 35)

            self.drops.append([x, y, z, speed])

            writer.addData3(x, y, z)
            writer.addData3(x - 0.12, y, z - 1.1)

            lines.addVertices(index * 2, index * 2 + 1)

        lines.closePrimitive()

        geometry = Geom(self.vertex_data)
        geometry.addPrimitive(lines)

        rain_geometry = GeomNode("apexrush-rain")
        rain_geometry.addGeom(geometry)

        self.node = self.game.camera.attachNewNode(
            rain_geometry
        )

        self.node.setColor(0.72, 0.82, 1.0, 0.58)
        self.node.setTransparency(
            TransparencyAttrib.MAlpha
        )
        self.node.setDepthWrite(False)
        self.node.setLightOff(1)
        self.node.setRenderModeThickness(1.5)

        self.node.hide()

    def start(self):
        if self.node is None:
            return

        self.active = True
        self.node.show()

        if not self.task_running:
            self.game.taskMgr.add(
                self.update,
                self.task_name
            )
            self.task_running = True

    def pause(self):
        self.active = False

        if self.node is not None:
            self.node.hide()

        if self.task_running:
            self.game.taskMgr.remove(self.task_name)
            self.task_running = False

    def resume(self):
        self.start()

    def stop(self):
        self.pause()

    def update(self, task):
        if not self.active:
            return task.cont

        dt = min(
            ClockObject.getGlobalClock().getDt(),
            0.05
        )

        writer = GeomVertexWriter(
            self.vertex_data,
            "vertex"
        )

        for index, drop in enumerate(self.drops):
            x, y, z, speed = drop

            z -= speed * dt

            if z < -10:
                x = random.uniform(-12, 12)
                y = random.uniform(12, 25)
                z = random.uniform(8, 12)

            self.drops[index] = [x, y, z, speed]

            writer.setRow(index * 2)
            writer.setData3(x, y, z)

            writer.setRow(index * 2 + 1)
            writer.setData3(x - 0.12, y, z - 1.1)

        return task.cont

    def destroy(self):
        self.stop()

        if self.node is not None:
            self.node.removeNode()
            self.node = None

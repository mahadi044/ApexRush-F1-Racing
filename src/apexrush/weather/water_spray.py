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


class WaterSpraySystem:

    def __init__(self, game):
        self.game = game
        self.effects = []
        self.active = False
        self.task_running = False
        self.task_name = "apexrush-water-spray-update"

    def spawn_particle(self, index):
        side = -1 if index % 2 == 0 else 1

        return {
            "x": side * random.uniform(0.78, 1.0),
            "y": random.uniform(-1.85, -1.55),
            "z": random.uniform(0.40, 0.75),
            "vx": side * random.uniform(0.5, 1.8),
            "vy": -random.uniform(2.0, 5.0),
            "vz": random.uniform(0.3, 1.8),
            "life": random.uniform(0.15, 0.45),
        }

    def create_car_effect(self, car, controller):
        particle_count = 28

        vertex_data = GeomVertexData(
            "apexrush-water-spray-data",
            GeomVertexFormat.getV3(),
            Geom.UHDynamic
        )
        vertex_data.setNumRows(particle_count * 2)

        writer = GeomVertexWriter(vertex_data, "vertex")
        lines = GeomLines(Geom.UHStatic)
        particles = []

        for index in range(particle_count):
            particle = self.spawn_particle(index)
            particles.append(particle)

            writer.addData3(
                particle["x"],
                particle["y"],
                particle["z"]
            )
            writer.addData3(
                particle["x"],
                particle["y"],
                particle["z"]
            )
            lines.addVertices(index * 2, index * 2 + 1)

        lines.closePrimitive()

        geometry = Geom(vertex_data)
        geometry.addPrimitive(lines)

        geom_node = GeomNode("apexrush-water-spray")
        geom_node.addGeom(geometry)

        node = car.attachNewNode(geom_node)
        node.setColor(0.60, 0.78, 1.0, 0.62)
        node.setTransparency(TransparencyAttrib.MAlpha)
        node.setDepthWrite(False)
        node.setLightOff(1)
        node.setRenderModeThickness(2.0)
        node.hide()

        self.effects.append({
            "car": car,
            "controller": controller,
            "node": node,
            "vertex_data": vertex_data,
            "particles": particles,
        })

    def set_racers(self, racers):
        self.stop()

        for effect in self.effects:
            if not effect["node"].isEmpty():
                effect["node"].removeNode()

        self.effects.clear()

        for racer in racers:
            self.create_car_effect(
                racer["car"],
                racer["controller"]
            )

        print(f"WATER SPRAY EFFECTS CREATED: {len(self.effects)}")

    def start(self):
        if not self.effects:
            return

        self.active = True

        if not self.task_running:
            self.game.taskMgr.add(self.update, self.task_name)
            self.task_running = True

        print("WATER SPRAY SYSTEM STARTED")

    def pause(self):
        self.active = False

        for effect in self.effects:
            if not effect["node"].isEmpty():
                effect["node"].hide()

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

        dt = min(ClockObject.getGlobalClock().getDt(), 0.05)

        for effect in self.effects:
            car = effect["car"]
            controller = effect["controller"]
            node = effect["node"]

            if car.isEmpty() or node.isEmpty():
                continue

            speed = abs(getattr(controller, "speed", 0.0))

            if speed < 4.0:
                node.hide()
                continue

            node.show()
            speed_ratio = min(speed / 38.0, 1.0)

            writer = GeomVertexWriter(
                effect["vertex_data"],
                "vertex"
            )

            for index, particle in enumerate(effect["particles"]):
                particle["life"] -= dt

                if particle["life"] <= 0:
                    particle = self.spawn_particle(index)
                    effect["particles"][index] = particle
                else:
                    particle["x"] += particle["vx"] * dt * speed_ratio
                    particle["y"] += particle["vy"] * dt * speed_ratio
                    particle["z"] += particle["vz"] * dt
                    particle["vz"] -= 5.0 * dt

                x, y, z = particle["x"], particle["y"], particle["z"]

                writer.setRow(index * 2)
                writer.setData3(x, y, z)

                writer.setRow(index * 2 + 1)
                writer.setData3(
                    x - particle["vx"] * 0.025,
                    y - particle["vy"] * 0.025,
                    z - particle["vz"] * 0.025
                )

        return task.cont

    def destroy(self):
        self.stop()

        for effect in self.effects:
            if not effect["node"].isEmpty():
                effect["node"].removeNode()

        self.effects.clear()

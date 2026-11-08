from panda3d.core import (
    Geom,
    GeomNode,
    GeomTriangles,
    GeomVertexData,
    GeomVertexFormat,
    GeomVertexWriter,
)


def create_box(parent, name, position, size, color):
    node_data = GeomVertexData(
        name,
        GeomVertexFormat.getV3c4(),
        Geom.UHStatic
    )

    vertex_writer = GeomVertexWriter(node_data, "vertex")
    color_writer = GeomVertexWriter(node_data, "color")
    triangles = GeomTriangles(Geom.UHStatic)

    x, y, z = position
    sx, sy, sz = [value / 2 for value in size]

    faces = [
        [(-1,-1,-1), (1,-1,-1), (1,1,-1), (-1,1,-1)],
        [(-1,-1,1), (1,-1,1), (1,1,1), (-1,1,1)],
        [(-1,-1,-1), (1,-1,-1), (1,-1,1), (-1,-1,1)],
        [(-1,1,-1), (1,1,-1), (1,1,1), (-1,1,1)],
        [(-1,-1,-1), (-1,1,-1), (-1,1,1), (-1,-1,1)],
        [(1,-1,-1), (1,1,-1), (1,1,1), (1,-1,1)],
    ]

    for face in faces:
        base = vertex_writer.getWriteRow()

        for vx, vy, vz in face:
            vertex_writer.addData3(
                x + vx * sx,
                y + vy * sy,
                z + vz * sz
            )
            color_writer.addData4(*color)

        triangles.addVertices(base, base + 1, base + 2)
        triangles.addVertices(base, base + 2, base + 3)

    triangles.closePrimitive()

    geometry = Geom(node_data)
    geometry.addPrimitive(triangles)

    geom_node = GeomNode(name)
    geom_node.addGeom(geometry)

    result = parent.attachNewNode(geom_node)
    result.setTwoSided(True)
    result.setLightOff(1)

    return result


def create_f1_car(parent, position=(45, 0, 0)):
    car = parent.attachNewNode("apexrush-f1-car")
    car.setPos(*position)

    # Main chassis
    create_box(
        car, "main-chassis",
        (0, 0, 0.65),
        (1.35, 3.8, 0.35),
        (0.02, 0.65, 0.58, 1)
    )

    # Front nose
    create_box(
        car, "front-nose",
        (0, 1.65, 0.68),
        (0.65, 1.25, 0.25),
        (0.0, 0.85, 0.75, 1)
    )

    # Cockpit
    create_box(
        car, "cockpit",
        (0, 0.15, 0.98),
        (0.75, 1.15, 0.45),
        (0.08, 0.10, 0.14, 1)
    )

    # Driver helmet
    create_box(
        car, "driver-helmet",
        (0, 0.15, 1.28),
        (0.38, 0.38, 0.30),
        (0.95, 0.12, 0.08, 1)
    )

    # Front wing
    create_box(
        car, "front-wing",
        (0, 2.35, 0.45),
        (2.5, 0.28, 0.12),
        (0.9, 0.08, 0.08, 1)
    )

    # Rear wing
    create_box(
        car, "rear-wing",
        (0, -1.75, 1.05),
        (2.0, 0.25, 0.65),
        (0.9, 0.08, 0.08, 1)
    )

    # Four racing tyres
    for x in (-0.95, 0.95):
        for y in (-1.25, 1.25):
            create_box(
                car, "racing-tyre",
                (x, y, 0.48),
                (0.48, 0.85, 0.85),
                (0.025, 0.025, 0.03, 1)
            )

    # Side aerodynamic panels
    for x in (-0.72, 0.72):
        create_box(
            car, "side-panel",
            (x, -0.15, 0.55),
            (0.22, 1.45, 0.38),
            (0.85, 0.12, 0.06, 1)
        )

    print("ApexRush F1 Racing Car Created")

    return car

import math

from panda3d.core import (
    Geom,
    GeomNode,
    GeomTriangles,
    GeomVertexData,
    GeomVertexFormat,
    GeomVertexWriter,
    LineSegs,
)


def create_oval_ring(
    parent,
    outer_rx,
    outer_ry,
    inner_rx,
    inner_ry,
    z,
    color_function,
    segments=240,
    name="oval-ring",
):
    vertex_data = GeomVertexData(
        name,
        GeomVertexFormat.getV3c4(),
        Geom.UHStatic
    )

    vertex_writer = GeomVertexWriter(vertex_data, "vertex")
    color_writer = GeomVertexWriter(vertex_data, "color")

    triangles = GeomTriangles(Geom.UHStatic)

    for i in range(segments):
        angle1 = (2 * math.pi * i) / segments
        angle2 = (2 * math.pi * (i + 1)) / segments

        points = [
            (
                outer_rx * math.cos(angle1),
                outer_ry * math.sin(angle1),
                z
            ),
            (
                inner_rx * math.cos(angle1),
                inner_ry * math.sin(angle1),
                z
            ),
            (
                outer_rx * math.cos(angle2),
                outer_ry * math.sin(angle2),
                z
            ),
            (
                inner_rx * math.cos(angle2),
                inner_ry * math.sin(angle2),
                z
            ),
        ]

        base = i * 4

        for point in points:
            vertex_writer.addData3(*point)
            color_writer.addData4(*color_function(i))

        triangles.addVertices(base, base + 1, base + 2)
        triangles.addVertices(base + 2, base + 1, base + 3)

    triangles.closePrimitive()

    geometry = Geom(vertex_data)
    geometry.addPrimitive(triangles)

    node = GeomNode(name)
    node.addGeom(geometry)

    node_path = parent.attachNewNode(node)
    node_path.setTwoSided(True)
    node_path.setLightOff(1)

    return node_path


def build_circuit(parent):

    circuit = parent.attachNewNode("apexrush-circuit")

    # Main asphalt racing surface
    create_oval_ring(
        circuit,
        outer_rx=52,
        outer_ry=34,
        inner_rx=38,
        inner_ry=20,
        z=-0.38,
        color_function=lambda i: (0.12, 0.13, 0.15, 1),
        name="asphalt-road"
    )

    # Outer red-white racing kerbs
    create_oval_ring(
        circuit,
        outer_rx=55,
        outer_ry=37,
        inner_rx=52.2,
        inner_ry=34.2,
        z=-0.34,
        color_function=lambda i: (
            (0.9, 0.08, 0.08, 1)
            if (i // 6) % 2 == 0
            else (0.95, 0.95, 0.95, 1)
        ),
        name="outer-kerbs"
    )

    # Inner red-white racing kerbs
    create_oval_ring(
        circuit,
        outer_rx=37.8,
        outer_ry=19.8,
        inner_rx=35,
        inner_ry=17,
        z=-0.34,
        color_function=lambda i: (
            (0.9, 0.08, 0.08, 1)
            if (i // 6) % 2 == 0
            else (0.95, 0.95, 0.95, 1)
        ),
        name="inner-kerbs"
    )

    # White outer track boundary
    create_oval_ring(
        circuit,
        outer_rx=52.15,
        outer_ry=34.15,
        inner_rx=51.85,
        inner_ry=33.85,
        z=-0.32,
        color_function=lambda i: (1, 1, 1, 1),
        name="outer-boundary"
    )

    # White inner track boundary
    create_oval_ring(
        circuit,
        outer_rx=38.15,
        outer_ry=20.15,
        inner_rx=37.85,
        inner_ry=19.85,
        z=-0.32,
        color_function=lambda i: (1, 1, 1, 1),
        name="inner-boundary"
    )

    # Start and finish line
    start_line = LineSegs("start-finish-line")
    start_line.setThickness(4)
    start_line.setColor(1, 1, 1, 1)

    start_line.moveTo(38, 0, -0.29)
    start_line.drawTo(52, 0, -0.29)

    start_node = circuit.attachNewNode(start_line.create())
    start_node.setLightOff(1)

    print("ApexRush Racing Circuit Created")

    return circuit

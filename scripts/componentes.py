"""Gera os sólidos de Missão Artemis-Capivara em mm (STL) e m (glTF).

Execute com python scripts/componentes.py. A montagem usa o mesmo sistema de
coordenadas dos testes de interseção. A face inferior dos STLs fica em Z = 0.
"""

import itertools
import sys
from math import cos, pi, sin, sqrt
from pathlib import Path

import manifold3d as md
import numpy as np
import trimesh

OUT = Path(__file__).resolve().parents[1] / "site/modelos/pecas"
OUT.mkdir(parents=True, exist_ok=True)
M, C = md.Manifold, md.CrossSection
# Paleta dos materiais. O STL é neutro. A cor de cada face sobrevive às
# operações booleanas pelo ID do sólido que lhe deu origem.
PALETTE = {
    "marinho": "192B52",
    "ceu": "476C9E",
    "anil": "264879",
    "ouro": "EDAC48",
    "mel": "FFDA78",
    "ocre": "BF7834",
    "neve": "F8F5E9",
    "prata": "CCD5DF",
    "aco": "8096AC",
    "ferro": "3A526E",
    "grafite": "1B263A",
    "vidro": "66D9E1",
    "verde": "55B88C",
    "menta": "A9E8AF",
    "musgo": "245C54",
    "turquesa": "30C1CD",
    "gelo": "9FF5F3",
    "petroleo": "155C79",
    "lilas": "A184D5",
    "lavanda": "E3C2FC",
    "uva": "563A90",
    "terracota": "D56842",
    "rosa": "F7AAB7",
    "azul": "6497E5",
}
SECTORS = [
    ("estufa", "verde", "menta", "musgo"),
    ("mineracao", "turquesa", "gelo", "petroleo"),
    ("cristais", "lilas", "lavanda", "uva"),
    ("observatorio", "ouro", "mel", "ocre"),
]
materials = {}


def color(solid, key):
    painted = solid.as_original()
    materials[painted.original_id()] = np.array(list(bytes.fromhex(PALETTE[key])))
    return painted


def union(*items):
    return M.batch_boolean(items, md.OpType.Add)


def circle(r, n=64):
    return C.circle(r, n)


def poly(*points):
    return C.even_odd([points])


def rect(w, h):
    return C.square((w, h), center=True)


def rounded(w, h, r):
    return rect(w - 2 * r, h - 2 * r).offset(r, quality=32)


def capsule(a, b, r):
    return (circle(r, 24).translate(a) + circle(r, 24).translate(b)).hull()


def slab(c, z0, z1, key):
    return color(c.extrude(z1 - z0).translate((0, 0, z0)), key)


def cyl(r, z0, z1, key, n=64):
    return slab(circle(r, n), z0, z1, key)


def ring(r1, r2, z0, z1, key):
    return slab(circle(r2) - circle(r1), z0, z1, key)


def lathe(points, key, n=80):
    return color(poly(*points).revolve(n), key)


def move(part, x, y, z=0):
    return part.translate((x, y, z))


def turn(part, degrees):
    return part.rotate((0, 0, degrees))


def stl(name, shape):
    """Verifica a malha após quantização do STL binário em float32."""
    s = shape.as_original().simplify(0.001).remove_degenerates()
    assert s.status() == md.Error.NoError, (name, s.status())
    mesh = s.to_mesh()
    out = trimesh.Trimesh(mesh.vert_properties[:, :3], mesh.tri_verts)
    assert abs(out.bounds[0, 2]) < 0.002, (name, out.bounds)
    out.vertices[np.abs(out.vertices[:, 2]) < 0.002, 2] = 0
    out.apply_translation([-x for x in (*out.bounds.mean(axis=0)[:2], 0)])
    path = OUT / f"{name}.stl"
    out.export(path)
    loaded = trimesh.load_mesh(path)
    pieces = loaded.split(only_watertight=False)
    assert loaded.is_volume and len(pieces) == 1, (name, loaded.is_volume, [p.volume for p in pieces])
    assert loaded.area_faces.min() > 0, name
    print(f"{name:28s} {loaded.extents.round(2)!s:28s} {loaded.volume / 1000:7.2f} cm³", flush=True)


def game_asset(name, shapes):
    scene = trimesh.Scene()
    for label, shape in shapes.items():
        data = shape.calculate_normals(38).to_mesh()
        # Um vértice por normal e material. Cores lineares conforme glTF 2.0.
        for idx, ident in enumerate(data.run_original_id):
            if ident not in materials:
                raise KeyError((label, ident))
        run = np.repeat(np.array(data.run_original_id), np.diff(data.run_index))
        pairs, inverse = np.unique(
            np.column_stack((data.tri_verts.ravel(), run)), axis=0, return_inverse=True
        )
        vert = data.vert_properties[pairs[:, 0]]
        ids, which = np.unique(pairs[:, 1], return_inverse=True)
        rgb = np.array([materials[i] for i in ids]) / 255
        linear = np.where(rgb < 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
        mesh = trimesh.Trimesh(
            vertices=vert[:, [0, 2, 1]] * [0.001, 0.001, -0.001],
            faces=inverse.reshape((-1, 3)),
            process=False,
            vertex_normals=vert[:, [3, 5, 4]] * [1, 1, -1],
            vertex_colors=np.rint(255 * linear[which]).astype("uint8"),
        )
        scene.add_geometry(mesh, node_name=label, geom_name=label)
    target = OUT / (name + ".glb")
    target.write_bytes(scene.export(file_type="glb"))
    assert len(trimesh.load_scene(target).geometry) == len(shapes)


def verify_assembly(shapes):
    """Rejeita qualquer sobreposição de volume na posição encaixada."""
    all_items = list(shapes.items())
    for i, (a, sa) in enumerate(all_items):
        ba = np.array(sa.bounding_box()).reshape(2, 3)
        for b, sb in all_items[:i]:
            bb = np.array(sb.bounding_box()).reshape(2, 3)
            if (ba[1] <= bb[0]).any() or (bb[1] <= ba[0]).any():
                continue
            common = (sa ^ sb).volume()
            assert common < 1e-5, (a, b, common)


def star(r):
    return poly(
        *[
            (cos(i * pi / 5 + pi / 2) * k, sin(i * pi / 5 + pi / 2) * k)
            for i in range(10)
            for k in [r if i % 2 == 0 else r * 0.5]
        ]
    )


def bolt(r):
    return poly(
        (-0.02, 1), (0.65, 1), (0.06, 0.19), (0.65, 0.19), (-0.44, -1), (-0.08, -0.16), (-0.65, -0.16)
    ).scale((r, r))


def numeral(k):
    strokes = {
        1: [[(-3, 3.8), (0.7, 6.2), (0.7, -6)], [(-3, -6), (3.8, -6)]],
        2: [[(-3.8, 3), (-3, 5.2), (-1.2, 6.1), (1.6, 6.1), (3.8, 4.3), (3.8, 2), (-3.8, -5.9), (4, -5.9)]],
        3: [
            [
                (-3.6, 5.8),
                (3.9, 5.8),
                (-0.8, 0.4),
                (1.3, 0.4),
                (3.8, -1.3),
                (3.8, -4.2),
                (1.9, -5.9),
                (-1.2, -5.9),
                (-3.9, -4.5),
            ]
        ],
        4: [[(2, -6.1), (2, 6.1), (-4.8, -1.5), (4.5, -1.5)]],
    }
    lines = C()
    for stroke in strokes[k]:
        for a, b in itertools.pairwise(stroke):
            lines += capsule(a, b, 1.12)
    return lines


def die():
    # Cubo com 22 mm entre faces. Os recessos mantêm planos de apoio nas 6 faces.
    core = M.batch_hull(
        [M.sphere(3, 32).translate((x, y, z)) for x in (-8, 8) for y in (-8, 8) for z in (-8, 8)]
    )
    core = color(core, "ouro")
    deco = rounded(14.6, 14.6, 2.1)
    features = [
        (numeral(1), (90, 0, 0)),
        (numeral(2), (90, 0, 90)),
        (numeral(3), (90, 0, -90)),
        (numeral(4), (90, 0, 180)),
        (bolt(7.5), (180, 0, 0)),
        (star(8.25), (0, 0, 0)),
    ]
    for icon, rotation in features:
        inset = slab(deco, 10.78, 11.2, "marinho") + slab(icon.scale((0.90, 0.90)), 10.3, 11.15, "mel")
        core -= inset.rotate(rotation)
    return move(core, 0, 0, 11)


def coin():
    rim = poly(*[(9.15 * cos(i * pi / 3), 9.15 * sin(i * pi / 3)) for i in range(6)]).offset(
        0.85, quality=24
    )
    badge = slab(rim, 0, 3.2, "ouro")
    badge -= slab(rim.offset(-1.15), 2.8, 4, "mel")
    badge -= slab(star(6.75), 2, 3, "ocre")
    return badge


def small_items():
    for key, part in (("dado", die()), ("energia", coin())):
        stl(key, part)
        game_asset(key, {key: part})


# Foguete. O colar tem quatro lâminas. O anel superior passa pelo gargalo
# e repousa na canaleta. A folga é medida por lado, com o colar em repouso.
CLEARANCE = 0.25
BEAD = 6.45
SOCKET = 6 + CLEARANCE


def peg(z):
    collar = lathe(
        [(4.6, -0.5), (6, -0.5), (6, 5.25), (BEAD, 5.85), (BEAD, 6.4), (5.8, 7.2), (4.6, 7.2)], "aco"
    )
    cuts = slab(rect(17, 1.6) + rect(1.6, 17), -1, 8, "aco")
    return move(collar - cuts, 0, 0, z)


def receiver():
    r = BEAD + CLEARANCE
    return lathe(
        [
            (0, -1),
            (7, -1),
            (7, 0),
            (SOCKET, 0.8),
            (SOCKET, 5),
            (r, 5.6),
            (r, 6.8),
            (SOCKET, 7.4),
            (SOCKET, 7.8),
            (1.4, 12.8),
            (0, 12.8),
        ],
        "aco",
    )


def rivets(radius, height, count, tone="aco", size=0.65):
    pin = color(M.sphere(size, 16), tone)
    return union(*(turn(move(pin, radius, 0, height), a * 360 / count) for a in range(count)))


def first_module():
    nozzle = lathe(
        [(0, 0), (8.7, 0), (9.3, 0.6), (9.3, 2), (8.7, 2.6), (8.7, 4), (9.35, 4.6), (9.35, 7), (0, 7)],
        "ferro",
    )
    sleeve = lathe([(0, 6.5), (10, 6.5), (11.7, 8.3), (12, 11), (0, 11)], "ouro")
    body = lathe([(0, 10.7), (11.95, 10.7), (13.65, 18), (15.2, 26), (0, 26)], "neve")
    fin_profile = poly(
        (10, 9),
        (13, 8),
        (17, 7.7),
        (20.5, 6),
        (22.8, 2.5),
        (23.6, 0),
        (28.2, 0),
        (28.5, 4.5),
        (28.2, 8),
        (26.8, 12.7),
        (24.6, 16.4),
        (21.5, 19.6),
        (18, 22),
        (13.5, 24),
    )
    fin = slab(fin_profile, -2.05, 2.05, "anil").rotate((90, 0, 0))
    foot_stripe = slab(poly((22.8, 2.5), (28.6, 2.5), (28.6, 4), (21.8, 4)), -2.27, 2.27, "ouro").rotate(
        (90, 0, 0)
    )
    fins = [turn(fin + foot_stripe, a) for a in (0, 120, 240)]
    # A célula entra pela tubeira. O canal estreito para extração se abre
    # no centro do conector quando a base é removida do resto do foguete.
    cell_hole = lathe(
        [(0, -1), (6.6, -1), (6.6, 0), (5.75, 0.85), (5.75, 18.3), (2, 22.1), (2, 27), (0, 27)], "grafite"
    )
    return union(nozzle, sleeve, body, peg(26), rivets(11.83, 9.7, 12), *fins) - cell_hole


def second_module():
    body = lathe([(0, 0), (15.2, 0), (16.55, 9.5), (17.25, 18.5), (17.25, 21.6), (0, 21.6)], "neve")
    band = lathe([(15.4, 18), (17.5, 18), (17.9, 18.5), (17.9, 21.5), (17.5, 22), (0, 22), (0, 20)], "anil")
    vent = slab(rounded(4.5, 10, 1.9), 14.3, 17.85, "ferro")
    grill = union(
        *(move(slab(rounded(3.4, 1.1, 0.44), 17.6, 18.2, "prata"), 0, y) for y in (-2.9, -0.95, 0.95, 2.9))
    )
    vent = move((vent + grill).rotate((90, 0, 0)), 0, 0, 10.5)
    return (
        union(
            body, band, rivets(17.8, 20, 16, "prata"), peg(22), *(turn(vent, i * 60 + 30) for i in range(6))
        )
        - receiver()
    )


def third_module():
    body = lathe([(0, 0), (17.5, 0), (17.6, 1.3), (17.3, 9), (16.45, 16), (15.65, 20.3), (0, 20.3)], "neve")
    band = lathe([(0, 20), (15.9, 20), (16.25, 20.4), (15.75, 22.8), (15.3, 23), (0, 23)], "anil")
    frame = lathe([(0, 14.2), (7.1, 14.2), (7.45, 17.55), (6.55, 18.55), (0, 18.55)], "ouro")
    glass = lathe([(0, 18), (5.25, 18), (5.25, 18.6), (4.9, 19), (3.2, 19.4), (0, 19.5)], "anil")
    shine = slab(capsule((-2.65, 1.3), (-1.4, 2.55), 0.63), 19.2, 19.68, "vidro")
    port = union(frame, glass, shine, rivets(6.12, 18.5, 10, "neve", 0.45))
    port = move(port.rotate((90, 0, 0)), 0, 0, 10.1)
    return (
        union(
            body,
            band,
            peg(23),
            *(turn(port, i * 90) for i in range(4)),
            rivets(15.93, 21.4, 12, "prata", 0.48),
        )
        - receiver()
    )


def fourth_module():
    shell = lathe([(0, 0), (15.3, 0), (14.5, 4), (13.1, 8.5), (11.4, 12.5), (9.7, 16), (0, 16)], "neve")
    hat = lathe(
        [(0, 17.3), (8.92, 17.3), (7.6, 19.65), (6, 22), (4, 24.3), (2.2, 25.75), (1, 26.1), (0, 26.2)],
        "anil",
    )
    trim = lathe([(0, 15.45), (10.26, 15.45), (10.3, 16.05), (9.15, 18.2), (0, 18.2)], "ouro")
    return union(shell, trim, hat, rivets(14.84, 2.3, 12, "aco", 0.55)) - receiver()


def cell():
    body = cyl(4.9, 3.5, 14.5, "turquesa")
    end = lathe(
        [(0, 0), (5.1, 0), (5.5, 0.4), (5.5, 1.6), (5, 1.95), (5, 2.65), (5.5, 3), (5.5, 4), (0, 4)], "aco"
    )
    pulse = slab(bolt(3.55), 3.9, 5.15, "mel").rotate((90, 0, 0))
    return union(
        body,
        end,
        move(end.rotate((180, 0, 0)), 0, 0, 18),
        move(pulse, 0, 0, 9) ^ cyl(5.38, 5, 13, "mel"),
        cyl(5.08, 4.9, 5.7, "gelo"),
        cyl(5.08, 12.3, 13.1, "gelo"),
    )


def rocket():
    fuel = cell()
    stl("celula", fuel)
    game_asset("celula", {"Helio-3": fuel})
    shapes = {"celula": fuel}
    for name, part, z in (
        ("1-base", first_module(), 0),
        ("2-propulsor", second_module(), 26),
        ("3-cabine", third_module(), 48),
        ("4-ogiva", fourth_module(), 71),
    ):
        stl("foguete-" + name, part)
        shapes[name] = move(part, 0, 0, z)
    verify_assembly(shapes)
    # Até a ponta do raio em relevo deve passar pelo canal da tubeira.
    for delta in range(19):
        gap = shapes["1-base"].min_gap(move(fuel, 0, 0, -delta), .5)
        assert gap >= CLEARANCE - .002, ("celula", delta, gap)
    game_asset("foguete", shapes)


# Tabuleiro. O eixo +Y aponta para a Estufa. O núcleo toca diretamente
# as Estrelas. Cada trilha compartilha o centro e a normal do seu encaixe.
HEIGHT = 4.0
SEAM = 0.14  # Recuo por peça. Folga nominal de 0,28 mm.
STAR_Y = 94
APOTHEM = 23
BEGIN = STAR_Y + APOTHEM
LENGTH = 84
GOAL = BEGIN + 2 * LENGTH + 39
DOCK = 18.8
SOCKET_BASE = 2.3


def hexagon(a):
    return poly(*[(a * cos(i * pi / 3) * 2 / sqrt(3), a * sin(i * pi / 3) * 2 / sqrt(3)) for i in range(6)])


def connector(x, y, heading):
    # O pescoço ocupa os primeiros 3 mm e a cabeça prende no plano XY.
    head = circle(4.9, 48).translate((5.6, 0)) + rect(9, 6.4).translate((1.5, 0))
    return head.rotate(heading).translate((x, y))


def platform(shape, tint):
    shape = shape.offset(-SEAM, quality=24)
    assert len(shape.decompose()) == 1
    return slab(shape, 0, 2.6, "aco") + slab(shape, 2.4, HEIGHT, tint)


def crest(i):
    if i == 0:  # folhas
        leaf = circle(4.6).translate((4.55, 0)) ^ circle(4.6).translate((0, 4.55))
        leaf = leaf.scale((1.8, 1.8))
        return (
            leaf.translate((0.2, -0.5))
            + leaf.mirror((1, 0)).translate((-0.2, -3))
            + capsule((0, -8.2), (0, 1), 1)
        )
    if i == 1:  # engrenagem
        gear = circle(6.85)
        for angle in range(0, 180, 45):
            gear += rounded(18.75, 3.3, 0.55).rotate(angle)
        return gear - circle(3.5)
    if i == 2:  # cristal lapidado
        facet = poly((0, 9.7), (3.35, 3.1), (3.35, -3.1), (0, -9.7), (-3.35, -3.1), (-3.35, 3.1))
        edge = poly((3.4, 6.1), (7.8, 2.9), (7.8, -2.9), (3.4, -6.1), (4.75, -3), (4.75, 3))
        return facet + edge + edge.mirror((1, 0))
    if i == 3:  # planeta
        band = circle(1).scale((10.5, 4.4)) - circle(1).scale((8.95, 2.75))
        return ((circle(6.8) - rect(20, 1.5).translate((0, -0.95))) + band).rotate(29)
    raise ValueError(i)


def space(kind, sector=0, small=False):
    if kind == "raio":
        symbol, edge, body, cut = bolt(10.3), "ocre", "mel", "ocre"
    elif kind == "estrela":
        symbol, edge, body, cut = star(10.5), "ouro", "anil", "mel"
    elif kind == "cratera":
        symbol = (circle(8.9) - circle(6.9)) + circle(3.2).translate((-1.8, 1.7))
        symbol += circle(1.6).translate((3, -2.7))
        symbol += circle(1.0).translate((-2.4, -3.8))
        edge, body, cut = "grafite", "prata", "ferro"
    else:
        _, edge, body, cut = SECTORS[sector]
        symbol = crest(sector)
    radius = 12.25 if small else 16.45
    cap = cyl(radius, 3.8, 4.85, edge) + cyl(radius - 1.55, 4.65, 5.15, body)
    return cap - slab(symbol, 4.58, 5.45, cut)


def center():
    plan = circle(80, 160) ^ rect(142, 142)
    for a in range(0, 360, 90):
        plan += connector(71, 0, 0).rotate(a)
    plate = platform(plan, "prata")
    moon = (circle(9) - circle(8.15).translate((4.1, 2.5))) + star(3.75).translate((4.5, 3.3))
    pieces = [
        plate,
        cyl(51.4, 3.75, 6, "ferro", 128),
        cyl(48, 5.85, 6.65, "anil", 128),
        ring(48.8, 50.25, 5.8, 6.5, "aco"),
        cyl(13.6, 6.5, 7, "ouro"),
        cyl(12.45, 6.85, 7.5, "marinho") - slab(moon, 6.9, 8, "mel"),
    ]
    for i, (_, tint, _, _) in enumerate(SECTORS):
        dock = cyl(16.85, 6.5, 7.6, "neve") - ring(13.9, 15.5, 7.05, 8, tint)
        dock -= slab(crest(i).scale((0.85, 0.85)), 7, 8, tint)
        pieces.append(turn(move(dock, 0, 30.9), -90 * i))
        # Painéis alinhados com as diagonais da plataforma.
        pod = slab(rounded(36, 18.8, 4.2), 3.7, 7.6, "neve")
        pod += slab(rounded(31.4, 14.2, 2.8), 7.3, 8.2, "aco")
        for col in range(6):
            for row in (-1, 1):
                pod += move(slab(rounded(4.2, 5.4, 0.5), 8.05, 8.8, "anil"), (col - 2.5) * 5, row * 3.1)
        pieces.append(turn(move(pod, 0, 63), -90 * i - 45))
        ramp = slab(rounded(24, 16, 2), 3.9, 5.1, "ferro")
        for y in (-5.4, -2.7, 0, 2.7, 5.4):
            ramp += move(slab(rect(20, 1.45), 5, 5.6, "aco"), 0, y)
        pieces.append(turn(move(ramp, 0, 60.8), -90 * i))
        for side in (-1, 1):
            lamp = cyl(5.6, 3.8, 7, "neve") + cyl(4.4, 6.9, 7.6, "ferro")
            lamp += cyl(3.45, 7.55, 8.5, tint)
            pieces.append(turn(move(lamp, side * 20, 58.5), -90 * i))
    return union(*pieces)


def hub():
    plan = hexagon(APOTHEM)
    for angle in (30, 90, 150, 270):
        plan -= connector(APOTHEM, 0, 180).rotate(angle)
    return move(platform(plan, "prata") + space("estrela", small=True), 0, STAR_Y)


def curve_outline(path):
    edges = [[], []]
    for t in np.linspace(0, 1, 81):
        point, direction = path(t)
        normal = np.array([-direction[1], direction[0]]) / np.linalg.norm(direction)
        width = min(20.5, 11.25 + min(t, 1 - t) * 50)
        edges[0].append(point + normal * width)
        edges[1].append(point - normal * width)
    return poly(*(edges[0] + edges[1][::-1]))


def arm(t, second):
    s = 3 * t * t - 2 * t * t * t
    x = 14 * (1 - s if second else s)
    dx = (-1 if second else 1) * 84 * (t - t * t)
    return np.array([x, BEGIN + LENGTH * (second + t)]), np.array([dx, LENGTH])


def orbital(t):
    p = np.array([APOTHEM * sqrt(3) / 2, STAR_Y + APOTHEM / 2])
    q = p + 59 * np.array([sqrt(3) / 2, 0.5])
    a = 1 - t
    # Bézier cúbica simétrica. A tangente fecha a 90 graus na borda do hexágono.
    centerline = a**3 * p + 3 * t * a**2 * q + 3 * t * t * a * q[::-1] + t**3 * p[::-1]
    direction = a * a * (q - p) + 2 * t * a * (q[::-1] - q) + t * t * (p[::-1] - q[::-1])
    return centerline, direction


def trail_base(shape, sector):
    # Borda colorida sobre a pista de regolito.
    return platform(shape, SECTORS[sector][1]) + slab(shape.offset(-2, quality=24), 3.85, 4.2, "prata")


def radial(i, second):
    def path(t):
        return arm(t, second)

    plan = curve_outline(path)
    plan += connector(*path(0)[0], -90)
    end = path(1)[0]
    plan -= connector(*end, -90)
    types = ("cratera", "setor") if second else ("setor", "raio")
    trail = trail_base(plan, i)
    for t, typ in zip((0.207, 0.635), types):
        trail += move(space(typ, i), *path(t)[0])
    # Número no canto para identificar o setor em impressão monocromática.
    badge = slab(numeral(i + 1).scale((0.48, 0.48)), 3.55, 4.6, SECTORS[i][3])
    trail -= move(badge, *(path(0.43)[0] + [12, 0]))
    return trail


def orbit(i):
    plan = curve_outline(orbital)
    plan += connector(*orbital(0)[0], 210)
    plan += connector(*orbital(1)[0], 240)
    trail = platform(plan, "aco") + slab(plan.offset(-2, quality=24), 3.85, 4.2, "prata")
    for t, typ, sect in ((0.2, "setor", i), (0.5, "raio", i), (0.8, "setor", (i + 1) % 4)):
        trail += move(space(typ, sect), *orbital(t)[0])
    return trail


def mission(i):
    _, tint, light, shade = SECTORS[i]
    plan = hexagon(39) + connector(0, -39, -90)
    plate = platform(plan, tint) + slab(plan.offset(-2.2), 3.8, 4.5, light)
    plate += move(space("setor", i), 0, -16.5)
    # Berço Ø34,5 para o pé de Ø34 do marco. O ressalto fica fora da casa.
    plate += move(cyl(18.95, 4.25, 5, shade), 0, DOCK)
    plate -= move(cyl(17.25, SOCKET_BASE, 5.5, "aco"), 0, DOCK)
    for side in (-1, 1):
        marker = cyl(7.5, 4.4, 5.4, shade)
        marker -= slab(numeral(i + 1).scale((0.75, 0.75)), 4.8, 6, "neve")
        plate += move(marker, side * 29, 0)
        for y in (-12, 12):
            plate += move(cyl(1.7, 4.45, 5.15, tint), side * 28, y)
    return move(plate, 0, GOAL)


def check_board_seams(shapes):
    """Verifica os 24 encaixes planos na posição final, inclusive os dois de cada órbita."""
    sectors = [s[0] for s in SECTORS]
    for idx, current in enumerate(sectors):
        nxt = sectors[(idx + 1) % len(sectors)]
        path = [
            "base-central",
            "estrela-" + current,
            "trilha-a-" + current,
            "trilha-b-" + current,
            "missao-" + current,
        ]
        arc = ["estrela-" + current, "orbita-" + current, "estrela-" + nxt]
        for route in (path, arc):
            for x, y in itertools.pairwise(route):
                gap = shapes[x].min_gap(shapes[y], 0.5)
                assert abs(gap - SEAM * 2) < 0.001, (x, y, gap)


def board(include_markers=True):
    core = center()
    junction = hub()
    stl("base-central", core)
    stl("estrela", junction)
    shapes = {"base-central": core}
    for i, (name, *_) in enumerate(SECTORS):
        degrees = -i * 90
        shapes["estrela-" + name] = turn(junction, degrees)
        for prefix, part in (
            ("orbita", orbit(i)),
            ("trilha-a", radial(i, False)),
            ("trilha-b", radial(i, True)),
            ("missao", mission(i)),
        ):
            key = prefix + "-" + name
            stl(key, part)
            shapes[key] = turn(part, degrees)
        if include_markers:
            stand = landmark(i)
            stl("marco-" + name, stand)
            game_asset("marco-" + name, {name: stand})
            shapes["marco-" + name] = move(stand, 0, GOAL + DOCK, SOCKET_BASE).rotate((0, 0, degrees))
    assert len(shapes) == (25 if include_markers else 21)
    verify_assembly(shapes)
    check_board_seams(shapes)
    game_asset("tabuleiro", shapes)


# Marcos removíveis. Os quatro usam o mesmo pé chanfrado Ø34 × 3,5 mm.
def pedestal(i):
    foot = lathe([(0, 0), (16.5, 0), (17, 0.5), (17, 2.65), (16.15, 3.5), (0, 3.5)], "aco")
    return foot + cyl(15.6, 3.4, 3.95, SECTORS[i][1])


def elevation(outline, depth, key, x=0, y=0, z=0):
    """Extrusão de uma elevação lateral no plano XZ."""
    return move(slab(outline, -depth / 2, depth / 2, key).rotate((90, 0, 0)), x, y, z)


def greenhouse():
    # Seis meridianos sobre uma cúpula com um vestíbulo e placa de cultivo.
    dome = color(M.sphere(12.6, 64).scale((1, 1, 0.95)), "menta")
    dome = move(dome, 0, 0, 8.5).trim_by_plane((0, 0, 1), 7.3)
    rib = elevation(circle(13.2) - circle(12.25), 1, "neve", z=8.5)
    rib = rib.trim_by_plane((0, 0, 1), 8)
    door = elevation(rounded(7.45, 9.6, 3.05), 4.2, "neve", y=-12.35, z=8.15)
    door += elevation(rounded(5.45, 8.15, 2.5), 3.3, "musgo", y=-13.1, z=7.75)
    door += elevation(crest(0).scale((0.24, 0.24)), 0.95, "menta", y=-14.44, z=8.65)
    return union(
        cyl(13.7, 3.6, 8.4, "prata"),
        cyl(14.25, 5.3, 6.25, "musgo"),
        cyl(13.8, 8.1, 9.2, "neve"),
        dome,
        door,
        *(turn(rib, a) for a in range(0, 180, 30)),
        ring(10.3, 11.53, 14.2, 15.1, "neve"),
        cyl(3.1, 19.85, 21.65, "musgo"),
        cyl(2.25, 21.4, 22.4, "mel"),
    )


def excavator():
    track = elevation(rounded(19, 5.5, 2.45), 3.6, "grafite", x=-2, z=6.5)
    for x in (-8.6, -4.25, 0.15, 4.5):
        track += elevation(circle(1.9, 32), 4.1, "aco", x=x, z=6.5)
        track += elevation(circle(0.88, 24), 4.4, "ferro", x=x, z=6.5)
    body = move(slab(rounded(16.2, 10.5, 1.45), 8.85, 12.45, "ouro"), -2.5, 0)
    motor = move(slab(rounded(6, 9.45, 1.35), 12, 15.5, "terracota"), -7.55, 0)
    for x in (-9, -7.35, -5.7):
        motor += elevation(rounded(0.85, 2.05, 0.32), 9.9, "ferro", x=x, z=13.9)
    cab = elevation(poly((-5.1, 12), (3.7, 12), (3.7, 16.2), (2.05, 20.9), (-5.1, 20.9)), 8.2, "ouro")
    pane = elevation(
        poly((-4, 14.1), (2.45, 14.1), (2.45, 16.1), (1.3, 19.72), (-4, 19.72)), 8.65, "petroleo"
    )
    roof = move(slab(rounded(8.25, 9, 1), 20.6, 21.65, "ouro"), -1.45, 0)
    beacon = move(cyl(1.15, 21.45, 23.25, "terracota"), -3.25, 1.75)
    arm = elevation(capsule((3.8, 12.5), (8.35, 20.7), 1.95), 3, "ouro")
    arm += elevation(capsule((8.35, 20.7), (13.7, 15.6), 1.95), 3, "ouro")
    arm += elevation(capsule((13.7, 15.6), (12.7, 6.6), 1.25), 2.8, "terracota")
    for x, z in ((8.35, 20.7), (13.7, 15.6), (3.8, 12.5)):
        arm += elevation(circle(1.14, 24), 3.95, "ferro", x=x, z=z)
    scoop = elevation(
        poly((8.5, 3.7), (13.8, 3.7), (14.85, 5.2), (14.3, 8.4), (11.45, 8.4), (11.4, 5.45)), 6.75, "ferro"
    )
    return union(move(track, 0, -4), move(track, 0, 4), body, motor, cab, pane, roof, beacon, arm, scoop)


def crystal(radius, height, x, y, angle, key):
    points = [
        (radius * cos(i * pi / 3), radius * sin(i * pi / 3), z)
        for i in range(6)
        for z in (-2, height - radius * 1.32)
    ]
    points.append((radius * 0.21, -0.23 * radius, height))
    return move(color(M.hull_points(points).rotate((0, angle, 0)), key), x, y, 4)


def crystals():
    cluster = [
        crystal(5.8, 25.4, 0, 3, 5, "lilas"),
        crystal(4.4, 16.8, -6.9, 0, -17, "lavanda"),
        crystal(3.55, 13.7, 7, 2.5, 23, "uva"),
        crystal(3.7, 12.9, 3.25, -5.65, 6, "lavanda"),
        crystal(3, 10.5, -3.45, -6.3, -14, "lilas"),
    ]
    for i in range(12):
        rock = color(M.sphere(2.5 if i % 2 == 0 else 2.1, 8), "prata")
        cluster.append(turn(move(rock, 0, 12.1, 4.75), 30 * i))
    return union(*cluster)


def observatory():
    tower = lathe(
        [
            (0, 3.6),
            (12.55, 3.6),
            (12.55, 5.5),
            (11.65, 6.2),
            (11.65, 13.7),
            (12.25, 14.35),
            (12.25, 15.5),
            (0, 15.5),
        ],
        "neve",
    )
    band = cyl(12.95, 14.15, 15.85, "ouro")
    door = elevation(rounded(6.7, 9, 3), 3.55, "aco", y=-11.45, z=8.2)
    door += elevation(rounded(4.65, 7.85, 2.05), 2.6, "anil", y=-12.25, z=7.8)
    windows = [
        turn(elevation(rounded(3.65, 4.8, 1.8), 1.35, "anil", y=-11.37, z=10.5), a)
        for a in range(45, 360, 45)
    ]
    dome = move(color(M.sphere(11.4, 64), "prata"), 0, 0, 15.7)
    dome = dome.trim_by_plane((0, 0, 1), 15.4)
    rib = elevation(circle(11.85) - circle(10.7), 0.95, "neve", z=15.7)
    rib = rib.trim_by_plane((0, 0, 1), 15.6)
    peak = color(M.sphere(11.75, 48), "anil") ^ color(M.cube((8, 22, 14), center=True), "anil").translate(
        (0, -4, 6)
    )
    peak = move(peak, 0, 0, 15.65)
    telescope = union(
        cyl(3.45, 7, 18.8, "anil"),
        cyl(3.92, 13, 14.65, "ouro"),
        cyl(4.5, 17.4, 20.6, "ouro"),
        cyl(3.6, 20.4, 20.95, "vidro"),
    )
    telescope = move(telescope.rotate((36, 0, 0)), 0, 0, 15.8)
    return union(tower, band, door, dome, peak, telescope, *windows, *(turn(rib, a) for a in (45, 90, 135)))


def landmark(i):
    shape = (greenhouse, excavator, crystals, observatory)[i]()
    return pedestal(i) + shape


if __name__ == "__main__":
    jobs = {"itens": small_items, "foguete": rocket, "tabuleiro": board}
    for task in sys.argv[1:] or jobs:
        jobs[task]()

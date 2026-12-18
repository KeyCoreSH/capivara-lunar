"""Miniaturas de Capivara Lunar. Execute python scripts/personagens.py [slug ...].

Forma de trabalho em mm, vertical +Z e frente −Y. O GLB conserva a
policromia dos detalhes. O STL une a escultura à base e remove cavidades.
"""
from functools import lru_cache
from pathlib import Path
import sys

import manifold3d as md
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation
import trimesh as tm


OUT = Path(__file__).resolve().parents[1] / "site/modelos/personagens"
L, R = -1, 1
SIDES = L, R
GOLD, BRASS = 'F4B44E', 'B66D38'
WHITE, PEARL, SILVER = 'FFFDF6', 'F7EBDB', 'A6BDCB'
MID, GREY, DARK = '768EAC', '586278', '2E3852'
INK, NIGHT = '211623', '14233C'
BLUE, NAVY, AZURE = '457ACE', '384970', '81DDF6'
AQUA, TEAL, GREEN = '56CBC2', '207587', '419F70'
PINK, ROSE = 'E8898D', 'B94C69'
ORANGE, RUST = 'EB7B3A', 'B3442C'
LAVENDER, PURPLE = 'B4A1D6', '805EAB'
LEATHER, BROWN, COFFEE = '8F5639', '603224', '472837'
LIGHT = 'AEFFFF'
PARTS = []


def rot(angle):
    return Rotation.from_euler('xyz', angle, degrees=True).as_matrix()


def add(mesh, color, p=(0, 0, 0), angle=None, print_it=True):
    v = mesh.vertices
    if angle is not None:
        v = v @ rot(angle).T
    mesh.vertices = v + p
    PARTS.append((color, mesh, print_it))
    return mesh


@lru_cache(None)
def _ball(n):
    return tm.creation.icosphere(subdivisions=n)


def ball(c, p, size, angle=None, box=2, *, paint=False, n=None):
    """Elipsoide ou bloco arredondado pela norma Lᵖ."""
    size = np.broadcast_to(size, 3)
    if n is None:
        n = 2 if max(size) <= 3 and box <= 3 else 3
        if max(size) >= 7.9:
            n = 4
    proto = _ball(n)
    v = proto.vertices
    if box != 2:
        v = v / np.linalg.norm(v, ord=box, axis=1, keepdims=True)
    return add(tm.Trimesh(v * size, proto.faces, process=False), c, p, angle, not paint)


def strip(rings, centers):
    # Os anéis, vistos do topo da peça, seguem o sentido anti-horário.
    count, n, _ = rings.shape
    a = np.arange((count-1)*n)
    b = a + 1 - n * ((a+1) % n == 0)
    u, v = a[:n], b[:n]
    start, end = n*count, n*count+1
    f = np.vstack([np.stack(t, axis=1) for t in [
        (a, b, a+n), (a+n, b, b+n), (v, u, u*0 + start),
        (u+(count-1)*n, v+(count-1)*n, u*0 + end)]])
    return tm.Trimesh(np.vstack([rings.reshape(-1, 3), centers]), f, process=False)


def disc(c, p, r, h, angle=None, bevel=.22, aspect=1):
    n = 96 if r > 10 else 48 if r > 3 else 24
    b = min(bevel, h*.44, r*.3)
    t = np.arange(n)*np.pi*2/n
    slices = np.array([(r-b, -h/2), (r-b*.3, -h/2+.3*b), (r, -h/2+b),
                       (r, h/2-b), (r-b*.3, h/2-.3*b), (r-b, h/2)])
    rings = np.zeros((len(slices), n, 3))
    rings[:, :, 0] = np.outer(slices[:, 0], np.cos(t))
    rings[:, :, 1] = np.outer(slices[:, 0], np.sin(t))*aspect
    rings[:, :, 2] = slices[:, 1, None]
    return add(strip(rings, [[0, 0, -h/2], [0, 0, h/2]]), c, p, angle)


def hoop(c, p, r, d, angle=None, aspect=1):
    mesh = tm.creation.torus(major_radius=r, minor_radius=d,
                             major_sections=80 if r > 6 else 40,
                             minor_sections=14)
    mesh.vertices[:, 1] *= aspect
    return add(mesh, c, p, angle)


def sweep(c, points, radius, *, flat=1, steps=None, paint=False):
    """Volume fechado com raio variável ao longo de uma curva 3D."""
    p = np.array(points, float)
    lengths = np.r_[0., np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    path = CubicSpline(lengths, p, bc_type='natural')
    u = np.linspace(0, lengths[-1], steps or (len(p)-1)*5+1)
    line = path(u)
    axis = path(u, 1)
    axis /= np.linalg.norm(axis, axis=1, keepdims=True)
    radii = np.interp(u, lengths, np.broadcast_to(radius, len(p)))
    n = 24 if max(radii) >= 2 else 14
    t = np.arange(n)*np.pi*2/n
    y = np.eye(3)[np.argmin(np.abs(axis[0]))]
    rings = []
    for q, z, r in zip(line, axis, radii):
        x = np.cross(y, z)
        x /= np.linalg.norm(x)
        y = np.cross(z, x)
        rings.append(q + r*(np.outer(np.cos(t)*flat, x) + np.outer(np.sin(t), y)))
    return add(strip(np.array(rings), [line[0], line[-1]]), c, print_it=not paint)


def stroke(c, points, r, *, paint=False):
    sweep(c, points, r, paint=paint)
    for p in [points[0], points[-1]]:
        ball(c, p, r, paint=paint)


def gem(c, p, r, n=5, h=.7, angle=None):
    t = np.arange(n*2)*np.pi/n + np.pi/2
    rr = np.tile([r, r*.53], n)
    front = np.c_[rr*np.cos(t), rr*np.sin(t), np.zeros(n*2)]
    rings = np.array([front, front+[0, 0, h*.6], front*.8+[0, 0, h*.94]])
    mesh = strip(rings, [[0, 0, 0], [0, 0, h]])
    mesh.vertices = mesh.vertices @ rot((90, 0, 0)).T
    return add(mesh, c, p, angle)


def base(accent):
    # Patamar, friso e rebites formam uma base estável de 30 mm.
    disc(NIGHT, (0, 0, 1.07), 15, 2.14, bevel=.55)
    disc(accent, (0, 0, 2.02), 14.81, 1.21, bevel=.31)
    disc(DARK, (0, 0, 2.61), 14.32, 1.16, bevel=.35)
    disc(GREY, (0, 0, 3.06), 13.14, .58)
    hoop(GOLD, (0, 0, 3.04), 13.37, .3)
    for a in np.deg2rad([41, 49, 131, 139, 221, 229, 311, 319]):
        disc(SILVER, (12*np.sin(a), 12*np.cos(a), 3.41), .54, .45)
    gem(accent, (0, -10.4, 3.16), 2.46, h=.77, angle=(-90, 0, 0))
    for s in SIDES:
        gem(GOLD, (s*3.45, -10.9, 3.19), 1.11, 4, .75, (-90, 0, 0))


def eyes(x, y, z, r=1, iris='7A3E2D', tilt=20, brow=BROWN, happy=False):
    """Íris, pupila, dois reflexos e sobrancelhas."""
    for s in SIDES:
        center = np.array([s*x, y, z])
        a = (0, 0, s*tilt)
        def at(dx, dy, dz):
            return center + rot(a) @ (np.array([s*dx, dy, dz])*r)
        ball(brow, at(0, .12, .21), np.array([1.67, .8, 2.09])*r, a)
        ball(WHITE, center, np.array([1.61, 1.0, 1.9])*r, a)
        ball(iris, at(-.15, -.48, -.05), np.array([1.23, .86, 1.6])*r, a)
        ball(INK, at(-.17, -.86, -.09), np.array([.97, .64, 1.28])*r, a)
        ball(WHITE, at(-.13*s-.15, -1.42, .62), .39*r, paint=True)
        ball(WHITE, at(.28, -1.39, -.59), .17*r, paint=True)
        if brow and not happy:
            stroke(brow, [at(-1.12, .83, 2.81), at(-.28, .77, 3.05), at(1.12, .74, 2.44)], .31*r)


def specs(x, y, z, c=GOLD, radius=2.82):
    for s in SIDES:
        hoop(c, (s*x, y, z), radius, .46, (90, 0, s*16))
        stroke(c, [(s*(x+radius*.95), y+.7, z), (s*(x+radius+1.04), y+2.1, z+.2),
                   (s*8.42, y+5, z+.46)], .45)
    stroke(c, [(-x+radius*.81, y-.64, z), (0, y-1.21, z+.53), (x-radius*.81, y-.64, z)], .43)


def pack(c, trim):
    ball(DARK, (0, 5.45, 22.25), (5.65, 3.6, 6.27), box=4)
    ball(c, (0, 7.06, 22.32), (5.7, 3.1, 6.04), box=5)
    ball(trim, (0, 9.7, 24.38), (4.43, .84, 2.76), box=4)
    ball(DARK, (0, 10.46, 24.46), (3., .43, 1.81), box=4)
    for z in [23.65, 24.46, 25.27]:
        ball(SILVER, (0, 10.89, z), (2.07, .32, .23), box=3)
    ball(c, (0, 9.61, 19.58), (4.22, 1.05, 1.88), box=4)
    ball(GOLD, (0, 10.51, 20.81), (.98, .44, .62), box=4)
    for s in SIDES:
        disc(trim, (s*5.28, 6.7, 21), 1.55, 7.67)
        for z in (17.68, 24.32):
            disc(DARK, (s*5.28, 6.7, z), 1.71, 1.1)


def boots(c, trim, sole):
    for s in SIDES:
        a = (0, 0, s*11)
        x = s*4.17
        ball(sole, (x, -.92, 3.98), (3.54, 4.77, .87), a, box=4)
        ball(c, (x, -.89, 5.27), (3.48, 4.67, 1.94), a, box=3)
        ball(trim, (x+s*.55, -3.94, 5.32), (3.14, 1.91, 1.47), a, box=3)
        disc(c, (x, 0, 6.7), 3.18, 3.5)
        disc(sole, (x, 0, 7.19), 3.43, 1.04)
        disc(trim, (x, 0, 7.79), 3.49, .8)
        ball(c, (x, 0, 11.94), (3.74, 3.65, 5.7), (0, -s*5, 0), 2.55)
        ball(sole, (x, -3.15, 10.85), (2.45, .92, 2.18), a, box=3)
        ball(trim, (x, -3.63, 10.85), (2.31, .76, 1.93), a, box=3)
        for z in (10.3, 11.34):
            ball(c, (x+s*.11, -4.31, z), (1.52, .29, .2), a)


def arms(s, c, trim, hand, end, elbow):
    # Punho apoiado sobre o antebraço, luva com polegar e dedos.
    p, e = np.array(end), np.array(elbow)
    shoulder = np.array([s*6.39, .06, 24.54])
    ball(trim, shoulder, (3.16, 3.42, 3.21))
    sweep(c, [shoulder, (shoulder+e)/2, e], [2.96, 2.99, 2.49])
    ball(c, e, 2.64)
    slope = (p-e)/np.linalg.norm(p-e)
    sweep(c, [e, p-slope*2, p], [2.59, 2.54, 1.95])
    for d, r, band in [(2.11, 2.63, DARK), (1.46, 2.61, trim)]:
        center = p - slope*d
        sweep(band, [center-slope*.44, center+slope*.44], r, steps=2)
    ball(hand, p, 2.22)
    # Volume do polegar deslocado para dentro do corpo.
    ball(hand, p + [-s*1.43, -.89, .27], (1.22, 1.17, 1.46))
    for j in (-1, 0, 1):
        ball(hand, p + slope*.68 + [s*.99*j, -1.11, -.48], (.78, .85, 1.46))


def suit(c, trim, boots_color, hands, *, left=None, right=None, backpack=PEARL, belt=None, patch=True):
    boots(c, trim, boots_color)
    ball(c, (0, .16, 16.38), (7.82, 6.03, 4.96))
    ball(c, (0, 0, 21.14), (7.79, 6.16, 7.54), box=2.36)
    stroke(trim, [(0, -5.68, 15.85), (0, -6.12, 20.83), (0, -5.6, 24.67),
                  (0, -4.39, 27.1)], .39)
    if belt:
        disc(belt, (0, 0, 16.6), 8.06, 2.09, aspect=.785)
        ball(SILVER, (0, -6.29, 16.61), (1.87, .58, 1.27), box=5)
        ball(DARK, (0, -6.8, 16.61), (1.12, .3, .61), box=4)
        for s in SIDES:
            x = s*5.61
            a = (0, 0, s*35)
            ball(belt, (x, -4.42, 16), (2.07, .97, 2.13), a, box=5)
            ball(boots_color, (x, -4.76, 16.85), (2.12, 1.13, 1.07), a, box=4)
            ball(GOLD, (x+s*.62, -5.63, 16.45), .41)
    if backpack:
        pack(backpack, trim)
    for s, pose in zip(SIDES, (left, right)):
        arms(s, c, trim, hands, *(pose or ((s*10.64, -3.14, 15.01), (s*9.73, -.78, 19.82))))
    disc(DARK, (0, 0, 27.23), 7.85, 1.56, aspect=.925)
    disc(trim, (0, 0, 28.09), 8.14, 1.19, aspect=.925)
    disc(boots_color, (0, 0, 28.77), 7.83, .76, aspect=.936)
    disc(GOLD, (0, 0, 29.16), 7.66, .61, aspect=.936)
    if patch:
        disc(DARK, (-3.14, -5.55, 23.76), 1.93, .94, (90, 0, -16))
        gem(GOLD, (-3.14, -5.89, 23.76), 1.63, angle=(0, 0, -16))


def panel(c):
    ball(DARK, (0, -5.85, 23.2), (4.77, 1.24, 3.11), box=5)
    ball(c, (0, -6.32, 23.2), (4.49, 1.18, 2.81), box=5)
    for s in SIDES:
        stroke(DARK, [(s*3.21, -6.18, 21.38), (s*4, -6.48, 19.94),
                      (s*6.42, -4.27, 19.53), (s*7.37, -1.57, 20.31)], .59)
    ball(NIGHT, (-1.56, -7.41, 23.2), (1.98, .49, 1.66), box=4)
    ball(AQUA, (-1.56, -7.76, 23.21), (1.57, .39, 1.22), box=4)
    for x, z, r, colo in [(1.88, 24.1, .86, GOLD), (1.88, 22.02, .63, RUST)]:
        disc(DARK, (x, -7.51, z), r+.18, .52, (90, 0, 0))
        disc(colo, (x, -7.86, z), r, .52, (90, 0, 0))


def book(c, x, y, z, cover, star=True, tilt=-9):
    # Lombada, páginas, elástico e capa em relevo.
    a = (0, tilt, 0)
    def pt(dx, dy, dz):
        return np.array([x, y, z]) + rot(a) @ [dx, dy, dz]
    ball(PEARL, pt(0, 0, 0), (3.38, 1.68, 4.41), a, box=7)
    for s in SIDES:
        ball(c, pt(0, 1.45*s, 0), (3.6, .62, 4.76), a, box=7)
    ball(cover, pt(-3.32, 0, 0), (.75, 2.04, 4.69), a, box=4)
    ball(GOLD, pt(2.28, -2, 0), (.34, .32, 4.72), a, box=3)
    if star:
        gem(GOLD, pt(-.4, -1.97, 1.32), 1.59, angle=a)
    for i in (-2.41, -1.42):
        ball(cover, pt(-.25, -2.02, i), (1.53, .29, .24), a)


def capy(grandma=False):
    fur = 'B8754B' if grandma else 'D9914D'
    muzzle = 'E5AA72' if grandma else 'F3B472'
    ball(fur, (0, -.21, 36.61), (9.31, 8.17, 8.85), box=2.29)
    ball(fur, (0, -1.46, 34.15), (9.64, 7.71, 6.57))
    for s in SIDES:
        a = (0, s*26, s*18)
        ball(LEATHER, (s*6.69, -.72, 42.92), (2.21, 1.88, 2.97), a)
        ball(BROWN, (s*7.14, -2.16, 43.41), (1.34, .79, 1.89), a)
        ball('DC7960', (s*7.24, -2.38, 43.4), (.94, .71, 1.51), a)
        ball('E88D71', (s*6.05, -7.11, 35.01), (1.47, .47, .65), (0, 0, s*30))
    eyes(4.05, -7.56, 38.43, .91, '803C1D', 21, BROWN)
    ball(muzzle, (0, -7.87, 34.58), (4.82, 3.51, 4.08), box=2.38)
    ball('A65B3D', (0, -10.53, 36.04), (3.19, 1.5, 2.07))
    ball(BROWN, (0, -11.42, 35.81), (2.95, 1.26, 1.58), box=2.64)
    for s in SIDES:
        ball(INK, (s*1.66, -12.53, 35.79), (.51, .37, .77), (0, s*34, s*16))
    stroke(BROWN, [(0, -11.32, 34.95), (0, -11.29, 34.18), (0, -11.16, 33.25)], .28)
    for s in SIDES:
        stroke(BROWN, [(0, -11.15, 33.23), (s*1.61, -10.94, 32.6),
                       (s*3.1, -10.64, 33.53)], .31)
    if grandma:
        for s in SIDES:
            for j in range(3):
                sweep('E6DDD5' if j%2 else WHITE, [(s*.13, -4.59+j*1.74, 44.25+j*.47),
                      (s*3.93, -4.47+j*1.6, 43.74+j*.41), (s*7.37, -3.59+j*1.87, 41.38+j*.33),
                      (s*8.62, .9+j*1.6, 39.7-j*.48)], [1.02, 1.51, 1.34, .61])
                ball('D7CDD1', (s*7.25, j*1.34+1.79, 36.89-j*.69), (2.62, 2.71, 4.43))
        ball('E6DDD5', (0, 6.34, 38.88), (7.81, 4.02, 7.12))
        ball('DFD4D3', (0, 8.81, 39.73), (4.58, 4.02, 4.63))
        specs(4.1, -9.14, 38.34)
    else:
        for i in (-1, 0, 1):
            sweep(fur, [(i*1.74-1.45, -1.64, 43.91), (i*1.74-.5, -1.28, 45.02),
                        (i*1.74+.81, -.47, 46.58-abs(i)*.43)], [1.7, 1.36, .17])


def heloisa():
    base(LAVENDER)
    suit('859DC1', LAVENDER, NAVY, 'B2C3D8',
         left=((-4.04, -7.24, 18.86), (-9.15, -3.35, 19.28)),
         right=((8.91, -5.96, 16.42), (9.73, -.78, 19.82)))
    book(NAVY, -1.86, -6.38, 19.75, BLUE, tilt=12)
    # Lápis de ocre com ponteira e borracha.
    sweep(GOLD, [(7.12, -6.58, 12.64), (10.21, -6.31, 21.74)], .74)
    sweep(PEARL, [(7.13, -6.58, 12.65), (6.58, -6.61, 11.06)], [.74, .26])
    ball(DARK, (6.58, -6.61, 11.06), .34)
    ball(PINK, (10.21, -6.31, 21.74), .76)
    capy()


def estela():
    base(PURPLE)
    suit(PEARL, LAVENDER, PURPLE, 'B6A2C1',
         right=((4.56, -7.06, 20.48), (9.23, -2.57, 19.15)),
         left=((-8.13, -6.93, 18.71), (-9.57, -2.63, 20.41)))
    book('AD6747', 2.92, -6.72, 20.71, GOLD)
    capy(True)


def save(slug):
    OUT.mkdir(parents=True, exist_ok=True)
    digital = tm.Scene()
    solids = []
    for tint in sorted({part[0] for part in PARTS}):
        grouped = tm.util.concatenate([mesh for c, mesh, _ in PARTS if c == tint])
        grouped.apply_transform(np.array([[.001, 0, 0, 0],
                                          [0, 0, .001, 0],
                                          [0, -.001, 0, 0],
                                          [0, 0, 0, 1]]))
        metallic = tint in (GOLD, BRASS, SILVER)
        color = np.array(list(bytes.fromhex(tint)))/255
        rgb = np.where(color < .04045, color/12.92, ((color+.055)/1.055)**2.4)
        mat = tm.visual.material.PBRMaterial(
            name=f'pigmento-{tint}', baseColorFactor=np.r_[rgb, 1.],
            roughnessFactor=.31 if tint == INK else .43 if metallic else .67,
            metallicFactor=.42 if metallic else .04,
            emissiveFactor=rgb*.48 if tint == LIGHT else [0, 0, 0])
        grouped.visual = tm.visual.TextureVisuals(material=mat)
        digital.add_geometry(grouped, node_name=tint, geom_name=tint)
    data = tm.exchange.gltf.export_glb(digital, include_normals=True)
    (OUT / (slug+'.glb')).write_bytes(data)
    for i, (color, m, solid) in enumerate(PARTS):
        if solid:
            obj = md.Manifold(md.Mesh64(m.vertices.copy(), m.faces.astype(np.uint64)))
            if obj.is_empty() or obj.volume() <= 0:
                raise ValueError((slug, i, color, m.bounds, obj.status()))
            solids.append(obj)
    body = md.Manifold.batch_boolean(solids, md.OpType.Add)
    pieces = sorted(body.decompose(), key=lambda b: b.volume(), reverse=True)
    print(slug, len(PARTS), 'elementos', len(pieces), 'volumes', flush=True)
    for item in pieces[1:]:
        if item.volume() > .008:
            raise ValueError((slug, 'sólido desconectado', item.volume(), item.bounding_box()))
    # Preservar o detalhe facial e planar a primeira camada.
    result = (pieces[0].simplify(.009).trim_by_plane((0, 0, 1), .04)
              .translate((0, 0, -.04)).remove_degenerates().to_mesh64())
    body = tm.Trimesh(result.vert_properties, result.tri_verts, process=False)
    path = OUT / (slug+'.stl')
    body.export(path)
    solid = tm.load_mesh(path)
    assert solid.is_volume and solid.is_watertight and solid.body_count == 1, slug
    assert abs(solid.bounds[0, 2]) < .0001 and 45 <= solid.extents[2] <= 60
    base_points = solid.vertices[solid.vertices[:, 2] < 3.0, :2]
    assert np.allclose(np.ptp(base_points, axis=0), [30, 30], atol=.05), slug
    print(' ', np.round(solid.extents, 2), len(solid.faces), 'triângulos,', round(solid.volume/1000, 1), 'cm³')


def gustavo():
    base(ORANGE)
    fur = 'C6BFB4'
    suit(ORANGE, 'CA8C53', BROWN, 'CEB8A2', belt=LEATHER, patch=False,
         left=((-9.18, -5.74, 16.8), (-10.02, -.42, 20.17)),
         right=((10.81, -4.71, 22.2), (10.25, -.4, 20.06)))
    panel(PEARL)
    ball(WHITE, (0, 6.36, 13.62), (2.68, 2.71, 2.68))
    ball(fur, (0, -.48, 36.86), (8.83, 7.86, 8.62))
    ball(WHITE, (0, -1.17, 33.82), (9.05, 7.91, 5.66))
    # Orelha esquerda erguida, a outra com a ponta dobrada.
    for s in SIDES:
        a = (0, s*12, s*9)
        top = 50.17 if s == R else 48.54
        h = 9.16 if s == R else 7.56
        ball(fur, (s*5.33, .41, top), (2.86, 2.38, h), a)
        ball('E39593', (s*5.51, -1.42, top+.37), (1.87, 1.12, h*.79), a)
        ball('FDACA3', (s*5.57, -2.09, top+.42), (1.21, .61, h*.65), a)
    ball(fur, (-7.71, -1.23, 53.23), (2.6, 2.16, 4.1), (-34, 30, -15))
    ball('D8D3C8', (-8.71, -2.36, 51.84), (2.32, 2, 2.61), (-26, 30, -13))
    for i in (0, 1):
        sweep(fur, [(-.42, -2.24, 44.02), (i*.67+.75, -2.1, 45.25),
                    (i*1.47+1.2, -2., 46.41-.51*i)], [1.6, .86, .2])
    eyes(3.55, -7.32, 38.08, 1.13, BROWN, 22, '706158')
    ball(BROWN, (0, -8.72, 33.46), (2.9, .93, 1.94))
    ball(PINK, (0, -9.08, 32.77), (1.84, .57, .87))
    for s in SIDES:
        ball(WHITE, (s*.68, -9.62, 33.82), (.69, .6, 1.24), box=3.6)
        ball(WHITE, (s*2.34, -7.99, 35.02), (3.49, 2.51, 2.06), (0, -s*13, 0))
        ball(PINK, (s*5.26, -7.79, 34.7), (1.38, .59, .72), (0, -s*11, s*24))
    ball('E78384', (0, -10.03, 35.76), (1.57, .97, 1.07))
    ball('FFCAC4', (-.45, -10.82, 36.08), (.53, .23, .23), paint=True)
    # Chave de boca em pé e ferramentas no cinto.
    ball(GREY, (11.19, -5.65, 22.43), (.99, .87, 5.89), (0, 7, 0), 4)
    hoop(SILVER, (10.45, -5.63, 16.83), 1.17, .64, (90, 0, 0))
    ball(SILVER, (11.86, -5.66, 27.4), (2.32, 1.13, 1.36))
    for s in SIDES:
        sweep(SILVER, [(11.86+s*1.51, -5.65, 27.03), (11.98+s*1.76, -5.65, 28.62),
                       (12.09+s*1.84, -5.65, 29.91)], [1.02, .94, .74])
    ball(LEATHER, (-7.98, -4.92, 13.64), (1.71, 1.63, 2.1), box=4)
    for i in [-1, 1]:
        ball(RUST if i == 1 else NAVY, (-7.96+i*.76, -5.91, 14.86), (.68, .73, 2.01))


def luna():
    base(AQUA)
    # Coluna translúcida sugerida por um feixe com anéis de propulsão.
    disc(TEAL, (0, 0, 3.58), 5.37, .89)
    disc(AQUA, (0, 0, 4.24), 4.38, .81)
    sweep(AZURE, [(0, 0, 4.41), (0, 0, 6.73), (0, 0, 12.56)], [3.54, 2.34, 2.71])
    for z, r in [(5, 3.34), (10.67, 3.81), (11.78, 4.4)]:
        disc(LIGHT if z != 11.78 else GREY, (0, 0, z), r, 1.04)
    ball(AQUA, (0, 0, 18.73), (7.28, 6.21, 7.93))
    ball(WHITE, (0, .64, 21.32), (8.16, 6.36, 7.9), box=2.6)
    ball(AQUA, (0, -4.64, 18.64), (5.09, 2.07, 6.1))
    ball(TEAL, (0, -6.15, 21.01), (1.94, .66, 2.01))
    ball(GOLD, (0, -6.67, 21.01), (1.55, .64, 1.53))
    gem(PEARL, (0, -7.21, 21.01), 1.24, 4, .48)
    disc(TEAL, (0, 0, 27.58), 6.35, 1.68)
    disc(DARK, (0, 0, 28.45), 5.47, 1.25)
    ball(WHITE, (0, 0, 35.62), (10.62, 8.63, 8.38), box=2.39)
    ball(TEAL, (0, -5.95, 35.41), (9.4, 3.58, 6.74), box=2.73)
    ball(NIGHT, (0, -6.31, 35.49), (8.95, 3.53, 6.31), box=2.67)
    ball(AQUA, (0, -4.3, 42.51), (3.1, 3.99, 1.27), (16, 0, 0), 3.6)
    for s in SIDES:
        a = (90, 0, s*90)
        disc(DARK, (s*10.31, 0, 35.71), 3.89, 1.01, a)
        disc(AQUA, (s*10.91, 0, 35.71), 3.61, 1.3, a)
        disc(TEAL, (s*11.46, 0, 35.71), 2.49, .92, a)
        ball('4EF8EF', (s*3.65, -9.58, 35.86), (1.41, .69, 2.01), (0, 0, s*10))
        ball(LIGHT, (s*3.65, -9.87, 35.86), (1.16, .61, 1.76), (0, 0, s*10))
        ball(DARK, (s*7.99, .25, 23.04), (2.15, 2.76, 2.79))
        ball(WHITE, (s*9.99, -.07, 20.88), (2.47, 2.81, 4.88), (0, -s*26, 0))
        ball(AQUA, (s*11.39, -.42, 18.49), (2.44, 2.67, 2.58), (0, -s*26, 0))
        ball(GREY, (s*11.78, -.5, 16.93), (1.94, 1.94, 1.93))
        for k in (-1, 1):
            sweep(DARK, [(s*(11.79+k*.87), -.93, 16.9), (s*(11.91+k*1.55), -1.31, 15.22),
                         (s*(11.91+k*.93), -1.8, 13.69)], [1.13, .97, .7])
        disc(BRASS, (s*5.67, .2, 42.62), 1.44, 1.58, (0, s*30, 0))
        stroke(BRASS, [(s*4.45, 7.46, 31.2), (s*5.83, 7.42, 26.57), (s*5.14, 5.02, 23.13)], .82)
    stroke(LIGHT, [(-1.49, -9.74, 33.71), (0, -9.71, 32.98), (1.49, -9.74, 33.71)], .39)
    ball(MID, (0, 6.24, 22.83), (3.34, 1.14, 3.03), box=4)
    for i in (-1, 0, 1):
        ball(DARK, (0, 7.37, 22.88+i), (1.96, .34, .26), box=3)
    stroke(BRASS, [(5.53, 0, 42.04), (6.85, .21, 45.82), (6.55, .55, 50.55)], .8)
    ball(AQUA, (6.55, .55, 50.55), 1.93)
    ball(LIGHT, (6.21, -.64, 51.13), .95)
    for i in (0, 1, 2):
        p = (-11.49+i*.42, -1.04+i, 45.41+i*1.04)
        stroke(BRASS, [(-5.22, .13, 42.33), (-7.42, -.91+i, 45.73+i*1.27), p], .68)
        ball(GOLD if i != 1 else AQUA, p, 1.11)
    ball(AQUA, (-7.42, 1.09, 48.27), 1.09)


def ricardo():
    base(BLUE)
    fur, face = '663B29', 'E5A170'
    suit('D3DCE8', RUST, BLUE, LEATHER, belt=BLUE, patch=False,
         left=((-10.85, -3.65, 15.63), (-9.47, -.74, 20.78)),
         right=((9.18, -6.53, 21.2), (10.18, -1.03, 19.39)))
    panel(SILVER)
    for s in SIDES:
        a = (0, 0, s*29)
        ball(fur, (s*8.79, -.05, 37.61), (3.3, 2.41, 3.87), a)
        ball(face, (s*9.17, -1.24, 37.52), (2.66, 1.74, 3.2), a)
        ball('BA6954', (s*9.51, -2.38, 37.61), (1.89, .97, 2.2), a)
        ball(face, (s*9.55, -2.79, 36.97), (1.23, .66, 1.14), a)
    ball(fur, (0, .11, 37.66), (9.3, 8.4, 9.13))
    for s in SIDES:
        ball(face, (s*3.37, -6.01, 38.21), (4.52, 2.58, 5.32), (0, s*12, s*12))
        ball(fur, (s*6.48, -3.41, 34.07), (2.82, 3.27, 4.12), (0, -s*14, s*22))
        for i in (-1, 0, 1):
            sweep(fur, [(s*7.09, -3.91+i*.59, 35.61+i*1.06),
                        (s*8.88, -3.94+i*.63, 34.18+i*1.29),
                        (s*9.91, -3.67+i*.55, 32.81+i*1.45)], [1.77, 1.13, .17])
    for i in (0, 1, 2):
        sweep(fur, [(-2.45+i*1.72, -2.73, 44.18), (-2.13+i*1.82, -2.59, 46.24),
                    (-.58+i*1.82, -1.51, 47.84-abs(i-1)*.66)], [2.16, 1.46, .17])
    eyes(3.38, -8.45, 38.78, 1.08, '8D471E', 11, BROWN)
    ball(face, (0, -7.14, 34.06), (5.81, 3.12, 4.31))
    ball('F6BB89', (0, -9.64, 36.07), (1.99, 1.09, 1.37))
    for s in SIDES:
        ball(BROWN, (s*.72, -10.65, 36.17), (.37, .26, .49), (0, s*36, 0))
    ball(BROWN, (0, -9.78, 33.41), (3.18, .72, 1.38))
    ball(WHITE, (0, -10.19, 33.93), (2.94, .48, .62))
    ball(PINK, (0, -10.19, 32.86), (1.55, .37, .52))
    # Cauda em espiral, com proteção prateada e ponta escura.
    sweep(fur, [(1.5, 4.03, 14.55), (5.13, 8.21, 10.2), (9.69, 8.27, 11.3),
                (12.22, 5.47, 16.79), (12.44, 4.12, 23.96), (13.02, 3.08, 28.03)],
          [2.36, 1.98, 1.98, 1.86, 1.9, 1.96])
    for i in range(3):
        disc(SILVER if i != 1 else GREY, (12.64+i*.14, 3.65-i*.39, 25.11+i*1.31), 2.04, 1.38, (13, 6, 0))
    stroke(fur, [(13.01, 3.05, 27.62), (12.33, 3.05, 30.31), (10.19, 3.05, 31.3)], 1.84)
    # Mala azul de viagem e alça.
    hoop(LEATHER, (-10.83, -3.56, 13.66), 1.95, .74, (90, 0, 0))
    ball(LEATHER, (-10.29, -3.55, 9.21), (3.56, 1.9, 3.53), box=6)
    ball(NAVY, (-10.33, -4.86, 9.2), (3.36, .86, 3.23), box=5)
    for x in (-12.63, -8.11):
        ball(GOLD, (x, -5.63, 9.2), (.37, .38, 3.13), box=4)
    gem(PEARL, (-10.33, -5.59, 9.3), 1.53)


def ze_das_estrelas():
    base(BRASS)
    hide = 'B38262'
    suit(NAVY, BRASS, LEATHER, hide, backpack=None, belt=LEATHER,
         left=((-5.93, -7.38, 19.37), (-9.25, -2.59, 20.3)),
         right=((6.32, -7.46, 18.97), (9.8, -2.7, 20.15)))
    # Carapaça em placas e faixas articuladas.
    ball(BROWN, (0, 5.37, 23.88), (10.37, 7.77, 14.2))
    ball(LEATHER, (0, 5.62, 30.76), (10.11, 7.1, 8.28))
    ball(LEATHER, (0, 6.54, 15.57), (8.79, 5.89, 6.17))
    for i in range(5):
        z = 18.17+i*2.56
        ball('92614C', (0, 6.24, z), (10.71-.3*abs(i-2), 7.58-.27*abs(i-2), 2.93))
        ball('B78158', (0, 6.52, z+.47), (10.49-.3*abs(i-2), 7.44-.27*abs(i-2), 2.46))
    for i in (0, 1, 2):
        for j in range(-3+i, 4-i):
            a = np.deg2rad(25*j)
            b = np.deg2rad(17+i*19)
            p = (10.06*np.sin(a)*np.cos(b), 5.63+7.04*np.cos(a)*np.cos(b), 30.66+8.26*np.sin(b))
            ball('A97459' if (j+i)%2 else hide, p, (1.99, .75, 1.76), (17+i*19, 0, -25*j), box=2.54)
    for i in range(4):
        z = 13-i*1.68
        ball(hide if i%2 else LEATHER, (0, 10.15+i*.83, z), (2.61-i*.34, 2.17-i*.31, 2.32))
    sweep(LEATHER, [(0, 12.49, 8.68), (1.68, 13.2, 6.18), (4.27, 12.39, 4.76)], [1.46, 1.13, .59])
    ball(hide, (0, -.55, 36.39), (8.85, 8.14, 8.33))
    ball('E0A67D', (0, -2.35, 34.26), (8.62, 7.08, 5.83))
    for s in SIDES:
        a = (-8, s*31, s*13)
        ball(LEATHER, (s*6.36, -.21, 42.33), (2.19, 1.95, 4.44), a)
        ball('E48879', (s*6.61, -1.37, 42.87), (1.56, 1.11, 3.39), a)
    ball(LEATHER, (0, -.06, 40.49), (6.35, 7.89, 4.73))
    for j in range(-1, 2):
        for i in range(3):
            ball('B78360' if (j+i)%2 == 0 else '946248',
                 (j*(2.84-i*.27), -2.17-i*2.8, 44.32-abs(j)*.59-i**2*.74),
                 (1.65, 2.38, 1.07), (25+i*10, j*16, 0), box=2.67)
    eyes(4.47, -7.79, 37.31, .89, LEATHER, 22, BROWN, happy=True)
    sweep('E3A783', [(0, -5.03, 36.37), (0, -9.48, 35.37), (0, -12.98, 34.72)], [4.23, 3.23, 2.05])
    for i in range(3):
        ball(hide, (0, -8.24-i*1.69, 38.52-i*.73), (2.31-i*.27, 1.67, .95), (16, 0, 0))
    ball('CE7B6B', (0, -12.89, 34.65), (2.23, 1.42, 1.56))
    for s in SIDES:
        ball(BROWN, (s*.79, -14.11, 34.72), (.39, .41, .54))
    specs(4.53, -9.45, 37.21, GOLD, 2.7)
    # Mapa estelar sanfonado entre as luvas.
    for i in range(-1, 2):
        a = (0, 2, i*22)
        ball('EFCC90', (i*4.08, -8.39+abs(i)*.77, 19.77), (2.38, .71, 4.48), a, 6)
    stroke(BRASS, [(-3.84, -8.53, 20.46), (-1.48, -9.05, 21.78), (1.06, -9.06, 19.47),
                   (3.61, -8.64, 21.45)], .25)
    for x, y, z in [(-3.84, -8.53, 20.46), (-1.48, -9.05, 21.78), (1.06, -9.06, 19.47),
                    (3.61, -8.64, 21.45)]:
        gem(BROWN, (x, y, z), 1, 4, .51)


def bird(c, trim, feathers, long_neck):
    # Pés com três dedos e caneleiras estruturais.
    for s in SIDES:
        x = s*4.03
        for j in range(-1, 2):
            end = (x+j*2.99, -5.83+abs(j)*1.1, 3.79)
            sweep(DARK, [(x, 0, 4.45), (x+j*1.72, -2.77, 4.27), end], [1.56, 1.04, .62])
        ball(DARK, (x, 0, 4.53), (2.09, 2.76, 1.54))
        sweep(GREY, [(x, 0, 4.63), (x, .71, 10.94), (s*3.43, 0, 17.71)], [1.61, 1.4, 1.82])
        disc(trim, (x, -.03, 6.46), 1.99, 2.43)
        disc(DARK, (x, -.03, 7.56), 2.03, .74)
        ball(c, (s*3.57, .32, 17.64), (2.96, 3.75, 5.78))
        ball(trim, (s*3.71, -2.43, 14.93), (1.92, 1.2, 2.08), box=3.1)
    for i in range(-2, 3):
        ball(feathers if i%2 else trim, (i*1.61, 6.14, 16.96),
             (1.77, 1.27, 11-abs(i)*1.34), (32, -i*6, i*8))
    ball(c, (0, 0, 24.22), (7.41, 6.37, 10.66))
    pack(SILVER, trim)
    disc(trim, (0, 0, 20.67), 7.32, 1.77, aspect=.86)
    disc(DARK, (0, 0, 31.73), 6.2, 1.36)
    disc(trim, (0, 0, 32.58), 6.08, 1.17)
    for s in SIDES:
        ball(trim, (s*6.31, 0, 28.67), (2.94, 3.92, 3.53))
        ball(feathers, (s*8.25, 0, 25.23), (3.22, 3.91, 6.28), (-7, -s*23, s*9))
        for i in range(4):
            a = (-12+i*9, -s*(15+i*2), -s*i*3)
            ball(feathers if i%2 else ('D2EDFF' if long_neck else '284B94'),
                 (s*(10.69-.32*i), -2.4+i*1.89, 20.44-i*.85),
                 (1.69, 1.86, 6.39+i*.81), a)
            ball(feathers, (s*(9.84+.03*i), -2.71+i*1.81, 24.11-i*.44),
                 (1.93, 1.86, 4.03+i*.34), a)
    # Carteiro com alça transversal, bolsa e envelope em relevo.
    stroke(TEAL if long_neck else DARK, [(-5.11, -2.61, 30.76), (-2.68, -5.61, 27.68),
                (.11, -6.35, 24.24), (4.72, -5.01, 19.09)], .87)
    ball(TEAL if long_neck else DARK, (5.31, -5.2, 18.87), (4.19, 1.67, 4.08), (0, -13, 0), 4)
    ball(trim, (5.7, -6.24, 19.97), (4.11, 1.17, 2.61), (0, -13, 0), 4)
    ball(WHITE, (5.67, -7.27, 19.83), (2.42, .5, 1.36), (0, -13, 0), 5)
    stroke(TEAL, [(3.57, -7.66, 20.48), (5.63, -7.7, 19.38), (7.92, -7.67, 19.6)], .24)
    ball(GOLD, (5.12, -7.02, 17.58), (.69, .61, 1.21), (0, -13, 0), 4)
    gem(GOLD if not long_neck else TEAL, (3.04, -5.16, 27.54), 1.88)


def mimi():
    base(TEAL)
    bird(WHITE, AQUA, WHITE, True)
    sweep(WHITE, [(0, 0, 32.04), (0, 1.47, 36.4), (0, -.53, 43.74),
                  (0, -1.19, 48.15)], [4.57, 3.48, 3.13, 4.27])
    ball(WHITE, (0, -1.35, 49.46), (7.51, 6.72, 7.57))
    for i in range(3):
        ball('E6EEF6', (0, 4.16+i*1.19, 53.31-i*1.64),
             (2.53-i*.23, 4.85, 1.81), (-27-i*9, 0, 0))
    sweep(WHITE, [(0, -.22, 55), (0, 1.34, 56.86), (0, 3.05, 57.99)], [2.11, 1.29, .37])
    eyes(3.53, -7.14, 50.46, .96, 'D77C1E', 23, DARK, happy=True)
    for s in SIDES:
        stroke(DARK, [(s*3.04, -7.65, 52.16), (s*4.45, -7.02, 52.28), (s*5.63, -6.13, 52.08)], .36)
    # Duas faces do bico com a ponta espessa para a escala de mesa.
    sweep(ORANGE, [(0, -5.59, 46.63), (0, -9.18, 46.21), (0, -14.58, 45.59)],
          [3.17, 1.88, .74], flat=.49)
    sweep(GOLD, [(0, -5.21, 47.99), (0, -9.33, 47.58), (0, -14.62, 45.91)],
          [3.43, 2.21, .74], flat=.63)
    for s in SIDES:
        ball(BRASS, (s*1.63, -8.72, 48.62), (.26, .73, .23), (7, 0, s*11))


def cleo():
    base(BLUE)
    bird('2D58AB', SILVER, '3562C4', False)
    ball('234EAB', (0, -.16, 39.09), (9.15, 8.35, 8.53))
    for i in range(3):
        ball('274F96' if i == 1 else BLUE, (0, 3.53+i*1.31, 45.35-i*1.39),
             (3.44, 5.58, 1.88), (-16-i*4, 0, 0))
    for s in SIDES:
        ball(GOLD, (s*4.47, -7.11, 40.51), (2.64, 1.42, 2.88), (0, 0, s*28))
        ball(GOLD, (s*3.34, -7.74, 36.18), (2.47, 1.41, 1.31), (0, -s*17, s*29))
        a = (90, 0, s*90)
        disc(NIGHT, (s*8.68, -.15, 39.23), 3.94, 1.84, a)
        disc(SILVER, (s*9.69, -.15, 39.23), 3.43, 1.55, a)
        disc(TEAL, (s*10.51, -.15, 39.23), 2.42, 1.26, a)
        disc(AQUA, (s*11.12, -.15, 39.23), 1.14, .81, a)
    eyes(4.64, -8.12, 40.72, .94, '9B5624', 27, BROWN, happy=True)
    ball(DARK, (0, -8.26, 35.87), (3.56, 2.99, 2.17))
    sweep(NIGHT, [(0, -5.71, 38.16), (0, -9.51, 38.66),
                  (0, -12.42, 37.14), (0, -12.21, 34.09)], [3.92, 3.32, 2.26, .53])
    stroke(DARK, [(9.74, -1.51, 38.17), (8.45, -6.36, 36.31), (5.77, -9.01, 35.51)], .68)
    ball(TEAL, (5.77, -9.01, 35.51), (1.83, 1.11, 1.12))


def dona_florinda():
    base(GREEN)
    fur = 'A76838'
    suit('6CB7A6', GREEN, TEAL, '9E6340', backpack='CFAB68', belt=LEATHER, patch=False,
         left=((-8.58, -6.29, 19.53), (-10.09, -.63, 20.28)),
         right=((7.06, -5.92, 18.03), (9.31, -.71, 20)))
    for s in SIDES:
        stroke('356143', [(s*5.21, -3.16, 26.82), (s*4.09, -5.31, 24.31),
                          (s*3.46, -5.94, 22.46)], .92)
        disc(GOLD, (s*3.45, -6.93, 22.48), .57, .65, (90, 0, 0))
    # Avental com bolso, dois ramos e uma flor.
    ball('356143', (0, -5.96, 19.43), (5.29, 1.11, 4.22), box=4)
    ball(GREEN, (0, -6.16, 15.61), (6.36, 1.16, 3.48), box=5)
    ball('356143', (0, -6.87, 15.39), (4.29, .99, 1.88), box=4)
    for t in np.arange(5)*2*np.pi/5:
        ball('F88384', (1.23*np.sin(t), -7.13, 20.97+1.23*np.cos(t)), (.91, .53, .91))
    ball(GOLD, (0, -7.42, 20.97), .81)
    for s in SIDES:
        ball('98D16E', (s*1.21, -7.22, 17.8), (.79, .6, 1.54), (0, s*53, 0))
    ball(fur, (0, -.16, 36.97), (10.26, 8.53, 8.9))
    ball('F1C794', (0, -3.47, 37.05), (9.91, 6.08, 7.51))
    for s in SIDES:
        ball('74402E', (s*5.49, -7.31, 37.72), (4.74, 1.78, 2.84), (0, s*22, s*27))
        ball(LEATHER, (s*4.31, -8.37, 38.39), (3.02, 1.2, 2.22), (0, s*22, s*17))
    eyes(4.24, -9.04, 38.13, .89, LEATHER, 19, BROWN, happy=True)
    ball('FCE2BC', (0, -8.43, 35.94), (4.91, 2.62, 3.61))
    ball(COFFEE, (0, -10.65, 36.71), (2.04, 1.32, 1.39))
    ball('C79881', (-.66, -11.81, 37.14), (.51, .26, .33), paint=True)
    stroke(BROWN, [(-3, -10.52, 35.31), (0, -10.78, 34.28), (3, -10.52, 35.31)], .33)
    specs(4.14, -10.21, 38.28, GOLD, 2.63)
    for j in (-1, 0, 1):
        sweep('D8AD79', [(j*1.41-1.38, -2.54, 44.73), (j*1.47-.52, -1.26, 45.53),
                        (j*1.37+.74, -.51, 46.52-abs(j)*.46)], [1.67, 1.07, .21])
    # Regadora presa ao alto pela luva.
    hoop(TEAL, (-8.12, -7.66, 16.64), 3.16, .92, (90, 0, 0))
    disc(SILVER, (-8.31, -7.6, 12.96), 3.38, 5.44)
    disc(TEAL, (-8.31, -7.6, 15.55), 3.61, .84)
    disc(TEAL, (-8.31, -7.6, 10.48), 3.47, .72)
    ball(GREEN, (-8.51, -10.73, 12.97), (1.24, .64, 1.53), (0, 31, 0))
    sweep(SILVER, [(-10.11, -7.42, 12.35), (-12.16, -6.84, 13.54), (-13.53, -6.05, 15.95)],
          [1.86, 1.17, .92])
    disc(TEAL, (-13.46, -6.06, 15.94), 1.61, 1.24, (-21, -36, 0))


def toni():
    base(RUST)
    suit('31405A', 'BE592F', GREY, LEATHER, belt=BROWN, backpack='A45439',
         left=((-10.73, -3.42, 15.76), (-9.62, -1.13, 20.8)),
         right=((8.97, -6.59, 19.14), (9.84, -1.59, 20.07)), patch=False)
    panel('AD5430')
    ball('94735B', (0, -.02, 36.71), (8.67, 7.31, 8.36))
    for s in SIDES:
        ball(BROWN, (s*6.35, -.76, 41.08), (2.58, 2.08, 3.24), (0, s*28, s*21))
    # Focinho cônico de tamanduá com uma listra escura de cada lado.
    sweep('BD926F', [(0, -2.18, 36.9), (0, -7.88, 35.93), (0, -11.88, 34.37),
                     (0, -13.48, 33.21)], [6.09, 3.81, 2.27, 1.51])
    ball(COFFEE, (0, -13.58, 33.12), (1.69, 1.31, 1.42))
    for s in SIDES:
        stroke(COFFEE, [(s*2.36, -9.03, 36.2), (s*4.43, -6.29, 37.66),
                        (s*7.87, -2.91, 38.35)], 1.32)
        a = (90, 0, s*25)
        disc(BROWN, (s*4.35, -6.91, 37.51), 2.75, 1.69, a)
        disc(GREY, (s*4.62, -7.48, 37.51), 2.64, 1.66, a)
        disc(NIGHT, (s*4.91, -8.02, 37.51), 2.14, 1.71, a)
        disc('28607A', (s*5.25, -8.71, 37.51), 1.86, .82, a)
        ball(AZURE, (s*5.11, -9.21, 38.03), (.72, .32, .43), (0, 28, s*25))
        disc(ORANGE, (s*8.36, -.51, 39.88), 2.29, 2.09, (90, 0, s*90))
        disc(DARK, (s*9.43, -.51, 39.88), 1.26, 1.13, (90, 0, s*90))
        stroke(GREY, [(s*8.71, -.58, 39.64), (s*8.44, -1.38, 43.42), (s*6.87, -1.94, 45.62)], 1.08)
    # Máscara basculante erguida acima dos óculos.
    a = (27, 0, 0)
    ball(DARK, (0, -1.17, 44.37), (8.57, 5.74, 3.33), a, box=3.4)
    ball(GREY, (0, -5.21, 44.73), (8.51, 3.09, 4.12), a, box=4)
    ball(NIGHT, (0, -7.74, 45.2), (6.09, 1.38, 2.59), a, box=4)
    ball(TEAL, (0, -8.64, 45.32), (5.22, .83, 1.91), a, box=4)
    ball(AZURE, (-1.47, -9.09, 45.9), (2.68, .42, .35), a)
    for s in SIDES:
        ball(GOLD, (s*6.91, -7.62, 44.48), .51)
    # Cauda em leque e chave de manutenção.
    for i in range(4):
        ball(BROWN if i%2 else '77503D', (i*1.78-5.81, 8.63, 10.52+i*.74),
             (2.72, 2.17, 8.21-i*.61), (18, 39-i*3, -10))
    ball(ORANGE, (8.72, -7.33, 14.86), (1.27, 1.32, 8.86), box=4)
    ball(DARK, (8.71, -7.36, 7.22), (1.76, 1.69, 1.76), box=4)
    ball(GREY, (8.45, -7.37, 22.06), (2.79, 1.71, 1.4), box=4)
    ball(GREY, (10.61, -7.37, 24.32), (1.14, 1.69, 2.41), box=4)
    ball(SILVER, (8.45, -7.37, 26.13), (2.88, 1.71, 1.02), box=4)
    disc(GOLD, (8.33, -9.02, 22.02), .73, .8, (90, 0, 0))


def caju():
    base('FFBC50')
    ochre, tan = 'D78E46', 'FFCB7F'
    suit('DEAC66', AQUA, BROWN, LEATHER, belt=LEATHER, backpack=TEAL,
         left=((-9.64, -5.67, 21.53), (-10.16, -.86, 19.24)),
         right=((8.74, -5.81, 16.41), (9.83, -.67, 20.37)))
    # Cauda anelada com curva subindo junto da mochila.
    pts = [(0, 5.13, 14.13), (4.66, 8.82, 10.53), (9.34, 8.12, 11.18),
           (11.78, 6.74, 13.89), (12.45, 5.29, 17.46), (12.34, 3.16, 20.69)]
    sweep(tan, pts, [2.38, 2.1, 1.99, 1.98, 1.97, 1.97])
    for a, b in zip(pts, pts[1:]):
        p = (np.array(a)+np.array(b))*.5
        d = (np.array(b)-np.array(a))/np.linalg.norm(np.array(b)-a)
        sweep(BROWN, [p-d*.82, p+d*.82], 2.12)
    ball(BROWN, pts[-1], 2.08)
    # Bandana com nó lateral.
    hoop(ORANGE, (0, 0, 28.01), 7.4, 1.39, aspect=.97)
    ball(GOLD, (0, -6.53, 27.22), (5.3, 1.74, 1.97))
    sweep(GOLD, [(0, -6.75, 27.56), (0, -6.69, 25.93), (0, -6.56, 23.67)],
          [3.39, 2.57, .7], flat=.46)
    ball(GOLD, (7.31, -3.21, 27.82), 2.01)
    ball(ORANGE, (8.42, -3.9, 25.43), (1.54, 1.72, 3.87), (0, -31, 0))
    ball(ochre, (0, -.15, 36.67), (9.39, 8.26, 8.59))
    ball(tan, (0, -2.89, 34.01), (9.16, 6.13, 5.29))
    for s in SIDES:
        # Orelhas em ponta com interior salmão.
        for color, y, z, r in [(BROWN, 0, 0, 3.98), (ochre, -.84, -.51, 3.55), (PINK, -1.71, -.41, 2.58)]:
            sweep(color, [(s*5.81, y, 40.57+z), (s*7.33, y-.12, 44.14+z),
                          (s*8.41, y-.13, 47.86+z)], [r, r*.69, r*.11], flat=.65)
        for i in range(3):
            ball(BROWN, (s*(7.28+.33*i), -5.06-.14*i, 39.68-i*2.54),
                 (1.03, 1.19, .84), (0, -s*33, s*24))
            ball(BROWN, (s*(7.03-.29*i), -6.54-.27*i, 35.33-i*.99),
                 (1.68, .42, .27), (0, -s*(i-1)*19, s*39))
    for i in range(-2, 3):
        ball(BROWN, (i*1.71, -5.38+abs(i)*.42, 42.59-abs(i)*.23), (.55, 1.15, 2.37), (-38, i*18, 0))
    eyes(3.89, -7.63, 38.01, 1.08, '5E9C4C', 25, BROWN)
    for s in SIDES:
        ball(PEARL, (s*1.99, -8.31, 34.71), (3.15, 2.17, 2.26))
        stroke(BROWN, [(0, -10.05, 34.62), (s*1.31, -10.23, 33.83), (s*2.44, -10.34, 34.06)], .28)
    ball('B75047', (0, -10.09, 35.43), (1.53, .98, .91))
    # Radar portátil e bússola.
    disc(NAVY, (-9.63, -6.33, 23.92), 3.56, 1.96, (90, 0, -19))
    disc(AQUA, (-9.88, -7.11, 23.92), 2.95, 1.1, (90, 0, -19))
    gem(WHITE, (-9.97, -7.53, 23.92), 2.34, 4, .8, (0, 17, -19))


def professor_boto():
    base(PINK)
    c = 'EE91A4'
    suit('F7E3DA', PINK, GREY, c, belt=SILVER, backpack=SILVER, patch=False,
         left=((-7.12, -6.68, 20.91), (-9.67, -.89, 19.46)),
         right=((10.12, -4.37, 16.8), (9.79, -.74, 20.18)))
    panel(WHITE)
    # Uma cauda com dois lobos sustenta a silhueta de boto-cor-de-rosa.
    sweep(c, [(0, 4.12, 14.15), (4.73, 8.84, 11.16), (8.26, 8.61, 9.14),
              (10.85, 7.46, 10.84)], [3.41, 2.68, 1.94, 1.69])
    for s in SIDES:
        sweep(c, [(10.09, 7.91, 10.32), (11.33+s*1.41, 7.27, 12.11+s*1.49),
                  (12.11+s*2.33, 6.17, 13.37+s*3.49)], [2.23, 2.21, .51], flat=.59)
    ball(c, (0, -.18, 37.66), (9.77, 8.84, 9.53))
    ball('FFD2CE', (0, -2.64, 33.69), (8.29, 7.68, 5.3))
    ball('F393AB', (0, -4.06, 38.16), (8.82, 6.73, 8.31))
    ball('FFD2CE', (0, -9.16, 34.62), (5.76, 5.83, 1.98), (-4, 0, 0))
    ball(c, (0, -9.21, 35.93), (5.81, 5.72, 2.31), (-5, 0, 0))
    stroke(ROSE, [(-5.8, -9.41, 35.65), (-4.18, -12.85, 35.59), (0, -14.74, 35.41),
                  (4.18, -12.85, 35.59), (5.8, -9.41, 35.65)], .33)
    eyes(5.28, -9.37, 38.47, .83, NAVY, 23, ROSE, happy=True)
    for s in SIDES:
        ball('F37990', (s*6.48, -8.17, 36.33), (1.26, .49, .62), (0, 0, s*31))
        a = (90, 0, s*90)
        disc(GREY, (s*9.34, -.47, 38.21), 3.18, 1.44, a)
        disc(SILVER, (s*10.01, -.47, 38.21), 2.77, 1.23, a)
        disc(AQUA, (s*10.63, -.47, 38.21), 1.83, .88, a)
    # Tablet de coleta de espectros.
    a = (0, -12, -17)
    ball(GREY, (-6.09, -8.66, 22.72), (3.89, 1.08, 5.28), a, box=5)
    ball(NIGHT, (-6.31, -9.26, 22.66), (3.53, .82, 4.74), a, box=5)
    ball(TEAL, (-6.51, -9.62, 23.28), (3.19, .77, 3.56), a, box=5)
    signal = [(-8.76, -9.63, 23.03), (-7.47, -10.09, 23.12), (-7.16, -10.27, 24.81),
              (-6.19, -10.49, 21.98), (-5.42, -10.56, 23.52), (-4.18, -10.96, 23.89)]
    for a, b in zip(signal, signal[1:]):
        stroke(AQUA, [a, b], .31)
    ball(WHITE, (-5.65, -10.05, 19.01), (.89, .48, .42), a)


MODELS = {
    "heloisa": heloisa, "gustavo": gustavo, "luna": luna, "ricardo": ricardo,
    "ze-das-estrelas": ze_das_estrelas, "mimi": mimi, "estela": estela,
    "dona-florinda": dona_florinda, "toni": toni, "caju": caju,
    "professor-boto": professor_boto, "cleo": cleo,
}


if __name__ == "__main__":
    for name in sys.argv[1:] or MODELS:
        PARTS.clear()
        MODELS[name]()
        save(name)

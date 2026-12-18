"""Monta e verifica as mesas 3MF de 256 × 256 mm a partir dos STLs.

Execute após gerar as peças e personagens. Cada arquivo contém apenas a
geometria, em milímetros, e as posições de impressão. O fatiamento é local.
"""
import argparse
import io
import itertools
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

import numpy as np
import shapely
import trimesh

SITE = Path(__file__).resolve().parents[1] / 'site'
DEST = SITE / 'mesas'
BED = 256
MARGIN = 20
GAP = 8
KEEP_OUT = 35
SECTORS = ['estufa', 'mineracao', 'cristais', 'observatorio']
MODULES = ['foguete-1-base', 'foguete-2-propulsor', 'foguete-3-cabine', 'foguete-4-ogiva']

TYPES = '''<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
 <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
 <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>'''
RELS = '''<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
 <Relationship Target="/3D/3dmodel.model" Id="model" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>
</Relationships>'''


@dataclass(frozen=True)
class Part:
    name: str
    x: float = BED / 2
    y: float = BED / 2
    angle: float = 0

    def pose(self, mesh):
        # Centralizar a caixa projetada depois de girar a peça em torno de Z.
        t = trimesh.transformations.rotation_matrix(np.radians(self.angle), [0, 0, 1])
        coords = trimesh.transform_points(mesh.vertices, t)
        lo, hi = coords.min(axis=0), coords.max(axis=0)
        t[:2, 3] = [self.x, self.y] - (lo[:2] + hi[:2]) / 2
        t[2, 3] = -lo[2]
        return t


def layouts():
    yield '01-peoes', [
        Part('heloisa', 99, 99), Part('gustavo', 157, 99),
        Part('luna', 99, 157), Part('ricardo', 157, 157),
    ]
    yield '02-aliados', [Part('ze-das-estrelas', 72), Part('mimi'), Part('estela', 184)]
    yield '03-npcs', [
        Part('dona-florinda', 70, 100), Part('toni', 128, 100), Part('caju', 186, 100),
        Part('professor-boto', 99, 156), Part('cleo', 157, 156),
    ]
    yield '04-base-central', [Part('base-central')]
    for index, sector in enumerate(SECTORS, 5):
        yield f'{index:02}-{sector}', [
            Part(f'missao-{sector}', 67, 84),
            Part(f'trilha-a-{sector}', 148, 84),
            Part(f'trilha-b-{sector}', 209, 84),
            Part(f'orbita-{sector}', 94, 186, 45),
            Part('estrela', 202, 186),
        ]
    yield '09-marcos', [
        Part(f'marco-{sector}', 99 + (i % 2)*58, 99 + (i // 2)*58)
        for i, sector in enumerate(SECTORS)
    ]
    # Cada coluna contém um foguete completo, com a base na frente.
    yield '10-foguetes', [
        Part(module, x, y)
        for x in (47, 101, 155, 209)
        for module, y in zip(MODULES, (63, 118, 166, 210))
    ]
    yield '11-energias', [
        Part('energia', 48+32*column, 68+30*row)
        for row in range(5) for column in range(6)
    ]
    yield '12-dado', [Part('dado')]
    yield '13-celula', [Part('celula')]


def number(x):
    return f'{x:.12f}'.rstrip('0').rstrip('.') if abs(x) > 5e-13 else '0'


def model_data(title, parts, meshes):
    # A especificação 3MF usa vetores linha, com a translação na última linha.
    ids = {name: i for i, name in enumerate(meshes, 1)}
    stream = io.StringIO()
    stream.write('<?xml version="1.0" encoding="UTF-8"?>\n')
    stream.write('<model unit="millimeter" xml:lang="pt-BR" '
                 'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">\n')
    stream.write(f'<metadata name="Title">Capivara Lunar • {title}</metadata>\n<resources>\n')
    for name, mesh in meshes.items():
        stream.write(f'<object id="{ids[name]}" type="model" name="{name}"><mesh><vertices>\n')
        for x, y, z in mesh.vertices:
            stream.write(f'<vertex x="{number(x)}" y="{number(y)}" z="{number(z)}"/>\n')
        stream.write('</vertices><triangles>\n')
        for a, b, c in mesh.faces:
            stream.write(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>\n')
        stream.write('</triangles></mesh></object>\n')
    stream.write('</resources>\n<build>\n')
    for i, part in enumerate(parts, 1):
        t = part.pose(meshes[part.name])
        transform = ' '.join(map(number, t[:3].T.flat))
        stream.write(f'<item objectid="{ids[part.name]}" partnumber="{part.name}-{i:02}" '
                     f'transform="{transform}"/>\n')
    stream.write('</build>\n</model>\n')
    return stream.getvalue().encode('utf-8')


def package(title, parts, meshes):
    # Nenhuma configuração de impressora, trajetória de bico ou caminho de disco.
    stream = io.BytesIO()
    with ZipFile(stream, 'w') as z:
        entries = [('[Content_Types].xml', TYPES), ('_rels/.rels', RELS),
                   ('3D/3dmodel.model', model_data(title, parts, meshes))]
        for path, data in entries:
            z.writestr(ZipInfo(path), data, compress_type=ZIP_DEFLATED, compresslevel=7)
    return stream.getvalue()


def verify(data, parts, meshes):
    with ZipFile(io.BytesIO(data)) as z:
        assert z.testzip() is None
        assert sorted(z.namelist()) == ['3D/3dmodel.model', '[Content_Types].xml', '_rels/.rels']
    scene = trimesh.load_scene(io.BytesIO(data), file_type='3mf', process=False)
    assert scene.metadata['units'] == 'millimeter'
    assert set(scene.geometry) == set(meshes)
    assert len(scene.graph.nodes_geometry) == len(parts)
    for name, source in meshes.items():
        copy = scene.geometry[name]
        assert copy.is_volume and copy.body_count == 1, name
        np.testing.assert_array_equal(copy.faces, source.faces)
        np.testing.assert_allclose(copy.vertices, source.vertices, rtol=0, atol=1e-9)
        np.testing.assert_allclose(copy.extents, source.extents, rtol=0, atol=1e-9)
    # A distância entre envoltórias convexas é um limite inferior conservador
    # para a folga real. Ela também cobre saliências acima da primeira camada.
    corners = [shapely.box(x, y, x+KEEP_OUT, y+KEEP_OUT)
               for x in (0, BED-KEEP_OUT) for y in (0, BED-KEEP_OUT)]
    outlines = []
    for i, part in enumerate(parts, 1):
        matrix, name = scene.graph[f'{part.name}-{i:02}']
        assert part.name == name
        np.testing.assert_allclose(matrix, part.pose(meshes[name]), rtol=0, atol=1e-9)
        vertices = trimesh.transform_points(scene.geometry[name].vertices, matrix)
        assert abs(vertices[:, 2].min()) < 1e-8
        hull = shapely.MultiPoint(vertices[:, :2]).convex_hull
        assert all(hull.disjoint(corner) for corner in corners), part.name
        outlines.append(hull)
    lo, hi = scene.bounds
    edge = min(*lo[:2], *(BED-hi[:2]))
    gap = min((a.distance(b) for a, b in itertools.combinations(outlines, 2)), default=np.inf)
    assert edge >= MARGIN, edge
    assert gap >= GAP, gap
    return edge, gap, scene.extents


def main(check_only=False):
    sources = {stl.stem: stl for stl in (SITE/'modelos').glob('*/*.stl')}
    plates = dict(layouts())
    counts = Counter(p.name for plate in plates.values() for p in plate)
    expected = {name: 1 for name in sources}
    expected.update(energia=30, estrela=4)
    expected.update({module: 4 for module in MODULES})
    assert counts == expected and counts.total() == 85
    if not check_only:
        DEST.mkdir(exist_ok=True)
    total = 0
    for title, parts in plates.items():
        meshes = {n: trimesh.load_mesh(sources[n]) for n in dict.fromkeys(p.name for p in parts)}
        # Reserve o endereço original da mesa 01 para o projeto nativo da A2L.
        folder = SITE / 'universal' if title == '01-peoes' else DEST
        if not check_only:
            folder.mkdir(exist_ok=True)
        path = folder / f'{title}.3mf'
        data = path.read_bytes() if check_only else package(title, parts, meshes)
        edge, gap, dims = verify(data, parts, meshes)
        if not check_only:
            path.write_bytes(data)
        total += len(data)
        gap_label = f'{gap:.2f} mm' if np.isfinite(gap) else 'única'
        print(f'{title:<19} {len(parts):2d} un.      {dims.round(1)} mm   '
              f'borda {edge:.2f} mm   folga {gap_label}')
    print(f'{len(plates)} mesas, {counts.total()} peças, {total / (2**20):.2f} MiB')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='verificar os arquivos existentes sem regravá-los')
    main(parser.parse_args().check)

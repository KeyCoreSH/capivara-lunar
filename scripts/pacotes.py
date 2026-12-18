"""Empacota somente as entregas públicas do jogo. Executado no Pages e localmente."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from hashlib import sha256
from xml.etree import ElementTree
import json
import struct

site = Path(__file__).resolve().parents[1]/'site'
destino = site/'arquivos'
destino.mkdir(exist_ok=True)
modelos = site/'modelos'
pecas = modelos/'pecas'
colecao = modelos/'personagens'
pdfs = site/'imprimir'
mesas = sorted((site/'mesas').glob('*.3mf'))
personagens = sorted(colecao.glob('*.stl'))
itens = sorted(pecas.glob('*.stl'))
cores = sorted(modelos.glob('*/*.glb'))
assert (len(personagens),len(itens),len(cores),len(mesas))==(12,29,21,13)

for arquivo in itens+personagens:
    data=arquivo.read_bytes()
    n=struct.unpack_from('<I',data,80)[0]
    assert n>10 and len(data)==84+n*50, arquivo
for arquivo in cores:
    data=arquivo.read_bytes()
    magic,v,total,n,typ=struct.unpack_from('<4sIII4s',data)
    assert (magic,v,total,typ)==(b'glTF',2,len(data),b'JSON')
    scene=json.loads(data[20:20+n])
    assert scene['meshes'] and scene['scenes'] and (site/'arte'/(arquivo.stem+'.webp')).is_file()
    assert not any('uri' in b for b in scene['buffers'])
quantidade=0
for mesa in mesas:
    with ZipFile(mesa) as z:
        assert z.testzip() is None
        xml=ElementTree.fromstring(z.read('3D/3dmodel.model'))
        assert xml.attrib['unit']=='millimeter'
        quantidade+=len(xml.findall('.//{*}build/{*}item'))
assert quantidade==85
def pacote(nome, arquivos):
    saida=destino/(nome+'.zip')
    assert len(arquivos)==len(set(arquivos))
    with ZipFile(saida,'w') as zipfile:
        for arquivo in sorted(arquivos):
            assert not arquivo.is_symlink()
            info=ZipInfo(str(arquivo.relative_to(site)),(2026,12,18,0,0,0))
            info.external_attr=0o100644<<16
            zipfile.writestr(info,arquivo.read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=6)
    with ZipFile(saida) as leitura:
        assert leitura.testzip() is None and len(leitura.namelist())==len(arquivos)
    print(nome,len(arquivos),'arquivos',round(saida.stat().st_size/2**20,2),'MiB')
    return saida
papel = [pdfs/(x+'.pdf') for x in ('tabuleiro','cartas','fichas','regras')]
impressos=papel+[pdfs/'tabuleiro-inteiro.pdf',pdfs/'montagem.pdf']
for pdf in impressos:
    assert pdf.read_bytes()[:5]==b'%PDF-'
guia=[pecas/'Montagem.md',pdfs/'montagem.pdf']
base=[a for a in itens if a.stem not in {'energia','celula','dado'} and not a.stem.startswith('foguete-')]
foguete=[a for a in itens if a.stem.startswith('foguete-') or a.stem=='celula']
assert len(base)==22 and len(foguete)==5
arquivos=impressos+personagens+itens+cores+mesas+[pecas/'Montagem.md']
pacotes=[
    pacote('jogo-a4',papel),
    pacote('mesas',mesas+guia),
    pacote('personagens',personagens+list(colecao.glob('*.glb'))+[pdfs/'montagem.pdf']),
    pacote('tabuleiro',base+guia+[pecas/'tabuleiro.glb']),
    pacote('foguete',foguete+guia+[pecas/'foguete.glb']),
    pacote('capivara-lunar',arquivos)
]
with (destino/'SHA256SUMS.txt').open('w') as f:
    for path in sorted(arquivos+pacotes):
        print(sha256(path.read_bytes()).hexdigest(),path.relative_to(site),sep='  ',file=f)

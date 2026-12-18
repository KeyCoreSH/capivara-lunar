"""Cria os dois manuais A4 a partir do conteúdo da edição na web."""
import io, json, re, subprocess
from pathlib import Path
from fontTools.ttLib import TTFont as Font
from fontTools.varLib.instancer import instantiateVariableFont
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab import rl_config

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'site'
W,H=A4
X=39
WIDTH=W-2*X
INK='#101B38'
BLUE='#263B67'
BRASS='#865312'
GOLD='#FFD167'
rl_config.useA85=0
for tag,family,weight in [('Title','Baloo2',800),('Body','Nunito',600),('Bold','Nunito',900)]:
    data=io.BytesIO()
    instantiateVariableFont(Font(ROOT/'scripts/insumos'/f'{family}.ttf',recalcTimestamp=False),
                            {'wght':weight},updateFontNames=True).save(data)
    data.seek(0)
    pdfmetrics.registerFont(TTFont(tag,data))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='Bold')
def texto(x,y,t,fonte='Body',tam=11,cor=INK,right=False):
    c.setFillColor(HexColor(cor))
    c.setFont(fonte,tam)
    (c.drawRightString if right else c.drawString)(x,y,t)
def ilustra(id,x,y,larg,alt=None):
    c.drawImage(ImageReader(str(SITE/'arte'/f'{id}.webp')),x,y,larg,alt or larg,mask='auto',preserveAspectRatio=True)
def caixa(x,y,w,h,cor,raio=12):
    c.setFillColor(HexColor(cor))
    c.roundRect(x,y,w,h,raio,stroke=0,fill=1)
def pagina(n,total,ed):
    texto(X,H-38,'CAPIVARA LUNAR','Title',14)
    texto(W-X,H-38,ed.upper(),'Bold',10,BLUE,True)
    caixa(X,H-48,WIDTH,1.3,'#BAC7DA',0)
    caixa(X,48,WIDTH,1.3,'#BAC7DA',0)
    texto(X,29,'Missão Artemis-Capivara    /    Edição de mesa 1.0','Bold',10,BLUE)
    texto(W-X,29,f'{n:02}   /   {total:02}','Bold',10,BLUE,True)
def titulo(y,nome):
    texto(X,y-24,nome,'Title',25)
    return y-36
def blocos(y,paragrafos,tamanho=11.5,w=WIDTH,x=X,gap=8,cor=INK):
    style=ParagraphStyle('regra',fontName='Body',fontSize=tamanho,leading=tamanho*1.34,textColor=HexColor(cor))
    for p in paragrafos:
        d=Paragraph(p,style)
        h=d.wrap(w,2000)[1]
        d.drawOn(c,x,y-h)
        y-=h+gap
    print('Fim de bloco em',round(y,1))
    assert y>49,paragrafos[-1]
    return y
def arquivo(id,title):
    doc=Canvas(str(SITE/'imprimir'/f'{id}.pdf'),pagesize=A4,invariant=True,pageCompression=1)
    doc.setAuthor('Capivara Lunar')
    doc.setTitle('Missão Artemis-Capivara • '+title)
    return doc
r=json.loads(subprocess.check_output(['node','--input-type=module','-e',
    "import {regras} from './site/jogo.js'; console.log(JSON.stringify(regras))"],cwd=ROOT))
def reg(y,i,tamanho=11.5,gap=8):
    return blocos(titulo(y,r[i][0]),r[i][1],tamanho,gap=gap)
c=arquivo('regras','Como jogar')
pagina(1,4,'Como jogar')
ilustra('capa',X,556,WIDTH,WIDTH*827/1902)
texto(55,695,'Capivara','Title',44,'#FFFAEB')
texto(55,654,'Lunar','Title',52,GOLD)
texto(56,624,'MISSÃO ARTEMIS-CAPIVARA','Bold',11,'#FFF5DC')
texto(56,604,'2 a 4 pessoas  •  30 a 45 minutos','Bold',10.8,'#FFFFFF')
y=reg(543,0,11.6)
for i,id in enumerate(('heloisa','gustavo','luna','ricardo')):
    tam=min(116,y-91)
    ilustra(id, X+WIDTH*(i+.5)/4-tam/2,90,tam)
    c.setFont('Bold',11)
    c.setFillColor(HexColor(BLUE))
    c.drawCentredString(X+WIDTH*(i+.5)/4,72,['Heloísa','Gustavo','Luna','Ricardo'][i])
c.showPage()
pagina(2,4,'O turno')
y=reg(780,1)
y=reg(y-8,2)
tam=min(158,y-70)
caixa(X,62,WIDTH,tam+10,'#EEF3F9')
ilustra('tabuleiro',X+9,67,tam)
blocos(62+tam/2+34,['<strong>Exemplo de movimento</strong>','Da Base, um 3 leva você pela Estrela e pela casa de setor até o raio do ramo. Receba 1 Energia pela chegada. Não compre um Cordel pela Estrela que atravessou.'],10.7,WIDTH-tam-42,X+tam+21,gap=4)
c.showPage()
pagina(3,4,'A missão de cada um')
y=reg(780,3,11.5,7)
for i,id in enumerate(('estufa','mineracao','cristais','observatorio')):
    ilustra('marco-'+id,X+WIDTH*(i+.5)/4-40,y-80,80)
y=reg(y-87,4,11.2,7)
c.showPage()
pagina(4,4,'A volta à Base')
caixa(X,596,WIDTH,177,'#E7EEF7')
ilustra('foguete',X+24,605,157)
ilustra('celula',X+149,609,45)
texto(X+215,706,'A última missão','Title',29)
blocos(691,['<strong>4 módulos  •  5 Energias  •  1 lançamento</strong>','Volte à Base para testar o foguete. A célula de Hélio-3 fica no centro até alguém conseguir decolar.'],11.2,WIDTH-232,X+215)
y=reg(577,5,11.8,10)
reg(y-22,6,11.2,8)
c.showPage()
c.save()

montagem=(SITE/'modelos/pecas/Montagem.md').read_text()
def extrair(secao):
    raw=montagem.split('## '+secao+'\n')[1].split('\n## ')[0]
    linhas=[re.sub(r'^(?:- |[0-9]+\. )','',x) for x in raw.splitlines() if x and not x.startswith('|')]
    return [re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',x).replace('`','') for x in linhas]
c=arquivo('montagem','Guia de montagem')
pagina(1,3,'Impressão 3D')
y=titulo(780,'O que imprimir')
y=blocos(y,['Reserve <b>73 × 73 cm</b> para o tabuleiro e deixe espaço para as cartas e os foguetes. Para quatro pessoas, são <b>77 peças</b> com os peões. As oito figuras de coleção são opcionais. Imprima também as 32 cartas.'])
linhas=[
 ('Componente','Quantidade','Dimensões em mm'),
 ('Base Central','1','163 × 163 × 8,8'),
 ('Estrelas','4','53 × 46 × 5,2'),
 ('Órbitas','1 por setor','123 × 123 × 5,2'),
 ('Trilhas A e B','1 par por setor','52 × 94 × 5,2 cada'),
 ('Hexágonos de missão','1 por setor','90 × 88 × 5,4'),
 ('Marcos de missão','1 por setor','Ø 34 × 22,4 a 35,1'),
 ('Peões','1 por pessoa','Ø 30 × 46,2 a 59,1'),
 ('Foguetes','4 módulos por pessoa','97,2 de altura montado'),
 ('Energia Solar','30','20 × 17,6 × 3,2'),
 ('Dado lunar','1','22 × 22 × 22'),
 ('Célula de Hélio-3','1','Ø 11 × 18'),
]
for i,linha in enumerate(linhas):
    y-=25
    caixa(X,y,WIDTH,25,BLUE if not i else ('#E9EFF8' if i%2 else '#F6F8FC'),0)
    for x,d in zip([X+11,X+182,W-X-10],linha):
        texto(x,y+8,d,'Bold' if i==0 or d==linha[0] else 'Body',10.7,'#FFFFFF' if not i else INK,x==W-X-10)
y=titulo(y-18,'STL, GLB ou 3MF?')
y=blocos(y,[
    '<b>STL</b> traz a geometria de uma peça em milímetros. Replique o arquivo no fatiador conforme a tabela. A pasta personagens tem 12 figuras e a pasta pecas tem 29 desenhos.',
    '<b>GLB</b> mostra a referência em cores e os conjuntos montados. Para levar essas cores ao objeto físico, use a pintura do fatiador ou pinte a peça depois da impressão.',
    '<b>3MF</b> reúne 13 mesas. Na A2L, abra mesas/01-peoes.3mf como projeto no Bambu Studio para carregar os suportes em árvore. Use bico de 0,4 mm, PETG e placa PEI texturizada. Para outras máquinas, use universal/01-peoes.3mf e configure o fatiador. Imprima uma só versão da mesa 01.'
],11.2)
for i,id in enumerate(('dado','energia','celula','foguete')):
    tam=min(y-66,96)
    ilustra(id,X+WIDTH*(i+.5)/4-tam/2,62,tam)
c.showPage()
pagina(2,3,'Encaixes e trilhas')
y=titulo(780,'Monte as 21 peças do tabuleiro')
ilustra('tabuleiro',X+102,438,314)
y=blocos(433,extrair('Monte as 21 peças do tabuleiro')[:5],11, gap=6)
for i,(id,txt) in enumerate([('estufa','Norte • Estufa'),('mineracao','Leste • Mineração'),('cristais','Sul • Cristais'),('observatorio','Oeste • Observatório')]):
    cx=X+WIDTH*(i+.5)/4
    tam=min(y-99,96)
    ilustra('marco-'+id,cx-tam/2,90,tam)
    c.setFont('Bold',10.2)
    c.setFillColor(HexColor(BLUE))
    c.drawCentredString(cx,72,txt)
c.showPage()
pagina(3,3,'Ajustes e testes')
y=titulo(780,'Primeira impressão')
y=blocos(y,extrair('Como imprimir')[1:]+['Para as miniaturas, comece com camadas de 0,12 mm. Inspecione os suportes no queixo, braços e acessórios. As figuras têm aro aberto para deixar o rosto à vista.'],11, gap=7)
y=titulo(y-12,'Monte o foguete')
ilustra('foguete',W-X-118,y-210,118,211)
y=blocos(y,extrair('Monte o foguete'),11,WIDTH-126,gap=9)
y=titulo(y-10,'Verificação do protótipo')
blocos(y,[*extrair('Verificação do protótipo'),
      '<b>Miniaturas.</b> Os 12 personagens também foram fatiados individualmente com bico de 0,4 mm, PLA Basic e camadas de 0,12 mm. Use suportes em árvore automáticos. <b>Para Luna, deixe “Somente na placa de construção” desmarcado.</b> No teste, essa restrição deixou duas áreas sem apoio. Confira os suportes antes de imprimir a mesa de peões.'],10.8)
c.showPage()
c.save()

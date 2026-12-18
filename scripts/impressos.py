"""Versão de mesa em A4. Defina CAPIVARA_PACOTE para apontar ao pacote de arte."""
import io
import math
import os
import random
from pathlib import Path

from fontTools.ttLib import TTFont as Font
from fontTools.varLib.instancer import instantiateVariableFont
from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / 'scripts' / 'insumos'
DEST = ROOT / 'site' / 'imprimir'
GALLERY = Path(os.environ.get('CAPIVARA_PACOTE', Path.home() / 'Downloads' / 'Capivara_Lunar_Pacote_Completo'))
DEST.mkdir(exist_ok=True, parents=True)
rl_config.useA85 = 0

# Artwork placement uses a common reference width of 690 units. Draw the
# original directly into the PDF with a vector clipping path at print size.
def image_file(folder, number):
    return str(next(GALLERY.glob(f'{folder:02}_*/{number:02}_*.png')))


CARD = image_file(3, 5)
CAST = image_file(1, 0)
SCENE = image_file(2, 1)


def add_font(tag, family, weight):
    output = io.BytesIO()
    variable = Font(FONTS / f'{family}.ttf', recalcTimestamp=False)
    static = instantiateVariableFont(variable, {'wght': weight}, updateFontNames=True)
    static.save(output)
    output.seek(0)
    pdfmetrics.registerFont(TTFont(tag, output))


add_font('Title', 'Baloo2', 800)
add_font('Text', 'Nunito', 600)
add_font('Bold', 'Nunito', 900)
INK = '#101B38'
MID = '#192B52'
SLATE = '#586780'
WHITE = '#FFFFFF'
PAPER = '#FFFCF3'
GOLD = '#E8BB70'
BRASS = '#926021'
FROST = '#CCD5DF'
DARKS = ['#245A40', '#135566', '#563F80', '#824B12']
HUES = ['#8DCFA1', '#65D9D5', '#C0A6EC', '#F5C26A']
TINTS = ['#E3F1DD', '#D2F1F1', '#EBE3F9', '#FFF0CF']
SUITS = ['Verde', 'Turquesa', 'Lilás', 'Dourado']
SECTORS = ['Estufa Lunar', 'Mineração', 'Caverna dos Cristais', 'Observatório']
GUIDES = ['Dona Florinda', 'Toni Faísca', 'Professor Boto', 'Zé das Estrelas e Cléo']
PARTS = ['Base e aletas', 'Propulsor', 'Cabine', 'Ogiva']
MISSIONS = ['Colheita da Estufa', 'Motor da Escavadeira', 'Eco dos Cristais', 'Rota das Estrelas']
HEROES = ['Heloísa', 'Gustavo', 'Luna', 'Ricardo']
PORTRAITS = [(326, 210, 88), (218, 182, 106), (297, 117, 71), (582, 108, 79)]
PLAYER = ['#F6BF63', '#EA9162', '#6ADEDA', '#9DBDEB']
SKILLS = [
    ('Caderno de Cordel', 'Ao comprar um Cordel, olhe uma carta a mais, fique com uma e descarte o restante.'),
    ('Engenhoca Improvisada', 'Uma vez por turno, gaste 1 Energia para somar ou subtrair 1 do resultado numérico do dado.'),
    ('Propulsão Econômica', 'Se terminar o movimento numa casa ocupada por outro peão, ganhe 1 Energia.'),
    ('Salto de Baixa Gravidade', 'Você pode saltar crateras e casas ocupadas sem contar essas casas no movimento.'),
]
# Coordenação com scripts/componentes.py: a partir do norte e em sentido horário.
N, E, S, W = 0, 1, 2, 3


def new_pdf(stem, title, size=A4, paper='A4'):
    c = Canvas(str(DEST / (stem + '.pdf')), pagesize=size, invariant=True, pageCompression=1,
               lang='pt-BR', initialFontName='Text')
    c.setTitle(f'Capivara Lunar • {title}')
    c.setSubject('Missão Artemis-Capivara • Impressão em ' + paper)
    c.setAuthor('Capivara Lunar')
    c.setCreator('Capivara Lunar')
    return c


def start(c):
    c.scale(mm, mm)
    c.setLineCap(1)
    c.setLineJoin(1)


def paint(c, fill=None, stroke=None, lw=.3):
    if fill:
        c.setFillColor(HexColor(fill))
    if stroke:
        c.setLineWidth(lw)
        c.setStrokeColor(HexColor(stroke))
    return {'fill': int(bool(fill)), 'stroke': int(bool(stroke))}


def rect(c, x, y, w, h, color=None, stroke=None, lw=.3, r=0):
    c.roundRect(x, y, w, h, r, **paint(c, color, stroke, lw))


def dot(c, x, y, r, color=None, stroke=None, lw=.3):
    c.circle(x, y, r, **paint(c, color, stroke, lw))


def line(c, x, y, xx, yy, color, lw=.3):
    paint(c, stroke=color, lw=lw)
    c.line(x, y, xx, yy)


def shape(c, coords, color=None, stroke=None, lw=.3):
    path = c.beginPath()
    path.moveTo(*coords[0])
    for xy in coords[1:]:
        path.lineTo(*xy)
    path.close()
    c.drawPath(path, **paint(c, color, stroke, lw))


def polar(r, a):
    t = math.radians(a)
    return r * math.sin(t), r * math.cos(t)


def regular(c, x, y, r, sides, color, stroke=None, lw=.3, turn=0):
    shape(c, [(x + u, y + v) for u, v in (polar(r, turn + n * 360 / sides) for n in range(sides))],
          color, stroke, lw)


def star(c, x, y, r, color, n=5, k=.50, stroke=None, lw=.3):
    shape(c, [(x + u, y + v) for u, v in (polar(r if i % 2 == 0 else k * r, i * 180 / n)
                                         for i in range(n * 2))], color, stroke, lw)


def bolt(c, x, y, r, color):
    shape(c, [(x + r * u, y + r * v) for u, v in
              [(.13, 1), (-.66, -.14), (-.06, -.14), (-.33, -1), (.70, .15), (.12, .15), (.55, 1)]], color)


def text(c, x, y, s, pt=10, color=INK, font='Text', align='center', limit=None):
    if limit is not None:
        pt = min(pt, pt * limit * mm / max(1, pdfmetrics.stringWidth(s, font, pt)))
    c.setFont(font, pt / mm)
    c.setFillColor(HexColor(color))
    {'left': c.drawString, 'center': c.drawCentredString, 'right': c.drawRightString}[align](x, y, s)


def paragraph(c, x, mid, s, width, pt, n=4, color=INK, font='Text', leading=1.20):
    while True:
        lines = []
        current = ''
        for w in s.split():
            nxt = f'{current} {w}'.strip()
            if pdfmetrics.stringWidth(nxt, font, pt) / mm <= width:
                current = nxt
            else:
                lines.append(current)
                current = w
        lines.append(current)
        if len(lines) <= n:
            break
        pt -= .1
        assert pt >= 8, s
    dy = leading * pt / mm
    for i, s in enumerate(lines):
        text(c, x, mid + dy * ((len(lines)-1)/2 - i) - .34 * pt/mm, s, pt, color, font)


def graphic(c, filename, x, y, w, h, focus, src_width, radius=0):
    """Center the given artwork in the supplied picture frame, with no distortion."""
    c.saveState()
    p = c.beginPath()
    if radius == 'circle':
        p.circle(x, y, w/2)
    else:
        p.roundRect(x-w/2, y-h/2, w, h, radius)
    c.clipPath(p, stroke=0, fill=0)
    sx, sy = focus
    s = w / src_width
    original_h = 690 * 9 / 16
    c.drawImage(filename, x - sx*s, y - (original_h-sy)*s, 690*s, original_h*s)
    c.restoreState()


def sky(c, x, y, w, h, n, seed=1, colors=(FROST, SLATE, GOLD)):
    rng = random.Random(seed)
    for _ in range(n):
        a, b = x + rng.random()*w, y + rng.random()*h
        r = rng.uniform(.09, .29)
        if rng.random() < .14:
            star(c, a, b, r*3.5, rng.choice(colors), 4, .27)
        else:
            dot(c, a, b, r, rng.choice(colors))


def seal(c, x, y, idx, r):
    """Unique suit symbols distinguish even monochrome prints."""
    c.saveState()
    c.translate(x, y)
    c.scale(r, r)
    color = DARKS[idx]
    if idx == N:
        line(c, 0, -.78, 0, .04, color, .13)
        line(c, -.53, -.79, .53, -.79, color, .13)
        for side, size in [(-1, .82), (1, 1)]:
            c.saveState()
            c.translate(0, -.14)
            c.scale(side*size, size)
            p = c.beginPath()
            p.moveTo(0, 0)
            p.curveTo(-.06, .64, .14, .90, .92, .94)
            p.curveTo(.97, .36, .76, -.04, 0, 0)
            c.drawPath(p, **paint(c, color))
            line(c, .03, .05, .53, .55, TINTS[idx], .08)
            c.restoreState()
    elif idx == E:
        for _ in range(8):
            rect(c, -.19, .62, .38, .38, color, r=.05)
            c.rotate(45)
        dot(c, 0, 0, .79, color)
        dot(c, 0, 0, .40, TINTS[idx])
        dot(c, 0, 0, .18, color)
    elif idx == S:
        shape(c, [(0, 1.06), (.7, .35), (.57, -.52), (0, -1.11), (-.57, -.52), (-.7, .35)], color)
        shape(c, [(0, .85), (.34, .31), (.18, -.45), (0, -.88), (-.18, -.45), (-.34, .31)], HUES[idx])
        line(c, -.63, .29, .63, .29, TINTS[idx], .07)
        line(c, 0, .83, 0, -.83, TINTS[idx], .055)
    else:
        c.rotate(28)
        c.ellipse(-1.12, -.24, 1.12, .24, **paint(c, stroke=color, lw=.12))
        dot(c, 0, 0, .69, color)
        for k, v in [(TINTS[idx], .23), (color, .10)]:
            paint(c, stroke=k, lw=v)
            c.arc(-1.12, -.24, 1.12, .24, 138, 264)
        star(c, -.70, .64, .24, color, 4, .3)
    c.restoreState()


def vignette(c, x, y, i, r):
    sx, sy, size = PORTRAITS[i]
    dot(c, x, y, r+.65, PLAYER[i])
    graphic(c, CAST, x, y, 2*r, 2*r, (sx, sy), size, 'circle')
    dot(c, x, y, r, None, INK, .24)


def flag(c, x, y, val, r=3):
    regular(c, x, y, r, 6, INK, GOLD, .29, turn=30)
    text(c, x, y-r*.40, val, r*3.4, PAPER, 'Title')


def trim(c, x, y, w, h, gap=.6, length=1.9):
    for a, sx in [(x, -1), (x+w, 1)]:
        for b, sy in [(y, -1), (y+h, 1)]:
            line(c, a+sx*gap, b, a+sx*(gap+length), b, SLATE, .16)
            line(c, a, b+sy*gap, a, b+sy*(gap+length), SLATE, .16)


def header(c, page, note, width=210, height=297):
    text(c, 12, height-13.2, 'CAPIVARA LUNAR', 11, INK, 'Title', 'left')
    text(c, width-12, height-13.2, note, 8.8, SLATE, 'Bold', 'right')
    star(c, width/2-9, height-12, 1.2, BRASS, 4, .32)
    star(c, width/2+9, height-12, 1.2, BRASS, 4, .32)
    text(c, width/2, height-13.2, page, 9.8, INK, 'Bold')

# Twelve different couplets. Each card appears twice in the Cordel deck.
VERSES = [
    [
        ('Semente de Esperança', 'No chão da Lua, uma semente|guarda um jardim pra toda gente.',
         'Se estiver no setor verde ou na Base, ganhe 2 Energias.'),
        ('Orvalho da Estufa', 'Na folha, uma gota de orvalho|dá novo brilho ao trabalho.',
         'Compre 1 Carta de Cordel e ganhe 1 Energia.'),
        ('Raízes Firmes', 'Se a poeira me fizer tremer,|minha raiz vai me proteger.',
         'Ao parar numa cratera, jogue esta carta para evitar a perda de 1 Energia. Vale como defesa extra.'),
    ],
    [
        ('Turbo de Regolito', 'Até a poeira quer viajar,|pegue impulso pra saltar!',
         'Avance 3 casas extras neste turno.'),
        ('Chave Mestra do Toni', 'Toni abre a passagem,|encurta a nossa viagem.',
         'Vá direto à Missão do setor atual. Para concluir a missão, pague as 4 Energias.'),
        ('Recarga Rápida', 'Se o raio vier de primeira,|vai acender a Lua inteira!',
         'Jogue antes de rolar. Se o primeiro resultado for raio, ganhe 4 Energias em vez de 2. Siga o turno normalmente.'),
    ],
    [
        ('Ressonância Cristalina', 'Um cristal devolve o som,|trocar de lugar é bom!',
         'Troque de posição com outro jogador. Cada um de vocês ganha 1 Energia.'),
        ('Mapa Subterrâneo do Caju', 'No mapa guardado por Caju,|há um túnel de norte a sul.',
         'Fora da Base, vá para a casa oposta do tabuleiro. Imagine um giro de 180 graus em torno da Base.'),
        ('Brilho de Quartzo', 'Faísca roxa no chão,|troco um verso por clarão.',
         'Descarte até 2 outras cartas da mão e receba 2 Energias por carta descartada.'),
    ],
    [
        ('Verso da Saudade', 'Mesmo longe do meu chão,|cabe a Terra na minha mão.',
         'Todos ganham 1 Energia. Você recebe mais 2, num total de 3 Energias.'),
        ('Bússola do Zé das Estrelas', 'Cada estrela que me guia|faz da noite um novo dia.',
         'Escolha um número de 1 a 4 em vez de rolar o dado de movimento.'),
        ('Correio Expresso da Mimi', 'Num bater de asas ligeiro,|Mimi cruza o céu inteiro.',
         'Pague 4 Energias e conclua a missão do setor atual sem mover seu peão.'),
    ]
]


def card_base(c, color):
    rect(c, 0, 0, 65, 86, color)
    rect(c, 1.35, 1.35, 62.3, 83.3, None, GOLD, .23, 2)
    for x in (3.7, 61.3):
        for y in (3.7, 82.3):
            star(c, x, y, 1.36, GOLD, 4, .36)


def card_mission(c, i):
    card_base(c, DARKS[i])
    text(c, 32.5, 79.7, f'MISSÃO  0{i+1}   /   {SUITS[i].upper()}', 9, PAPER, 'Bold')
    graphic(c, CARD, 32.5, 59.8, 53, 34.5, (80 + i*132.7, [170, 169, 160, 200][i]), [90, 95, 84, 97][i], 2)
    rect(c, 6, 42.55, 53, 34.5, None, GOLD, .35, 2)
    dot(c, 32.5, 42.55, 5.5, TINTS[i], DARKS[i], .58)
    seal(c, 32.5, 42.55, i, 3.4)
    text(c, 32.5, 31.1, MISSIONS[i], 16, PAPER, 'Title', limit=56)
    text(c, 32.5, 26.3, SECTORS[i] + '  •  ' + GUIDES[i], 9.3, WHITE, 'Text', limit=55)
    rect(c, 6, 5.8, 53, 16.4, PAPER, r=1.4)
    text(c, 32.5, 16.9, f'Módulo {i+1}   /   {PARTS[i]}', 11, DARKS[i], 'Bold')
    text(c, 32.5, 12.05, 'Pague 4 Energias ou 3 com', 9.8)
    text(c, 32.5, 8.25, f'um Cordel {SUITS[i].lower()}.', 9.8)


def card_skill(c, i):
    card_base(c, INK)
    sky(c, 6, 41, 53, 35, 48, i)
    text(c, 32.5, 79.7, 'HABILIDADE   /   PEÃO', 9, PLAYER[i], 'Bold')
    for r in (18.4, 19.4):
        dot(c, 32.5, 58.0, r, None, SLATE, .16)
    vignette(c, 32.5, 58, i, 16.7)
    text(c, 32.5, 32.4, HEROES[i], 20, PAPER, 'Title')
    text(c, 32.5, 27.7, SKILLS[i][0], 10.8, PLAYER[i], 'Bold', limit=55)
    rect(c, 6, 5.8, 53, 18.9, PAPER, r=1.4)
    paragraph(c, 32.5, 15.33, SKILLS[i][1], 48.5, 9.9, 4)


def card_cordel(c, i, j):
    title, couplet, effect = VERSES[i][j]
    card_base(c, DARKS[i])
    text(c, 32.5, 79.7, 'CORDEL   /   ' + SUITS[i].upper(), 9, PAPER, 'Bold')
    scene = [(171, 86), (515, 86), (172, 284), (519, 285)][i]
    rect(c, 4.9, 5.8, 55.2, 71.2, PAPER, r=1.5)
    graphic(c, SCENE, 32.5, 66.5, 55.2, 21, scene, 336, 1.5)
    rect(c, 4.9, 55.8, 55.2, 1, PAPER)
    dot(c, 32.5, 56.8, 4.9, TINTS[i], DARKS[i], .46)
    seal(c, 32.5, 56.8, i, 3.0)
    text(c, 32.5, 45.4, title, 14.2, DARKS[i], 'Title', limit=50.8)
    for line_idx, words in enumerate(couplet.split('|')):
        text(c, 32.5, 40.5 - 3.87*line_idx, words, 9.5, DARKS[i], 'Text', limit=50)
    for a, b in [(13, 29), (36, 52)]:
        line(c, a, 33.4, b, 33.4, GOLD, .27)
    star(c, 32.5, 33.4, 1.6, BRASS, 4, .41)
    paragraph(c, 32.5, 23.1, effect, 49.8, 9.6, 4)
    rect(c, 5, 5.8, 55, 7.55, TINTS[i], r=1.25)
    text(c, 32.5, 8.57, f'OU   •   Desconto de 1 na Missão 0{i+1}', 8.45, DARKS[i], 'Bold', limit=50.6)


def card_back(c):
    card_base(c, INK)
    for x in (5.9, 59.1):
        for j in range(-3, 4):
            star(c, x, 43+j*10.5, 1.2 if j % 2 else 2, GOLD, 4, .31)
            if j != 3:
                dot(c, x, 43+j*10.5+5.25, .47, GOLD)
    graphic(c, CARD, 32.5, 43, 46.5, 78.9, (610.5, 194.4), 121.5, 2.1)
    rect(c, 9.25, 3.55, 46.5, 78.9, None, GOLD, .25, 2.1)


def cards():
    c = new_pdf('cartas', '32 cartas para recortar', landscape(A4))
    for pg in range(8):
        start(c)
        label = 'VERSOS PARA COLAR' if pg >= 4 else 'MISSÕES E HABILIDADES' if pg == 0 else 'CARTAS DE CORDEL'
        header(c, f'0{pg+1} / 08', label, width=297, height=210)
        for loc in range(8):
            i, row = loc % 4, loc // 4
            c.saveState()
            c.translate(12.5 + 69*i, 107 - 90*row)
            trim(c, 0, 0, 65, 86, .35, 1.35)
            if pg >= 4:
                card_back(c)
            elif pg == 0:
                (card_mission if row == 0 else card_skill)(c, i)
            else:
                card_cordel(c, i, pg-1)
            c.restoreState()
        note = [
            'A4 a 100%  •  Imprima só de um lado. Recorte as cartas pelas marcas externas. Os versos nas folhas 5 a 8 são opcionais.',
            'Embaralhe só os 24 Cordéis das folhas 2, 3 e 4. Cada título entra duas vezes. Escolha o efeito ou o desconto ao jogar a carta.',
            'Recorte e cole no verso das cartas. Use o mesmo desenho em todo o baralho. Não é preciso imprimir frente e verso.',
        ][2 if pg >= 4 else int(pg > 0)]
        text(c, 148.5, 10, note, 10, SLATE)
        c.showPage()
    c.save()


def section(c, y, title, detail, right=198):
    text(c, 12, y, title, 15, INK, 'Title', 'left')
    text(c, right, y+.3, detail, 9.6, SLATE, 'Text', 'right')


def solar(c, x, y):
    regular(c, x, y, 10.8, 6, '#FBD789', BRASS, .30, 30)
    regular(c, x, y, 9.5, 6, GOLD, BRASS, .20, 30)
    dot(c, x, y, 7.15, MID)
    star(c, x, y, 6.4, '#FFD977', 5, .55)
    text(c, x, y-1.8, '1', 13.3, INK, 'Title')


def rocket(c, n):
    """A single four-piece rocket. Horizontal cuts are common edges."""
    rect(c, -21, 0, 42, 76, INK)
    sky(c, -20.25, .8, 40.5, 74.4, 94, 572+n)
    # Central engine and flared fins
    shape(c, [(-4, 10), (4, 10), (3.6, 3.7), (-3.6, 3.7)], FROST, SLATE, .34)
    rect(c, -4.5, 3.5, 9, 1.8, SLATE, r=.65)
    for k in (-1, 1):
        c.saveState()
        c.scale(k, 1)
        p = c.beginPath()
        p.moveTo(7, 18.6)
        p.curveTo(11, 16.4, 12, 8, 11.6, 2.25)
        p.lineTo(9.5, 2.25)
        p.curveTo(9.3, 7, 7.6, 9, 5, 9)
        p.close()
        c.drawPath(p, **paint(c, PLAYER[n], PAPER, .32))
        c.restoreState()
    shape(c, [(-7.5, 19), (7.5, 19), (4.1, 8), (-4.1, 8)], PAPER, SLATE, .29)
    rect(c, -5, 7.5, 10, 2.2, GOLD, r=.45)
    # Fuselage, cabin and porthole
    shape(c, [(-7.5, 19), (7.5, 19), (8.3, 40), (7.5, 57), (-7.5, 57), (-8.3, 40)], PAPER)
    shape(c, [(5, 19), (7.5, 19), (8.3, 40), (7.5, 57), (5, 57), (6, 40)], FROST)
    for i in range(2):
        rect(c, -7.85, 17.3+i*2.05, 15.7, 1.42, PLAYER[n], r=.28)
    rect(c, -8.84, 36.1, 17.68, 3.8, MID, r=.5)
    for x in (-7, -3.5, 0, 3.5, 7):
        dot(c, x, 37.24, .36, GOLD)
    for x in (-5.1, 5.1):
        rect(c, x-1, 23.2, 2, 9.3, SLATE, r=.65)
        for j in range(3):
            line(c, x-.51, 24.6+1.4*j, x+.51, 24.6+1.4*j, FROST, .25)
    star(c, 0, 29, 3.6, BRASS, 5, .5)
    star(c, 0, 29, 2.6, GOLD, 5, .5)
    dot(c, 0, 47.8, 5.9, GOLD, BRASS)
    dot(c, 0, 47.8, 4.8, MID, INK)
    dot(c, -1.6, 49.5, 1.23, TINTS[1])
    dot(c, -.39, 47.75, .47, WHITE)
    # Ogive
    path = c.beginPath()
    path.moveTo(-7.5, 57)
    path.curveTo(-6, 67, -2.1, 73.6, 0, 73.6)
    path.curveTo(2.1, 73.6, 6, 67, 7.5, 57)
    path.close()
    c.drawPath(path, **paint(c, PAPER))
    cap = c.beginPath()
    cap.moveTo(-4.5, 67.6)
    cap.curveTo(-.8, 75.8, .8, 75.8, 4.5, 67.6)
    cap.close()
    c.drawPath(cap, **paint(c, PLAYER[n]))
    rect(c, -4.55, 66.7, 9.1, 1, GOLD, r=.24)
    rect(c, -7.85, 55.4, 15.7, 3, PLAYER[n], r=.35)
    for i in range(4):
        y = i * 19 + 9.5
        dot(c, -15.75, y, 3.71, TINTS[i])
        seal(c, -15.75, y, i, 2.48)
        flag(c, 15.75, y, str(i+1), 4.2)
        if i:
            line(c, -21, 19*i, 21, 19*i, SLATE, .35)
            c.setDash(.7, .58)
            line(c, -21, 19*i, 21, 19*i, PAPER, .20)
            c.setDash()
            for k in (-1, 1):
                line(c, 21.3*k, 19*i, 22.5*k, 19*i, SLATE, .18)
    trim(c, -21, 0, 42, 76, .3, 1.2)


def fuel(c, x, y):
    c.saveState()
    c.translate(x, y)
    rect(c, -12.6, -14, 25.2, 28, INK)
    trim(c, -12.6, -14, 25.2, 28, .35, 1.15)
    for xx in (-9.5, 9.5):
        star(c, xx, 5, 1.4, GOLD, 4, .26)
        star(c, xx, -5, 1, WHITE, 4, .26)
    rect(c, -5.2, -10.6, 10.4, 21.2, '#32BEBF', r=1.4)
    rect(c, -4.0, -9, 1.25, 18, '#A1FFFF', r=.4)
    rect(c, -5.3, -3.8, 10.6, 7.6, TINTS[1])
    text(c, 0, -1.1, 'He-3', 10.6, INK, 'Title')
    for k in (-1, 1):
        rect(c, -6.1, 9*k-1.8, 12.2, 3.6, FROST, SLATE, .26, .6)
        line(c, -4.8, 9*k+.62, 4.8, 9*k+.62, WHITE, .5)
    c.restoreState()


def tokens():
    c = new_pdf('fichas', 'Peças de papel')
    start(c)
    header(c, '01 / 01', 'PEÇAS DE PAPEL')
    section(c, 271, 'Fichas de Energia', 'Recorte os 30 hexágonos. Cada pessoa começa com 2.')
    for y in range(5):
        for x in range(6):
            solar(c, 23.4 + x*21.9, 254.0 - 23*y)
    rect(c, 148, 199.2, 50, 65.6, '#EDF3F7', r=2)
    text(c, 173, 257.9, 'Dado comum', 13, MID, 'Title')
    for i, (n, label, words) in enumerate([
        ('1 a 4', 'Movimento', 'Avance o valor do dado.'),
        ('5', 'Raio', '+2 Energias. Role de novo.'),
        ('6', 'Estrela', 'Compre 1 Cordel.')
    ]):
        y = 248.7 - 18.5*i
        if i == 1:
            bolt(c, 189, y+.2, 3, BRASS)
        elif i == 2:
            star(c, 189, y+.2, 3.1, BRASS)
        rect(c, 152.5, y-3.3, 10.7, 6.6, MID, r=1.0)
        text(c, 157.85, y-1.15, n, 9, PAPER, 'Bold')
        text(c, 165.1, y-1.15, label, 10.2, MID, 'Bold', 'left')
        text(c, 152.5, y-8.35, words, 9.6, MID, 'Text', 'left', 41)
    fuel(c, 173, 179.6)
    text(c, 173, 158.6, 'Célula de Hélio-3', 10, MID, 'Bold')
    text(c, 173, 153.9, 'Reserve para a vitória.', 9.6, SLATE)
    section(c, 141.3, 'Peões e foguetes', 'Recorte os 4 círculos e os 16 módulos. Agrupe por personagem.')
    for i, name in enumerate(HEROES):
        x = 35.25 + i*46.5
        vignette(c, x, 127.7, i, 7.63)
        text(c, x, 113.85, name, 11.8, INK, 'Title')
        c.saveState()
        c.translate(x, 33.85)
        rocket(c, i)
        c.restoreState()
    text(c, 105, 24.6, 'A cada missão cumprida, pegue o módulo de mesmo número. Monte seu foguete de baixo para cima.', 9.9, MID)
    line(c, 12, 19.3, 198, 19.3, FROST)
    text(c, 12, 12.3, 'A4 a 100%  •  Cole a folha em cartolina antes de cortar para as peças durarem mais.', 9.8, SLATE, 'Text', 'left')
    line(c, 178, 13.6, 198, 13.6, SLATE, .27)
    line(c, 178, 12.8, 178, 14.4, SLATE)
    line(c, 198, 12.8, 198, 14.4, SLATE)
    text(c, 175.5, 12.7, '20 mm', 8, SLATE, 'Bold', 'right')
    c.showPage()
    c.save()

def surface(c):
    """Moon, stars and concentric registration rings underneath the tracks."""
    rect(c, -174, -174, 348, 348, INK)
    rng = random.Random(121)
    for _ in range(3800):
        x, y = rng.uniform(-173, 173), rng.uniform(-173, 173)
        if math.hypot(x, y) < 170 or (abs(y) > 132 and abs(x) > 100):
            continue
        if rng.random() < .1:
            star(c, x, y, rng.uniform(.57, 1.95), rng.choice([GOLD, FROST]), 4, .20)
        else:
            dot(c, x, y, rng.uniform(.11, .38), rng.choice([SLATE, FROST, GOLD]))
    for r, color, width in [(171.4, SLATE, .20), (169.8, GOLD, .36), (166.7, FROST, .52)]:
        dot(c, 0, 0, r, None, color, width)
    for tick in range(240):
        length = 1.6 if tick % 5 == 0 else .68
        line(c, *polar(169.0-length, 1.5*tick), *polar(169, 1.5*tick), GOLD, .19)
    dot(c, 0, 0, 165.7, '#ABBAC8')
    dot(c, -1.3, 2.24, 162.75, '#D0D9E2')
    dot(c, -2.2, 4.90, 159.4, '#E3E6E7')
    # Subtle, irregular regolith, deliberately distinct from the playable crater.
    for _ in range(300):
        x, y = rng.uniform(-154, 154), rng.uniform(-154, 154)
        r = rng.uniform(.53, 4.55)
        if math.hypot(x, y) + r > 154:
            continue
        a = rng.uniform(.55, .85)
        c.ellipse(x-r, y-r*a, x+r, y+r*a, **paint(c, '#F3F4F2'))
        c.ellipse(x-r, y-r*a*.78, x+r, y+r*a*1.18, **paint(c, '#C5CCD4'))
        c.ellipse(x-r, y-r*a*.78, x+r*.79, y+r*a*.90, **paint(c, '#D3DADF'))
    for _ in range(1450):
        x, y = rng.uniform(-164, 164), rng.uniform(-164, 164)
        if math.hypot(x, y) < 161:
            dot(c, x, y, rng.uniform(.09, .34), rng.choice(['#BEC7CF', '#C8D0D8', '#F8F8F8']))
    for r in (68.3, 144):
        c.setDash(.6, 2.2)
        dot(c, 0, 0, r, None, '#899FB6', .32)
        c.setDash()
    for i in range(4):
        x, y = polar(145, i*90+45)
        star(c, x, y, 2.8, SLATE, 4, .36)


def plate(c, i):
    """An illustrated mission portrait, with a station number rather than a game space."""
    x, y = [(-56, 104), (104, 56), (56, -104), (-104, -56)][i]
    sx, sy, sw = [(81, 175, 78), (211, 175, 90), (346, 163, 76), (477, 194, 95)][i]
    c.saveState()
    c.translate(x, y)
    dot(c, 0, 0, 33.2, DARKS[i], PAPER, .68)
    dot(c, 0, 0, 31.2, None, HUES[i], .42)
    graphic(c, CARD, 0, 0, 58.5, 58.5, (sx, sy), sw, 'circle')
    dot(c, 0, 0, 29.25, None, GOLD, .56)
    rect(c, -34, -32, 68, 13.4, DARKS[i], PAPER, .43, 2.1)
    text(c, 0, -25.5, SECTORS[i], 16.8, WHITE, 'Title')
    text(c, 0, -30.05, f'Missão 0{i+1}   /   {PARTS[i]}', 10.2, WHITE, 'Bold')
    c.restoreState()


def constellation(c, x, y, i):
    """Small custom emblems over a faint circle, one per quadrant."""
    c.saveState()
    c.translate(x, y)
    c.rotate([8, -18, -12, 18][i])
    paint(c, stroke='#869AB2', lw=.4)
    c.arc(-25.5, -25.5, 25.5, 25.5, 5, 128)
    c.arc(-25.5, -25.5, 25.5, 25.5, 170, 127)
    for angle in (112, 308):
        star(c, *polar(25.5, angle), 2.5, '#879EB7', 4, .29)
    # Each constellation is a different suit, echoing the four destinations.
    paths = [
        [(-4, -17), (0, -6), (-11, -3), (-16, 10), (-4, 6), (0, -6), (3, 8), (16, 15), (13, 3), (0, -6)],
        [(-13, -12), (5, 3), (4, 11), (10, 15), (10, 9), (15, 5), (18, 9), (16, 0), (8, -1), (-9, -16), (-13, -12)],
        [(3, 17), (-12, 6), (-8, -8), (0, -17), (8, -9), (13, 5), (3, 17), (0, 4), (-12, 6), (0, 4), (13, 5), (0, 4), (0, -17)],
        [(-16, -3), (-5, 1), (0, 15), (7, 2), (17, -2), (5, -7), (2, -16), (-4, -6), (-16, -3)]
    ]
    points = paths[i]
    for a, b in zip(points, points[1:]):
        line(c, *a, *b, '#8CA0B4', .38)
    for a, b in points:
        star(c, a, b, 1.85, '#758CA8', 4, .50)
    c.restoreState()


def board_corners(c):
    # Concise table-side reference, set clear of the circular map boundary.
    text(c, -139, 159, 'Capivara', 23, WHITE, 'Title')
    text(c, -139, 147.6, 'Lunar', 34, GOLD, 'Title')
    text(c, -139, 140.1, 'MISSÃO ARTEMIS-CAPIVARA', 9.4, FROST, 'Bold')
    for x in (-163, -115):
        star(c, x, 152, 3.65, GOLD, 4, .26)
    for x, y, heading, details in [
        (140, 160, 'Estrela', ['Compre 1 Cordel grátis ou', 'pague 2 Energias para olhar', '3 cartas e escolher 1.']),
        (-140, -146, 'Raio e cratera', ['No raio, ganhe 1 Energia.', 'Na cratera, perca 1 Energia', 'se tiver alguma.']),
        (140, -146, 'Casa de setor', ['Ganhe 1 Energia ou pague', '1 Energia para avançar', 'mais 2 casas.']),
    ]:
        text(c, x, y, heading, 15.3, GOLD, 'Title')
        for n, words in enumerate(details):
            text(c, x, y-6-4.7*n, words, 11.2, PAPER, 'Text', limit=55.2)


def sector(c, x, y, i):
    dot(c, x, y, 8.55, HUES[i], DARKS[i], .55)
    dot(c, x, y, 7.07, TINTS[i], DARKS[i], .22)
    seal(c, x, y, i, 4.6)


def power(c, x, y):
    dot(c, x, y, 8.55, GOLD, BRASS, .55)
    dot(c, x, y, 7.05, '#FFE5A8', BRASS, .25)
    bolt(c, x, y, 5.3, BRASS)


def crater(c, x, y):
    dot(c, x, y, 8.55, FROST, SLATE, .55)
    dot(c, x, y, 7.10, SLATE, MID, .27)
    for a, b in [(-3.2, 3.4), (-3.2, 1.6), (3.2, -1.4), (3.2, -3.3)]:
        line(c, x+a, y+b, x+a+1.6, y+b+.53, FROST, .29)
    text(c, x, y-1.66, '-1', 14.2, WHITE, 'Title')


def stop(c, x, y, i=None):
    if i is None:
        regular(c, x, y, 11.3, 6, GOLD, INK, .64, 30)
        regular(c, x, y, 9.45, 6, MID, INK, .32, 30)
        star(c, x, y, 6.92, '#FFDA78', 5, .54)
    else:
        regular(c, x, y, 14.4, 6, HUES[i], DARKS[i], .79, 30)
        regular(c, x, y, 12.45, 6, DARKS[i], PAPER, .37, 30)
        text(c, x, y+.34, str(i+1), 22.3, PAPER, 'Title')
        text(c, x, y-4.39, 'MISSÃO', 9.2, WHITE, 'Bold')


def route(c):
    # Same 37 positions as the solid board. The only hub is the Base.
    for width, color in [(11.5, '#75899F'), (10, '#FBF9F2'), (7.15, '#BECAD7'), (4.0, '#FBF9F2')]:
        for i in range(4):
            line(c, 0, 0, *polar(150, 90*i), color, width)
        dot(c, 0, 0, 49, None, color, width)
    for i in range(4):
        theta = 90*i
        stop(c, *polar(49, theta))
        sector(c, *polar(49, theta+22.5), i)
        power(c, *polar(49, theta+45))
        sector(c, *polar(49, theta+67.5), (i+1) % 4)
        sector(c, *polar(70, theta), i)
        power(c, *polar(90, theta))
        crater(c, *polar(110, theta))
        sector(c, *polar(130, theta), i)
        stop(c, *polar(152, theta), i)
    # Launch pad
    for i in range(4):
        c.saveState()
        c.rotate(i*90+45)
        rect(c, -6.6, 15.4, 13.2, 12.0, MID, SLATE, .70, .74)
        for x in (-4, -2, 0, 2, 4):
            line(c, x, 18, x, 26.9, '#869EB6', .22)
        for y in (23.1, 25):
            line(c, -6.2, y, 6.2, y, '#869EB6', .22)
        c.restoreState()
    dot(c, 0, 0, 21.8, WHITE, MID, .72)
    dot(c, 0, 0, 19.99, SLATE, MID, .28)
    dot(c, 0, 0, 18.21, INK, GOLD, .62)
    for n in range(12):
        dot(c, *polar(19.28, n*30), .43, WHITE)
    for i in range(3):
        star(c, (i-1)*5.0, 9, 2 if i == 1 else 1.15, GOLD, 4, .41)
    text(c, 0, -.4, 'BASE', 20.6, PAPER, 'Title')
    text(c, 0, -5.0, 'LUNAR', 11.6, GOLD, 'Bold')
    text(c, 0, -10.5, 'PARTIDA', 8.7, FROST, 'Bold')


def board(c):
    surface(c)
    for i in range(4):
        constellation(c, *polar(110, i*90+22), i)
    for i in range(4):
        plate(c, i)
    board_corners(c)
    route(c)


def map_sheet(c, page):
    # Lateral seam +15 mm, horizontal seam -15 mm. This keeps cuts out
    # of all radial stops, all mission labels and the principal title.
    left = page % 2 == 0
    top = page < 2
    xmin, xmax = (-174, 15) if left else (15, 174)
    ymin, ymax = (-15, 174) if top else (-174, -15)
    width = xmax - xmin
    height = ymax - ymin
    x, y = (210-width)/2, (297-height)/2
    name = 'ABCD'[page]
    start(c)
    header(c, f'0{page+1} / 04', 'TABULEIRO')
    text(c, 12, 269.2, 'Quadrante ' + name, 22, INK, 'Title', 'left')
    text(c, 12, 261.3, ['Superior esquerdo', 'Superior direito', 'Inferior esquerdo', 'Inferior direito'][page],
         12, SLATE, 'Bold', 'left')
    for i, letter in enumerate('ABCD'):
        px, py = 180 + (i % 2)*12, 274.1 - (i // 2)*11.9
        rect(c, px-5.5, py-5.5, 11, 11, MID if i == page else '#EDF3F7', r=.68)
        text(c, px, py-1.6, letter, 13.5, WHITE if i == page else SLATE, 'Title')
    trim(c, x, y, width, height, .70, 2.15)
    c.saveState()
    p = c.beginPath()
    p.rect(x, y, width, height)
    c.clipPath(p, stroke=0, fill=0)
    c.translate(x-xmin, y-ymin)
    c.doForm('Mapa')
    c.restoreState()
    text(c, 12, 40.8, 'Como montar', 15, INK, 'Title', 'left')
    line(c, 148, 42.2, 198, 42.2, SLATE, .24)
    for k in range(6):
        xk = 148 + k*10
        line(c, xk, 41, xk, 43.4, SLATE, .24)
    text(c, 145.4, 41.15, '50 mm', 9, SLATE, 'Bold', 'right')
    for i, words in enumerate([
        'Imprima as 4 folhas em A4 a 100%, sem ajustar à página. Confira a escala acima com uma régua.',
        'Recorte nas marcas externas. Junte A e B em cima, C e D embaixo, sem sobrepor as bordas.',
        'Alinhe as trilhas. Prenda com fita no verso ou cole sobre papelão. O tabuleiro mede 34,8 × 34,8 cm.',
    ]):
        text(c, 12, 32.3 - i*6.25, words, 10.7, MID, 'Text', 'left', 184)
    c.showPage()


def boards():
    c = new_pdf('tabuleiro', 'Mapa em quatro folhas')
    c.beginForm('Mapa', -174, -174, 174, 174)
    c.setLineCap(1)
    c.setLineJoin(1)
    board(c)
    c.endForm()
    for i in range(4):
        map_sheet(c, i)
    c.save()

    c = new_pdf('tabuleiro-inteiro', 'Mapa inteiro', (348*mm, 348*mm), '348 × 348 mm')
    start(c)
    c.translate(174, 174)
    board(c)
    c.showPage()
    c.save()


if __name__ == '__main__':
    boards()
    cards()
    tokens()

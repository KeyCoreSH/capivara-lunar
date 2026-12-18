// O mapa vetorial usa os mesmos identificadores de casa, trilhas e peões da cena 3D.
import { nodes } from './motor.js'
import { personagens, setores } from '../jogo.js'

const crew = new Map(personagens.slice(0, 4).map(hero => [hero[0], hero]))
const names = ['Estufa', 'Mineração', 'Cristais', 'Observatório']
const colors = ['#70e996', '#50e9f1', '#c99aff', '#ffb854']
const inks = ['#145637', '#065473', '#592595', '#78320e']
const symbols = [
  '<path d="M-2 17V6Q-19 4-19-13Q-3-14 0 1Q1-16 19-17Q19 4 2 6V17Z"/>',
  '<circle r="14"/><path d="M-19 0H19M0-19V19M-13-13L13 13M-13 13L13-13" stroke="currentColor" stroke-width="7"/><circle r="6" fill="#50e9f1"/>',
  '<path d="M0-21L9-7V7L0 21L-9 7V-7ZM12-11L19-6V6L12 11ZM-12-11L-19-6V6L-12 11Z"/>',
  '<g transform="rotate(-30)"><circle r="14"/><ellipse rx="21" ry="6" fill="none" stroke="currentColor" stroke-width="3"/><path d="M-14 4Q0 8 14 4" stroke="#ffb854" stroke-width="3" fill="none"/></g>'
]
const star = '<path d="M0-22L6-7L22-6L10 5L14 20L0 11L-14 20L-10 5L-22-6L-6-7Z" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>'
const bolt = '<path d="M1-20L-15 3H-4L-8 20L15-6H4L11-20Z"/>'
const crater = '<circle r="20" fill="#cbdff4"/><circle cx="-6" cy="-4" r="8"/><circle cx="8" cy="7" r="5"/><circle cx="9" cy="-8" r="3.5"/>'
const size = 818
const positions = new Map([['base', { x: 0, y: 0, r: 93 }]])

function place(id, x, y, r, angle) {
  positions.set(id, {
    x: Math.round(x * Math.cos(angle) - y * Math.sin(angle)),
    y: Math.round(y * Math.cos(angle) + x * Math.sin(angle)),
    r
  })
}
for (let i = 0; i < 4; i++) {
  const angle = i * Math.PI / 2
  place('s' + i, 0, -146, 29, angle)
  const arm = [[32, -203], [64, -264], [6, -304], [-65, -299], [-164, -265]]
  arm.forEach(([x, y], j) => place(`s${i}-${j + 1}`, x, y, j === 4 ? 61 : 27, angle))
  for (let j = 1; j <= 3; j++) place(`o${i}-${j}`, 0, -152, 24, angle + j * Math.PI / 8)
}

function surface() {
  // Impactos distribuídos em posições fixas e afastados das casas.
  let seed = 42
  const random = () => (seed = (Math.imul(1664525, seed) + 1013904223) >>> 0) / 4294967296
  const impacts = []
  for (let i = 0; i < 420; i++) {
    const x = Math.round(random() * 780 - 390), y = Math.round(random() * 780 - 390)
    const r = Math.round(2 + (i < 60 ? 26 : 8) * random() ** 2)
    if (Math.hypot(x, y) + r > 370) continue
    if ([...positions.values(), ...impacts].some(p => Math.hypot(x - p.x, y - p.y) < p.r + r + 4)) continue
    impacts.push({ x, y, r })
  }
  const rails = colors.map((color, i) => {
    const ids = ['base', 's' + i, ...[1, 2, 3, 4, 5].map(j => `s${i}-${j}`)]
    const points = ids.map(id => { const { x, y } = positions.get(id); return x + ',' + y })
    return `<polyline points="${points.join(' ')}" style="stroke:var(--ml-rail,${color})"/>`
  }).join('') + '<circle r="152" style="stroke:var(--ml-rail,#9eadd2)"/>'
  return `<defs>
    <radialGradient id="ml-solo" cx=".35" cy=".22" r=".8">
      <stop stop-color="#edf4ff"/><stop offset=".7" stop-color="#becdec"/><stop offset=".94" stop-color="#9cafd5"/><stop offset="1" stop-color="#7991c2"/>
    </radialGradient>
    <linearGradient id="ml-poeira" x2=".32" y2="1">
      <stop stop-color="#667dae"/><stop offset=".42" stop-color="#9baed3"/><stop offset=".95" stop-color="#f1f6ff"/>
    </linearGradient>
    <radialGradient id="ml-base" cx=".4" cy=".3" r=".8">
      <stop stop-color="#4761a2"/><stop offset="1" stop-color="#111d48"/>
    </radialGradient>
    <clipPath id="ml-retrato"><circle r="34"/></clipPath>
    <g id="ml-vias" fill="none" stroke-linejoin="round">${rails}</g>
  </defs>
  <circle r="389" cy="9" fill="#293b72" stroke="#131c49" stroke-width="8"/>
  <circle r="386" fill="url(#ml-solo)" stroke="#e5eeff" stroke-width="6"/>
  <g opacity=".55">${impacts.map(({ x, y, r }) =>
    `<circle cx="${x}" cy="${y}" r="${r}" fill="url(#ml-poeira)"/>`).join('')}</g>
  <use href="#ml-vias" style="--ml-rail:#516697" stroke-width="35"/>
  <use href="#ml-vias" style="--ml-rail:#f6fbff" stroke-width="28"/>
  <use href="#ml-vias" stroke-width="19"/>
  <use href="#ml-vias" style="--ml-rail:#fff" stroke-width="5" stroke-dasharray="11 8"/>`
}

function tile({ id, name, type, sector: i }) {
  const { x, y, r } = positions.get(id)
  const looks = {
    star: ['#293d85', '#ffd04d', star],
    energy: ['#ffe894', '#bc5100', bolt],
    crater: ['#637498', '#334575', crater],
    sector: [colors[i], inks[i], symbols[i]],
    base: ['url(#ml-base)', '#ffd04d', `
      <circle r="82" fill="none" stroke="#8ee1ff" stroke-width="3" stroke-dasharray="10 6"/>
      <circle r="67" fill="none" stroke="#94a7df" stroke-width="2"/>
      <image href="../arte/foguete.webp" x="-49" y="-55" width="98" height="109"/>`]
  }
  if (type === 'mission') {
    looks.mission = [colors[i], inks[i], `<image href="../arte/marco-${setores[i][0]}.webp" x="-58" y="-59" width="116" height="112"/>
      <rect x="-78" y="38" width="156" height="36" rx="18" stroke="${colors[i]}" stroke-width="3" fill="#16234e"/>
      <text y="64" text-anchor="middle" fill="#fff">${names[i]}</text>
      <g class="ml-complete" transform="translate(42 -42)">
        <circle r="18" stroke="#fff" stroke-width="3"/>
        <path d="M-8 0L-2 7L9-7" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/>
      </g>`]
  }
  const [color, ink, icon] = looks[type]
  return `<g data-house="${id}" role="button" tabindex="${id === 'base' ? 0 : -1}" transform="translate(${x} ${y})">
    <title>${name}</title>
    <circle class="ml-edge" r="${r + 2}" cy="4" fill="#223462" stroke="#223462" stroke-width="4"/>
    <circle class="ml-choice" r="${r + 6}" fill="none" stroke="#ffca30" stroke-width="9"/>
    <circle r="${r}" fill="${color}" stroke="#fff" stroke-width="4"/>
    <g class="ml-picture" color="${ink}" fill="${ink}">${icon}</g>
    <circle class="ml-focus" r="${r + 3}" fill="none" stroke="#19234d" stroke-width="5"/>
  </g>`
}

function pawnMarkup([id, , , , , tint, border]) {
  return `<circle cy="4" r="39" fill="#111944" opacity=".7"/>
    <circle class="ml-rim" r="37" stroke="${border}" stroke-width="6" fill="${tint}"/>
    <g clip-path="url(#ml-retrato)"><image href="../arte/${id}.webp" x="-42" y="-35" width="84" height="84"/></g>
    <path class="ml-arrow" d="M-15-60H15L0-43Z" stroke="#20204e" stroke-width="5" fill="#ffda42" stroke-linejoin="round"/>`
}

function spot(id, count = 1, order = 0) {
  const { x, y, r } = positions.get(id)
  const mission = nodes[id].type === 'mission'
  const radius = id === 'base' ? 85 : mission ? 42 : r
  const dx = (count === 1 || count === 3 && order === 2) ? 0 : (order % 2 ? 1 : -1) * radius * .47
  const dy = (mission ? -9 : 0) + (count < 3 ? 0 : (order < 2 ? -1 : 1) * radius * .46)
  const scale = count === 1 ? Math.min(radius / 37, 1.5) : radius / (count === 2 ? 81 : 89)
  return `translate(${x + dx}px,${y + dy}px) scale(${scale})`
}

export function createBoard(container, { onSelect, onInspect }) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg')
  svg.classList.add('lunar-map')
  svg.setAttribute('role', 'group')
  svg.setAttribute('aria-label', 'Mapa lunar. Use as setas para navegar e Enter para escolher uma casa.')
  svg.innerHTML = surface() + Object.values(nodes).map(tile).join('') +
    [...crew].map(([id, hero]) => `<g data-pawn="${id}" aria-hidden="true">${pawnMarkup(hero)}</g>`).join('')
  const tiles = new Map([...svg.querySelectorAll('[data-house]')].map(g => [g.dataset.house, g]))
  const pawns = new Map([...svg.querySelectorAll('[data-pawn]')].map(g => [g.dataset.pawn, g]))
  container.replaceChildren(svg)
  const motion = matchMedia('(prefers-reduced-motion: reduce)')
  const pointers = new Map()
  let scale = 1, cx = 0, cy = 0, dragged = false
  const choose = id => (tiles.get(id).classList.contains('ml-legal') ? onSelect : onInspect)?.(id)

  function update({ players, active, moves = [], path = [], winner }) {
    const legal = new Set(moves.map(m => m.to))
    for (const [id, el] of tiles) {
      const here = players.filter(p => p.pos === id)
      const label = [nodes[id].name, ...here.map(p => crew.get(p.id)?.[1]), legal.has(id) ? 'Mover aqui' : 'Consultar']
      el.setAttribute('aria-label', label.join(', '))
      el.classList.toggle('ml-legal', legal.has(id))
      el.classList.toggle('ml-done', !!players[active]?.modules?.includes(nodes[id].sector))
      el.classList.toggle('ml-busy', here.length > 0 && nodes[id].type !== 'mission')
    }
    for (const [id, el] of pawns) {
      const player = players.find(p => p.id === id)
      el.style.display = player ? 'inline' : 'none'
      if (!player || !positions.has(player.pos)) continue
      const here = players.filter(p => p.pos === player.pos)
      const next = spot(player.pos, here.length, here.indexOf(player))
      const from = el.style.transform
      el.classList.toggle('ml-active', player === players[winner ?? active])
      el.style.transform = next
      if (from && el.dataset.pos !== player.pos && !motion.matches && el.animate) {
        const stops = path?.at(-1) === player.pos ? path.slice(0, -1).filter(k => positions.has(k)) : []
        const transform = [from, ...stops.map(k => spot(k)), next]
        el.animate({ transform }, { duration: Math.min(900, (stops.length + 1) * 190), easing: 'ease-in-out' })
      }
      el.dataset.pos = player.pos
    }
  }

  function frame() {
    const span = size / scale
    const limit = (size - span) / 2
    cx = Math.max(-limit, Math.min(limit, cx))
    cy = Math.max(-limit, Math.min(limit, cy))
    svg.setAttribute('viewBox', [cx - span / 2, cy - span / 2, span, span].join(' '))
    svg.classList.toggle('ml-zoomed', scale > 1)
  }
  function zoom(factor) {
    scale = Math.max(1, Math.min(2.8, scale * factor))
    frame()
  }
  function reset() { scale = 1; frame() }
  reset()

  svg.addEventListener('click', event => {
    const id = event.target.closest('[data-house]')?.dataset.house
    if (id && (!dragged || !event.detail)) choose(id)
  })
  svg.addEventListener('focusin', event => {
    if (!event.target.dataset.house) return
    svg.querySelector('[tabindex="0"]')?.setAttribute('tabindex', '-1')
    event.target.setAttribute('tabindex', '0')
  })
  svg.addEventListener('keydown', event => {
    const here = event.target.dataset.house
    if (!here) return
    if (event.key === 'Enter' || event.key === ' ') {
      event.preventDefault()
      return choose(here)
    }
    const direction = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[event.key]
    if (!direction) return
    event.preventDefault()
    const p = positions.get(here), [dx, dy] = direction
    let best = Infinity, target
    for (const [id, q] of positions) {
      const forward = (q.x - p.x) * dx + (q.y - p.y) * dy
      const side = Math.abs((q.x - p.x) * dy - (q.y - p.y) * dx)
      if (forward > 0 && side < forward && forward + 2 * side < best) {
        best = forward + 2 * side
        target = id
      }
    }
    if (!target) return
    if (scale > 1) { cx = positions.get(target).x; cy = positions.get(target).y; frame() }
    tiles.get(target).focus({ preventScroll: true })
  })
  svg.addEventListener('pointerdown', e => {
    if (!pointers.size) dragged = false
    pointers.set(e.pointerId, e)
    if (pointers.size > 1) dragged = true
    e.target.setPointerCapture(e.pointerId)
  })
  svg.addEventListener('pointermove', e => {
    const prev = pointers.get(e.pointerId)
    if (!prev) return
    const dx = e.clientX - prev.clientX, dy = e.clientY - prev.clientY
    if (!dragged && Math.hypot(dx, dy) < 5) return
    dragged = true
    pointers.set(e.pointerId, e)
    if (pointers.size > 1) {
      const other = [...pointers.values()].find(p => p.pointerId !== e.pointerId)
      const dist = p => Math.hypot(p.clientX - other.clientX, p.clientY - other.clientY)
      zoom(dist(e) / Math.max(1, dist(prev)))
    } else if (scale > 1) {
      const unit = size / (scale * Math.min(svg.clientWidth, svg.clientHeight))
      cx -= dx * unit
      cy -= dy * unit
      frame()
    }
  })
  for (const name of ['pointerup', 'pointercancel', 'lostpointercapture']) {
    svg.addEventListener(name, e => pointers.delete(e.pointerId))
  }
  return { update, zoom, reset, destroy() { pointers.clear(); svg.remove() } }
}

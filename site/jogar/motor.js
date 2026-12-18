// Regras da edição de mesa. Cada decisão produz um estado JSON independente.
// O sorteio e o baralho dependem só da semente, inclusive após recarregar.
import { personagens, setores } from '../jogo.js'

const names = Object.fromEntries(personagens.slice(0, 4).map(([id, name]) => [id, name]))
const deckList = [
  ['semente', 'Semente de Esperança', 'No chão da Lua, uma semente\nguarda um jardim pra toda gente.',
    'Se estiver no setor verde ou na Base, ganhe 2 Energias.'],
  ['orvalho', 'Orvalho da Estufa', 'Na folha, uma gota de orvalho\ndá novo brilho ao trabalho.',
    'Compre 1 Cordel e ganhe 1 Energia.'],
  ['raizes', 'Raízes Firmes', 'Se a poeira me fizer tremer,\nminha raiz vai me proteger.',
    'Ao parar numa cratera, jogue esta carta para evitar a perda de 1 Energia. Vale como defesa extra.'],
  ['turbo', 'Turbo de Regolito', 'Até a poeira quer viajar,\npegue impulso pra saltar!',
    'Avance 3 casas extras neste turno.'],
  ['chave', 'Chave Mestra do Toni', 'Toni abre a passagem,\nencurta a nossa viagem.',
    'Vá direto à Missão do setor atual. Para concluir a missão, pague as 4 Energias.'],
  ['recarga', 'Recarga Rápida', 'Se o raio vier de primeira,\nvai acender a Lua inteira!',
    'Jogue antes de rolar. Se o primeiro resultado for raio, ganhe 4 Energias em vez de 2.'],
  ['troca', 'Ressonância Cristalina', 'Um cristal devolve o som,\ntrocar de lugar é bom!',
    'Troque de posição com outro jogador. Cada um de vocês ganha 1 Energia.'],
  ['mapa', 'Mapa Subterrâneo do Caju', 'No mapa guardado por Caju,\nhá um túnel de norte a sul.',
    'Fora da Base, vá para a casa oposta do tabuleiro. Imagine um giro de 180 graus em torno da Base.'],
  ['brilho', 'Brilho de Quartzo', 'Faísca roxa no chão,\ntroco um verso por clarão.',
    'Descarte até 2 outras cartas da mão e receba 2 Energias por carta descartada.'],
  ['saudade', 'Verso da Saudade', 'Mesmo longe do meu chão,\ncabe a Terra na minha mão.',
    'Todos ganham 1 Energia. Você recebe mais 2, num total de 3 Energias.'],
  ['bussola', 'Bússola do Zé das Estrelas', 'Cada estrela que me guia\nfaz da noite um novo dia.',
    'Escolha um número de 1 a 4 em vez de rolar o dado de movimento.'],
  ['mimi', 'Correio Expresso da Mimi', 'Num bater de asas ligeiro,\nMimi cruza o céu inteiro.',
    'Pague 4 Energias e conclua a missão do setor atual sem mover seu peão.']
]
export const cards = {}
deckList.forEach(([effect, name, verse, text], i) => {
  for (const id of [effect + '-1', effect + '-2']) {
    cards[id] = { id, name, verse, text, effect, sector: Math.floor(i / 3) }
  }
})

export const nodes = {}
function add(id, name, type, sector = null) {
  nodes[id] = { id, name, type, sector, neighbors: [] }
}
function link(...ids) {
  for (let i = 1; i < ids.length; i++) {
    nodes[ids[i - 1]].neighbors.push(ids[i])
    nodes[ids[i]].neighbors.push(ids[i - 1])
  }
}
const short = ['Estufa', 'Mineração', 'Cristais', 'Observatório']
add('base', 'Base Lunar', 'base')
short.forEach((name, i) => {
  const s = 's' + i
  add(s, 'Estrela · ' + name, 'star', i)
  add(s + '-1', name + ' · Início', 'sector', i)
  add(s + '-2', 'Raio · ' + name, 'energy', i)
  add(s + '-3', 'Cratera · ' + name, 'crater', i)
  add(s + '-4', name + ' · Final', 'sector', i)
  add(s + '-5', 'Missão · ' + name, 'mission', i)
  link('base', s, s + '-1', s + '-2', s + '-3', s + '-4', s + '-5')
})
short.forEach((name, i) => {
  const next = (i + 1) % 4, o = 'o' + i
  add(o + '-1', name + ' → ' + short[next], 'sector', i)
  add(o + '-2', 'Raio · ' + name + ' / ' + short[next], 'energy')
  add(o + '-3', short[next] + ' → ' + name, 'sector', next)
  link('s' + i, o + '-1', o + '-2', o + '-3', 's' + next)
})

const mission = i => 's' + i + '-5'
const current = s => s.players[s.active]
const has = (p, effect) => p.hand.some(id => cards[id].effect === effect)
const ready = p => p.pos === 'base' && p.modules.length === 4 && p.energy >= 5
const occupied = (s, pos) => s.players.some((other, i) => i !== s.active && other.pos === pos)
const energy = (p, n) => { p.energy = Math.min(7, Math.max(0, p.energy + n)) }
const stepsLabel = n => n + (n === 1 ? ' casa' : ' casas')
function log(s, text) {
  s.log.push(text)
  if (s.log.length > 60) s.log.shift()
}

// Mulberry32. O contador de 32 bits é todo o estado do gerador.
function random(s, range) {
  s.seed = (s.seed + 0x6D2B79F5) >>> 0
  let n = s.seed
  n = Math.imul(n ^ n >>> 15, n | 1)
  n ^= n + Math.imul(n ^ n >>> 7, n | 61)
  return Math.floor(((n ^ n >>> 14) >>> 0) / 4294967296 * range)
}
function shuffle(s, list) {
  for (let i = list.length - 1; i > 0; i--) {
    const j = random(s, i + 1)
    ;[list[i], list[j]] = [list[j], list[i]]
  }
  return list
}
function number(s) {
  let n
  do { n = 1 + random(s, 6) } while (n > 4)
  return n
}
function start(s) {
  Object.assign(s, {
    phase: 'roll', dice: null, steps: 0, powered: false, boosted: false, played: false,
    charged: false, landed: false, closed: false, bonus: false, result: null,
    visited: [current(s).pos], options: [], resume: null, quartz: 0
  })
  log(s, 'Turno ' + s.turn + ' · Vez de ' + names[current(s).id] + '.')
}
export function create(players, seed = Date.now()) {
  if (!Array.isArray(players) || players.length < 2 || players.length > 4 ||
      players.some(p => !p || !Object.hasOwn(names, p.id) || typeof p.id !== 'string' || typeof p.bot !== 'boolean') ||
      new Set(players.map(p => p.id)).size !== players.length) {
    throw new Error('Escolha de 2 a 4 personagens diferentes.')
  }
  const s = {
    players: players.map(({id, bot}) => ({ id, bot, pos: 'base', energy: 2, modules: [], hand: [] })),
    seed: seed >>> 0, active: 0, turn: 1, deck: Object.keys(cards), discard: [], log: [], winner: null
  }
  shuffle(s, s.deck)
  let contenders = players.map((_, i) => i)
  while (contenders.length > 1) {
    const rolls = contenders.map(() => number(s))
    const high = Math.max(...rolls)
    log(s, 'Sorteio · ' + contenders.map((i, j) => names[players[i].id] + ' ' + rolls[j]).join(' · '))
    contenders = contenders.filter((_, j) => rolls[j] === high)
  }
  s.active = contenders[0]
  start(s)
  return s
}

// Cada destino aparece uma vez. Nos saltos do Ricardo o caminho conserva
// a casa atravessada para a animação e para o bloqueio de repetições.
function routes(s, steps) {
  const p = current(s), paths = new Map()
  const visited = new Set(s.visited)
  const path = []
  function walk(from, left) {
    for (const to of nodes[from].neighbors) {
      if (visited.has(to)) continue
      visited.add(to)
      path.push(to)
      const type = nodes[to].type
      if (left === 1 || type === 'base' || type === 'mission') {
        if (!paths.has(to) || path.length < paths.get(to).length) paths.set(to, [...path])
      }
      if (type !== 'mission') {
        if (left > 1) walk(to, left - 1)
        if (p.id === 'ricardo' && (type === 'crater' || occupied(s, to))) walk(to, left)
      }
      path.pop()
      visited.delete(to)
    }
  }
  if (steps > 0) walk(p.pos, steps)
  return paths
}

function action(kind, label, extra = {}) {
  return { id: kind, kind, label, ...extra }
}
function useCard(s, id) {
  const p = current(s), {effect, name, text} = cards[id]
  const {sector} = nodes[p.pos]
  const play = (label = name, extra = {}, suffix = '') =>
    action('card', label, { id: 'card-' + id + suffix, card: id, detail: text, ...extra })
  const travel = (to, label, extra = {}, suffix = '') =>
    s.visited.includes(to) ? [] : [play(label, { to, path: [to], ...extra }, suffix)]
  if (s.phase === 'crater') return effect === 'raizes' ? [play()] : []
  if (s.played) return []
  if (s.phase === 'move') {
    return effect === 'turbo' && !s.boosted && s.steps > 0 ? [play()] : []
  }
  if (s.phase === 'roll') {
    if (effect === 'bussola') return [1, 2, 3, 4].map(n => play('Mover ' + stepsLabel(n), { steps: n }, '-' + n))
    if (effect === 'recarga') return [play()]
  }
  switch (effect) {
    case 'semente': return p.pos === 'base' || sector === 0 ? [play()] : []
    case 'orvalho':
    case 'saudade': return [play()]
    case 'brilho': return p.hand.length > 1 ? [play()] : []
    case 'chave': return sector !== null ? travel(mission(sector), name) : []
    case 'mimi': return sector !== null && p.energy >= 4 && !p.modules.includes(sector) ? [play()] : []
    case 'mapa': {
      if (p.pos === 'base') return []
      const opposite = p.pos[0] + ((Number(p.pos[1]) + 2) % 4) + p.pos.slice(2)
      return travel(opposite, name, {detail: 'Vá para ' + nodes[opposite].name + '.'})
    }
    case 'troca': return s.players.flatMap((other, i) => i === s.active ? [] :
      travel(other.pos, 'Trocar com ' + names[other.id], { target: i }, '-' + i))
    default: return []
  }
}
function missionChoices(p, played) {
  const node = nodes[p.pos], i = node.sector
  if (node.type !== 'mission' || p.modules.includes(i)) return []
  const choices = []
  if (p.energy >= 4) choices.push(action('mission', 'Pegar módulo · 4 Energias', { cost: 4, detail: setores[i][2] }))
  if (p.energy >= 3 && !played) {
    for (const card of p.hand) {
      if (cards[card].sector === i) {
        choices.push(action('mission', 'Pegar módulo · 3 Energias', {
          id: 'mission-' + card, card, cost: 3, detail: 'Descartar ' + cards[card].name
        }))
      }
    }
  }
  return choices
}
export function actions(s) {
  const p = current(s)
  const list = []
  const canAdjust = p.id === 'gustavo' && !s.powered && p.energy >= 1
  const hand = () => p.hand.flatMap(id => useCard(s, id))
  const end = action('end', 'Encerrar turno')
  if (s.phase === 'won') return []
  if (s.closed) return [end]
  switch (s.phase) {
    case 'roll':
      if (s.dice === 5 || s.charged) return [action('roll', s.charged ? 'Rolar o dado' : 'Rolar de novo')]
      if (ready(p)) return [action('launch', 'Lançar foguete')]
      list.push(action('roll', 'Rolar o dado'))
      if (p.pos === 'base' && p.energy < 7) {
        list.push(action('rest', 'Descansar · +1 Energia'))
      }
      return [...missionChoices(p, s.played), ...list, ...hand()]
    case 'move':
      for (const [to, path] of routes(s, s.steps)) {
        list.push(action('move', nodes[to].name, { id: 'move-' + to, to, path }))
      }
      if (canAdjust && !s.boosted) {
        for (const delta of [1, -1]) {
          const n = s.steps + delta
          list.push(action('power', (delta > 0 ? '+1' : '−1') + ' · ' + stepsLabel(n), {
            id: 'power-' + delta, delta, cost: 1, detail: 'Gastar 1 Energia'
          }))
        }
      }
      return [...list, ...hand()]
    case 'star':
      list.push(action('gain', 'Comprar 1 Cordel'))
      if (p.energy >= 2 && (s.remaining ?? s.deck.length + s.discard.length) > (p.id === 'heloisa' ? 2 : 1)) {
        list.push(action('buy', 'Ver ' + (p.id === 'heloisa' ? 4 : 3) + ' · 2 Energias', {cost: 2}))
      }
      return list
    case 'draw':
      return s.options.map(card => action('draw', cards[card].name, {
        id: 'draw-' + card, card, detail: cards[card].text
      }))
    case 'sector':
      list.push(action('gain', 'Receber 1 Energia'))
      if (!s.boosted && p.energy > 0 && routes(s, 2).size > 0) {
        list.push(action('boost', 'Avançar 2 casas', { cost: 1, detail: 'Gastar 1 Energia' }))
      }
      return list
    case 'crater':
      return [...hand(), action('lose', 'Perder 1 Energia')]
    case 'quartz':
      return [...p.hand.map(card => action('convert', cards[card].name, {
        id: 'convert-' + card, card, detail: 'Descartar por 2 Energias'
      })), action('done', 'Concluir troca')]
    case 'after':
      if (s.landed && ready(p)) return [action('launch', 'Lançar foguete')]
      return [...(s.landed ? missionChoices(p, s.played) : []), ...hand(), end]
    case 'bonus':
      if (canAdjust) list.push(action('power', 'Engenhoca · +1', {cost: 1, detail: 'Gastar 1 Energia'}))
      if (!s.bonus && p.energy >= 2) list.push(action('bonus', 'Impulso · +1', {cost: 2, detail: 'Gastar 2 Energias'}))
      return [...list, end]
    default: throw new Error('Etapa desconhecida.')
  }
}

function discard(s, id) {
  const p = current(s)
  p.hand.splice(p.hand.indexOf(id), 1)
  s.discard.push(id)
}
function draw(s, count, resume = 'after') {
  const p = current(s)
  if (p.id === 'heloisa') count++
  for (let i = 0; i < count; i++) {
    if (!s.deck.length) s.deck = shuffle(s, s.discard.splice(0))
    if (!s.deck.length) break
    s.options.push(s.deck.pop())
  }
  if (!s.options.length) {
    log(s, 'O baralho e o descarte estão vazios.')
    s.phase = resume
  } else {
    s.resume = resume
    s.phase = 'draw'
  }
}
function resume(s) {
  s.phase = s.resume
  s.resume = null
}
function complete(s, cost) {
  const p = current(s), i = nodes[p.pos].sector
  energy(p, -cost)
  p.modules.push(i)
  log(s, names[p.id] + ' pagou ' + cost + ' Energias e recebeu ' + setores[i][2] + ' (' + p.modules.length + '/4).')
}
function gain(s, n) {
  const p = current(s), old = p.energy
  energy(p, n)
  const amount = p.energy - old
  log(s, names[p.id] + (amount ? ' ganhou ' + amount + (amount === 1 ? ' Energia.' : ' Energias.') : ' já tem 7 Energias.'))
}
function dust(s) {
  const p = current(s)
  log(s, names[p.id] + (p.energy ? ' perdeu 1 Energia na cratera.' : ' atravessou a tempestade sem Energia.'))
  energy(p, -1)
  s.phase = 'after'
}
function arrive(s, a) {
  const p = current(s), node = nodes[a.to]
  p.pos = a.to
  s.visited.push(...a.path)
  s.steps = 0
  s.landed = true
  s.phase = 'after'
  log(s, names[p.id] + ' chegou a ' + node.name + '.')
  if (p.id === 'luna' && occupied(s, p.pos)) {
    log(s, 'Luna dividiu uma casa e ativou a Propulsão Econômica.')
    gain(s, 1)
  }
  if (node.type === 'energy' || (node.type === 'sector' && s.boosted)) gain(s, 1)
  else if (node.type === 'sector' || node.type === 'star') s.phase = node.type
  else if (node.type === 'crater') {
    if (p.energy && has(p, 'raizes')) s.phase = 'crater'
    else dust(s)
  }
}
function play(s, a) {
  const p = current(s), card = cards[a.card]
  log(s, names[p.id] + ' usou ' + card.name + '.')
  discard(s, a.card)
  if (card.effect !== 'raizes') s.played = true
  switch (card.effect) {
    case 'raizes': s.phase = 'after'; break
    case 'semente': gain(s, 2); break
    case 'orvalho': gain(s, 1); draw(s, 1, s.phase); break
    case 'saudade':
      for (const other of s.players) energy(other, other === p ? 3 : 1)
      break
    case 'brilho':
      s.quartz = 2
      s.resume = s.phase
      s.phase = 'quartz'
      break
    case 'bussola':
      s.dice = s.steps = a.steps
      s.phase = 'move'
      break
    case 'recarga': s.charged = true; break
    case 'turbo': s.steps += 3; break
    case 'troca':
      s.players[a.target].pos = p.pos
      energy(s.players[a.target], 1)
      energy(p, 1)
      arrive(s, a)
      break
    case 'chave':
    case 'mapa': arrive(s, a); break
    case 'mimi': complete(s, 4); break
  }
}
function roll(s) {
  s.dice = 1 + random(s, 6)
  if (s.dice === 5) {
    log(s, s.charged ? 'Raio com Recarga Rápida!' : 'Raio! Role de novo.')
    gain(s, s.charged ? 4 : 2)
  } else if (s.dice === 6) {
    log(s, 'Estrela! Compre um Cordel sem andar.')
    draw(s, 1)
  } else {
    s.phase = 'move'
    s.steps = s.dice
    log(s, names[current(s).id] + ' tirou ' + s.dice + ' no dado.')
  }
  s.charged = false
}
function checkLaunch(s) {
  const p = current(s)
  const adjustment = p.id === 'gustavo' && !s.powered ? 1 : 0
  if (s.result >= 4) {
    s.winner = s.active
    s.phase = 'won'
    log(s, names[p.id] + ' acoplou a célula de Hélio-3 e venceu!')
  } else if (s.result + adjustment + (s.bonus ? 0 : 1) >= 4) {
    s.phase = 'bonus'
  } else {
    s.closed = true
    s.phase = 'after'
    log(s, 'Lançamento adiado. O foguete ficou na Base.')
  }
}
export function apply(state, actionId) {
  const a = actions(state).find(choice => choice.id === actionId)
  if (!a) throw new Error('Ação inválida para este turno.')
  const s = structuredClone(state), p = current(s)
  switch (a.kind) {
    case 'roll': roll(s); break
    case 'move': arrive(s, a); break
    case 'rest':
      gain(s, 1)
      s.phase = 'after'
      s.closed = true
      break
    case 'gain':
      if (s.phase === 'star') draw(s, 1)
      else {
        gain(s, 1)
        s.phase = 'after'
      }
      break
    case 'buy':
      energy(p, -2)
      draw(s, 3)
      break
    case 'draw':
      p.hand.push(a.card)
      s.discard.push(...s.options.filter(id => id !== a.card))
      s.options = []
      log(s, names[p.id] + ' guardou um Cordel.')
      resume(s)
      break
    case 'boost':
      energy(p, -1)
      s.boosted = true
      s.phase = 'move'
      s.steps = 2
      log(s, names[p.id] + ' pagou 1 Energia para avançar 2 casas.')
      break
    case 'mission':
      if (a.card) {
        discard(s, a.card)
        s.played = true
      }
      complete(s, a.cost)
      break
    case 'lose': dust(s); break
    case 'card': play(s, a); break
    case 'convert':
      discard(s, a.card)
      gain(s, 2)
      s.quartz--
      if (!s.quartz || !p.hand.length || p.energy === 7) resume(s)
      break
    case 'done': resume(s); break
    case 'launch':
      s.result = s.dice = number(s)
      log(s, names[p.id] + ' tirou ' + s.result + ' no lançamento.')
      checkLaunch(s)
      break
    case 'power':
    case 'bonus':
      energy(p, -a.cost)
      if (a.kind === 'power') s.powered = true
      else s.bonus = true
      if (s.phase === 'move') {
        s.steps += a.delta
        log(s, 'Gustavo ajustou o movimento para ' + stepsLabel(s.steps) + '.')
        if (!s.steps) s.phase = 'after'
      } else {
        s.result++
        log(s, 'Lançamento com bônus · ' + s.result + '.')
        checkLaunch(s)
      }
      break
    case 'end':
      if (s.phase === 'bonus') log(s, 'O foguete ficou na Base.')
      s.active = (s.active + 1) % s.players.length
      s.turn++
      start(s)
      break
  }
  return s
}

export function prompt(s) {
  const p = current(s), { type, sector } = nodes[p.pos]
  if (s.phase === 'won') return names[p.id] + ' venceu a corrida lunar!'
  if (s.closed) return s.result ? 'O lançamento falhou. Tente de novo na próxima vez.' : 'Descanso concluído.'
  if (s.phase === 'roll' && s.dice === 5) return 'Raio! Role o dado novamente.'
  if (s.phase === 'roll' && s.charged) return 'Recarga ativa. Um raio vale 4 Energias.'
  if (s.phase === 'roll' || s.phase === 'after') {
    if (s.phase === 'roll' || s.landed) {
      if (ready(p)) return 'Tire 4 no teste para lançar o foguete.'
      if (type === 'mission' && !p.modules.includes(sector)) {
        const cost = !s.played && p.hand.some(id => cards[id].sector === sector) ? 3 : 4
        if (p.energy < cost) return 'Você precisa de ' + cost + ' Energias para esta missão.'
        return 'Conquiste o módulo ' + setores[sector][2] + '.'
      }
    }
    if (p.modules.length === 4) {
      if (p.pos === 'base' && s.phase === 'roll') return 'Descanse na Base ou saia para buscar Energia.'
      if (p.pos !== 'base') return 'Volte à Base com pelo menos 5 Energias.'
    }
    if (s.phase === 'roll') return 'Role o dado para escolher sua rota.'
    return actions(s).length === 1 ? 'Movimento concluído.' : 'Use um Cordel ou encerre o turno.'
  }
  return {
    move: 'Escolha no tabuleiro onde parar. Avance ' + stepsLabel(s.steps) + '.',
    sector: s.phase === 'sector' && actions(s).length === 1 ? 'Receba 1 Energia.' : 'Receba Energia ou use o impulso para avançar.',
    star: 'Escolha como comprar seu Cordel.',
    draw: 'Escolha um Cordel para guardar.',
    crater: 'Proteja-se da tempestade ou perca 1 Energia.',
    quartz: 'Troque até ' + s.quartz + (s.quartz === 1 ? ' carta' : ' cartas') + ' por Energia.',
    bonus: 'Resultado ' + s.result + '. ' + (s.result === 3 ? 'Falta 1' : 'Faltam 2') + ' para lançar.'
  }[s.phase]
}

// A IA compara distâncias reais na malha e custos de chegada, sem consultar
// o próximo dado, o baralho fechado ou as cartas dos outros jogadores.
function distances(origin) {
  const result = { [origin]: 0 }, queue = [origin]
  for (const id of queue) {
    for (const next of nodes[id].neighbors) {
      if (next in result) continue
      result[next] = result[id] + 1
      queue.push(next)
    }
  }
  return result
}
const goals = short.map((_, i) => distances(mission(i)))
const home = distances('base')
function best(items, score) {
  let choice, value = -Infinity
  for (const item of items) {
    const v = score(item)
    if (v > value) { choice = item; value = v }
  }
  return { choice, value }
}
function cardValue(p, id) {
  const c = cards[id]
  const discount = p.modules.includes(c.sector) ? 0 : 2
  return discount + ({
    semente: 5, orvalho: 7, raizes: 2, turbo: 6, chave: 9, recarga: 1,
    troca: 5, mapa: 6, brilho: 4, saudade: 9, bussola: 8, mimi: 12
  })[c.effect]
}
function evaluate(s, to, balance, played = s.played) {
  const p = current(s), { type, sector } = nodes[to]
  if (p.id === 'luna' && occupied(s, to)) balance++
  if (type === 'energy' || type === 'sector') balance++
  if (type === 'crater' && !has(p, 'raizes')) balance--
  balance = Math.min(7, Math.max(0, balance))
  if (p.modules.length === 4) {
    if (to === 'base' && balance >= 5) return 150
    return -home[to] * 7 + Math.min(5, balance) * 11
  }
  if (type === 'mission' && !p.modules.includes(sector)) {
    const discounted = !played && p.hand.some(id => cards[id].sector === sector)
    if (balance >= (discounted ? 3 : 4)) return 100 + balance
    if (!played && (has(p, 'saudade') && balance >= 1 || has(p, 'orvalho') && balance >= 3 ||
        sector === 0 && has(p, 'semente') && balance >= 2 || has(p, 'brilho') && p.hand.length > 1 && balance >= 2)) return 80
    return -28 + balance * 7
  }
  let distance = Infinity
  goals.forEach((d, i) => { if (!p.modules.includes(i)) distance = Math.min(distance, d[to]) })
  let value = -distance * 7 + Math.min(balance, 4) * 7 + balance
  if (type === 'star') value += 4
  if (type === 'mission') value -= 12
  if (!played && has(p, 'mimi') && sector !== null && !p.modules.includes(sector) && balance >= 4) value += 50
  return value
}
function chooseCard(s, list) {
  const p = current(s), { sector } = nodes[p.pos]
  const target = p.modules.length === 4 ? 5 : 4
  const effect = key => list.find(a => a.kind === 'card' && cards[a.card].effect === key)
  const remote = effect('mimi')
  if (remote) return remote
  if (p.energy < target && effect('semente')) return effect('semente')
  if (p.energy <= target - 2 && effect('saudade')) return effect('saudade')
  if (p.energy < target && effect('orvalho')) return effect('orvalho')
  if (p.energy < target && effect('brilho')) return effect('brilho')
  if (p.energy < target && effect('saudade')) return effect('saudade')
  if (effect('chave') && p.energy >= 4 && !p.modules.includes(sector)) return effect('chave')
  const moves = list.filter(a => a.kind === 'card' && a.to && cards[a.card].effect !== 'chave')
  const route = best(moves, a => evaluate(s, a.to, p.energy + Number(a.target !== undefined), true))
  if (route.value > evaluate(s, p.pos, p.energy) + (s.phase === 'roll' ? 17 : 9)) return route.choice
  if (effect('bussola')) {
    const options = list.filter(a => a.kind === 'card' && a.steps)
    const plan = best(options, a => best(routes(s, a.steps).keys(), to => evaluate(s, to, p.energy, true)).value)
    if (plan.value >= 80 || home[p.pos] >= 5 || p.modules.length === 4) return plan.choice
  }
  if (p.energy <= 4 && effect('recarga')) return effect('recarga')
}
export function bot(s) {
  const list = actions(s), p = current(s)
  if (!list.length) return null
  const get = kind => list.find(a => a.kind === kind)
  if (list.length === 1) return list[0].id
  if (s.phase === 'bonus') return (get('power') || get('bonus')).id
  if (s.phase === 'crater') return get('card').id
  if (s.phase === 'draw') return best(list, a => cardValue(p, a.card)).choice.id
  if (s.phase === 'quartz') {
    if (p.energy >= 5) return get('done').id
    return best(list.filter(a => a.kind === 'convert'), a => -cardValue(p, a.card)).choice.id
  }
  if (s.phase === 'star') return (p.energy >= 6 && get('buy') || get('gain')).id
  if (s.phase === 'sector') {
    const next = best(routes(s, 2).keys(), to => evaluate(s, to, p.energy - 1))
    return (next.value > evaluate(s, p.pos, p.energy) && get('boost') || get('gain')).id
  }
  if (s.phase === 'move') {
    return best(list, a => {
      if (a.kind === 'move') return evaluate(s, a.to, p.energy)
      const turbo = a.kind === 'card', steps = s.steps + (turbo ? 3 : a.delta)
      const after = to => evaluate(s, to, p.energy - (a.cost || 0), s.played || turbo)
      return best(routes(s, steps).keys(), after).value - (turbo ? 7 : 4)
    }).choice.id
  }
  if (get('mission')) {
    return best(list.filter(a => a.kind === 'mission'), a => a.card ? 10 - cardValue(p, a.card) : 0).choice.id
  }
  const card = chooseCard(s, list)
  if (card) return card.id
  if (get('rest') && (p.modules.length === 4 || p.energy < 2)) return get('rest').id
  return (get('roll') || get('end')).id
}

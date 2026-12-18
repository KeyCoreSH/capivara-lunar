import { test } from 'node:test'
import assert from 'node:assert/strict'
import { actions, apply, bot, cards, create, nodes, prompt } from '../../site/jogar/motor.js'

const ids = ['heloisa', 'gustavo', 'luna', 'ricardo']
const player = (id, bot = true) => ({id, bot})
const step = (s, ...moves) => moves.reduce(apply, s)
const kinds = s => actions(s).map(a => a.kind)
const targets = s => actions(s).filter(a => a.kind === 'move').map(a => a.to)
const active = s => s.players[s.active]
const at = (id = 'luna', pos = 'base', energy = 2, ...effects) => {
  const s = create([player(id, false), player(id === 'ricardo' ? 'heloisa' : 'ricardo')], 31)
  s.active = 0
  s.visited = [pos]
  const hand = effects.map(effect => effect + '-1')
  assert.ok(hand.every(id => cards[id]))
  s.deck = s.deck.filter(id => !hand.includes(id))
  Object.assign(active(s), { pos, energy, hand })
  return s
}
const walk = (s, steps) => ({ ...s, phase: 'move', steps, dice: steps })
// Sementes que produzem as faces de 1 a 6 e uma sequência de dois raios.
const seedFor = [null, 7, 0, 14, 1, 2, 4]
const face = (s, n) => ({ ...s, seed: seedFor[n] })

test('Preparação, sorteio determinístico, cópia JSON e rejeição de entradas', () => {
  const players = ids.map(id => player(id))
  const s = create(players, 0)
  assert.deepEqual(s, create(players, 0))
  assert.deepEqual(s, JSON.parse(JSON.stringify(s)))
  assert.match(s.log[0], /Sorteio/)
  assert.ok(s.players.every(p => p.pos === 'base' && p.energy === 2 && !p.modules.length && !p.hand.length))
  assert.equal(s.deck.length, 24)
  assert.equal(new Set(s.deck).size, 24)
  for (const i of [0, 1, 2, 3]) assert.equal(s.deck.filter(id => cards[id].sector === i).length, 6)
  for (const id of s.deck) assert.equal(s.deck.filter(c => cards[id].effect === cards[c].effect).length, 2)
  assert.throws(() => create([players[0], players[0]], 10))
  assert.throws(() => create([players[0]], 10))
  assert.throws(() => create([players[0], player('mimi')], 1))
  assert.throws(() => apply(s, 'launch'))
  const t = apply(s, 'roll')
  assert.deepEqual(s, create(players, 0))
  assert.deepEqual(t, apply(JSON.parse(JSON.stringify(s)), 'roll'))
})

test('Apenas os líderes repetem o sorteio em caso de empate', () => {
  const s = create(ids.map(id => player(id)), 11)
  assert.match(s.log[0], /Heloísa 4 · Gustavo 3 · Luna 2 · Ricardo 4/)
  assert.match(s.log[1], /Heloísa 2 · Ricardo 1/)
  assert.equal(active(s).id, 'heloisa')
  assert.equal(active(step(s, 'rest', 'end')).id, 'gustavo')
})

test('37 casas ligadas nos dois sentidos, setores da órbita e paradas permitidas', () => {
  assert.equal(Object.keys(nodes).length, 37)
  for (const [id, node] of Object.entries(nodes)) {
    for (const next of node.neighbors) assert.ok(nodes[next].neighbors.includes(id))
  }
  for (const i of [0, 1, 2, 3]) {
    assert.equal(nodes['o' + i + '-1'].sector, i)
    assert.equal(nodes['o' + i + '-2'].sector, null)
    assert.equal(nodes['o' + i + '-3'].sector, (i + 1) % 4)
    assert.equal(nodes['s' + i + '-5'].type, 'mission')
  }
  assert.deepEqual(targets(walk(at(), 1)), ['s0', 's1', 's2', 's3'])
  const moves = targets(walk(at('luna', 's0-2'), 4))
  assert.ok(moves.includes('base') && moves.includes('s0-5') && moves.includes('s1'))
  assert.ok(!moves.includes('s0-3'))
})

test('Raio repete, estrela compra sem mover nem ativar a casa', () => {
  const s = at('luna', 's1-3', 1, 'recarga')
  s.seed = 5
  const lightning = step(s, 'card-recarga-1', 'roll')
  assert.deepEqual(kinds(lightning), ['roll'])
  assert.equal(active(lightning).energy, 5)
  const again = apply(lightning, 'roll')
  assert.equal(active(again).energy, 7)
  const star = apply(face(again, 6), 'roll')
  assert.equal(star.phase, 'draw')
  assert.equal(star.options.length, 1)
  const t = apply(star, actions(star)[0].id)
  assert.equal(active(t).pos, 's1-3')
  assert.equal(active(t).energy, 7)
  assert.deepEqual(kinds(t), ['end'])
})

test('Heloísa olha uma a mais na estrela, no dado e com Orvalho, sem duplicar cartas', () => {
  const start = at('heloisa', 'base', 2, 'orvalho')
  const star = apply(walk(start, 1), 'move-s0')
  assert.equal(apply(star, 'gain').options.length, 2)
  const buy = apply(star, 'buy')
  assert.equal(active(buy).energy, 0)
  assert.equal(buy.options.length, 4)
  const t = apply(buy, actions(buy)[2].id)
  assert.equal(t.discard.length, 3)
  assert.ok(active(t).hand.includes(buy.options[2]))
  assert.equal(apply(face(start, 6), 'roll').options.length, 2)
  const dew = apply(start, 'card-orvalho-1')
  assert.equal(dew.options.length, 2)
  assert.equal(active(dew).energy, 3)
  assert.equal(apply(dew, actions(dew)[0].id).phase, 'roll')
})

test('Descarte reembaralhado quando necessário, monte vazio não trava o jogo', () => {
  const s = at('heloisa')
  s.discard = s.deck.splice(0, 1)
  s.players[1].hand = s.deck.splice(0)
  const t = apply(face(s, 6), 'roll')
  assert.equal(t.options.length, 1)
  const kept = apply(t, actions(t)[0].id)
  assert.equal(kept.deck.length + kept.discard.length, 0)
  const next = step(face(kept, 6), 'end', 'roll')
  assert.equal(next.phase, 'after')
  assert.ok(kinds(next).includes('end'))
})

test('Gustavo ajusta o número uma vez, Ricardo salta e Luna ganha na chegada ocupada', () => {
  const s = walk(at('gustavo'), 4)
  const t = apply(s, 'power-1')
  assert.equal(t.steps, 5)
  assert.equal(active(t).energy, 1)
  assert.ok(!kinds(t).includes('power'))
  assert.equal(apply(s, 'power--1').steps, 3)
  assert.ok(!kinds(walk(at('gustavo', 'base', 0), 1)).includes('power'))
  const r = walk(at('ricardo', 's0-2'), 1)
  r.players[1].pos = 's0-4'
  assert.deepEqual(actions(r).find(a => a.to === 's0-5').path, ['s0-3', 's0-4', 's0-5'])
  assert.equal(active(apply(r, 'move-s0-5')).energy, 2)
  const l = walk(at(), 1)
  l.players[1].pos = 's0'
  assert.equal(active(apply(l, 'move-s0')).energy, 3)
})

test('Impulso único bloqueia o retorno e resolve só a chegada', () => {
  const s = step(walk(at('gustavo', 's0'), 1), 'move-o0-1', 'boost')
  assert.equal(active(s).energy, 1)
  assert.deepEqual(targets(s), ['o0-3'])
  assert.ok(!kinds(s).includes('power'))
  const t = apply(s, 'move-o0-3')
  assert.equal(active(t).energy, 2)
  assert.deepEqual(kinds(t), ['end'])
  assert.throws(() => apply(t, 'boost'))
  const empty = apply(walk(at('luna', 's0', 0), 1), 'move-s0-1')
  assert.deepEqual(kinds(empty), ['gain'])
})

test('Bússola e Raízes na cratera, Turbo só antes de andar, proteção opcional', () => {
  const s = at('luna', 's0', 2, 'bussola', 'raizes', 'turbo')
  assert.equal(kinds(s).filter(k => k === 'card').length, 4)
  const compass = apply(s, 'card-bussola-1-3')
  assert.equal(compass.steps, 3)
  assert.ok(!kinds(compass).includes('card'))
  const crater = apply(compass, 'move-s0-3')
  assert.equal(active(apply(crater, 'lose')).energy, 1)
  const shield = apply(crater, 'card-raizes-1')
  assert.equal(active(shield).energy, 2)
  assert.equal(shield.discard.length, 2)
  const turbo = step(walk(s, 1), 'card-turbo-1', 'move-s0-4')
  assert.equal(active(turbo).energy, 2)
  const t = step(walk(at('luna', 's0-2', 1, 'raizes', 'semente'), 1), 'move-s0-3', 'card-raizes-1', 'card-semente-1')
  assert.equal(active(t).energy, 3)
})

test('Troca move os dois sem ativar a casa do outro peão nem permitir retorno', () => {
  const s = at('luna', 's0-2', 3, 'troca')
  s.players[1].pos = 's1-2'
  const t = apply(s, 'card-troca-1-1')
  assert.equal(active(t).pos, 's1-2')
  assert.equal(active(t).energy, 5)
  assert.equal(t.players[1].pos, 's0-2')
  assert.equal(t.players[1].energy, 3)
  assert.deepEqual(kinds(t), ['end'])
  assert.ok(!kinds(at('luna', 'base', 2, 'troca')).includes('card'))
})

test('Caju gira 180 graus e o raio da órbita não pertence a nenhum setor', () => {
  const s = at('luna', 'o3-2', 4, 'mapa', 'chave', 'mimi', 'semente')
  assert.equal(kinds(s).filter(k => k === 'card').length, 1)
  const t = apply(s, 'card-mapa-1')
  assert.equal(active(t).pos, 'o1-2')
  assert.equal(active(t).energy, 5)
  assert.equal(active(apply(at('luna', 's1-3', 2, 'mapa'), 'card-mapa-1')).energy, 1)
  assert.throws(() => apply(at('luna', 'base', 2, 'mapa'), 'card-mapa-1'))
})

test('Quartzo descarta até duas, Saudade premia todos, Semente respeita o teto', () => {
  const s = at('luna', 'base', 2, 'brilho', 'turbo', 'troca', 'saudade')
  const quartz = step(s, 'card-brilho-1', 'convert-turbo-1')
  assert.equal(active(quartz).energy, 4)
  assert.equal(apply(quartz, 'done').phase, 'roll')
  const t = apply(quartz, 'convert-troca-1')
  assert.equal(active(t).energy, 6)
  assert.equal(t.discard.length, 3)
  assert.ok(!kinds(t).includes('card'))
  const all = apply(s, 'card-saudade-1')
  assert.deepEqual(all.players.map(p => p.energy), [5, 3])
  assert.equal(active(apply(at('luna', 'base', 6, 'semente'), 'card-semente-1')).energy, 7)
})

test('Quatro missões, desconto na cor certa, pagamento antes de rolar, sem repetição', () => {
  for (let i = 0; i < 4; i++) {
    const color = Object.values(cards).find(card => card.sector === i).effect
    const s = at('luna', 's' + i + '-5', 3, color)
    assert.throws(() => apply(s, 'mission'))
    const t = apply(s, 'mission-' + color + '-1')
    assert.deepEqual(active(t).modules, [i])
    assert.equal(active(t).energy, 0)
    assert.deepEqual(active(t).hand, [])
    active(t).energy = 7
    assert.deepEqual(kinds(t), ['roll'])
  }
  const noDiscount = at('luna', 's2-5', 3, 'turbo')
  assert.ok(!kinds(noDiscount).includes('mission'))
  const full = step(walk(at('luna', 's1-4', 4), 4), 'move-s1-5', 'mission')
  assert.deepEqual(active(full).modules, [1])
  assert.equal(active(full).energy, 0)
})

test('Toni desloca, Mimi conclui à distância e nenhuma delas acumula desconto', () => {
  const s = at('luna', 'o1-3', 4, 'mimi', 'chave', 'mapa')
  const t = apply(s, 'card-mimi-1')
  assert.deepEqual(active(t).modules, [2])
  assert.equal(active(t).energy, 0)
  assert.equal(active(t).pos, 'o1-3')
  assert.deepEqual(kinds(t), ['roll'])
  const teleported = apply(s, 'card-chave-1')
  assert.equal(active(teleported).pos, 's2-5')
  assert.deepEqual(kinds(teleported), ['mission', 'end'])
  assert.equal(active(apply(teleported, 'mission')).energy, 0)
  active(s).energy = 3
  assert.throws(() => apply(s, 'card-mimi-1'))
  assert.deepEqual(kinds(apply(s, 'card-chave-1')), ['end'])
})

test('Base, descanso, lançamento direto, nova tentativa e gasto opcional', () => {
  const s = at('luna', 'base', 4, 'saudade')
  active(s).modules = [0, 1, 2, 3]
  assert.ok(!kinds(s).includes('launch'))
  const rest = apply(s, 'rest')
  assert.equal(active(rest).energy, 5)
  assert.deepEqual(kinds(rest), ['end'])
  const ready = step(rest, 'end', 'rest', 'end')
  assert.deepEqual(kinds(ready), ['launch'])
  const win = apply(face(ready, 4), 'launch')
  assert.equal(win.winner, 0)
  assert.equal(active(win).energy, 5)
  assert.deepEqual(actions(win), [])
  assert.throws(() => apply(win, 'end'))
  const bonus = apply(face(ready, 3), 'launch')
  assert.deepEqual(kinds(bonus), ['bonus', 'end'])
  const paid = apply(bonus, 'bonus')
  assert.equal(paid.winner, 0)
  assert.equal(active(paid).energy, 3)
  const failed = apply(face(ready, 1), 'launch')
  assert.deepEqual(kinds(failed), ['end'])
  assert.equal(active(failed).pos, 'base')
  assert.equal(active(failed).modules.length, 4)
  assert.equal(apply(face(ready, 5), 'launch').dice, 2)
})

test('Gustavo combina bônus e habilidade só quando ainda disponível', () => {
  const s = at('gustavo', 's3', 6)
  active(s).modules = [0, 1, 2, 3]
  const ready = apply(walk(s, 1), 'move-base')
  assert.deepEqual(kinds(ready), ['launch'])
  const test = apply(face(ready, 2), 'launch')
  for (const moves of [['bonus', 'power'], ['power', 'bonus']]) {
    const win = step(test, ...moves)
    assert.equal(win.winner, 0)
    assert.equal(active(win).energy, 3)
  }
  const used = step(walk(s, 2), 'power--1', 'move-base')
  const failed = apply(face(used, 2), 'launch')
  assert.deepEqual(kinds(failed), ['end'])
})

function invariant(s, choices) {
  assert.ok(prompt(s)?.length)
  assert.ok(s.log.length <= 60)
  assert.equal(choices.length, new Set(choices.map(a => a.id)).size)
  assert.equal(new Set(s.visited).size, s.visited.length)
  assert.equal(s.visited.at(-1), active(s).pos)
  const held = s.players.flatMap(p => p.hand)
  assert.deepEqual([...s.deck, ...s.discard, ...s.options, ...held].sort(), Object.keys(cards).sort())
  for (const p of s.players) {
    assert.ok(p.energy >= 0 && p.energy <= 7)
    assert.ok(nodes[p.pos])
    assert.equal(p.modules.length, new Set(p.modules).size)
    assert.ok(p.modules.every(i => i >= 0 && i <= 3))
  }
  const moves = choices.filter(a => a.kind === 'move')
  assert.equal(moves.length, new Set(moves.map(a => a.to)).size)
  for (const a of moves) {
    let from = active(s).pos
    for (const to of a.path) {
      assert.ok(nodes[from].neighbors.includes(to))
      assert.ok(!s.visited.includes(to))
      from = to
    }
    assert.equal(from, a.to)
  }
}

test('72 partidas com 2 a 4 jogadores terminam com uma única vitória e ações legais', () => {
  for (let size = 2; size <= 4; size++) {
    for (let seed = 0; seed < 24; seed++) {
      const people = Array.from({length: size}, (_, i) => player(ids[(i + seed) % 4]))
      let s = create(people, seed)
      for (let i = 0; i < 1200 && s.winner === null; i++) {
        const choices = actions(s), decision = bot(s)
        invariant(s, choices)
        assert.ok(choices.some(a => a.id === decision))
        s = apply(s, decision)
      }
      assert.equal(s.phase, 'won', 'semente ' + seed + ', ' + size + ' jogadores')
      assert.equal(s.winner, s.active)
      assert.equal(active(s).pos, 'base')
      assert.equal(active(s).modules.length, 4)
      assert.ok(s.result >= 4)
    }
  }
})

test('Decisões variadas, inclusive opções que a IA costuma evitar, sem travamentos', () => {
  let random = 0xAFE
  for (let game = 0; game < 12; game++) {
    let s = create(ids.map(id => player(id, false)), game)
    for (let i = 0; i < 400 && s.winner === null; i++) {
      const choices = actions(s)
      invariant(s, choices)
      assert.ok(choices.length > 0)
      random = (Math.imul(random, 1664525) + 1013904223) >>> 0
      s = apply(s, choices[random % choices.length].id)
    }
  }
})

// O anfitrião guarda o sorteio, a ordem das cartas e as mãos da mesa.
// Os demais navegadores precisam só das contagens e das próprias escolhas.
export function viewFor(s, seat) {
  if (!s) return null
  const { seed, players, deck, discard, options, ...publicState } = s
  return {
    ...publicState,
    players: players.map((p, i) => i === seat ? p : { ...p, hand: [], handSize: p.hand.length }),
    remaining: deck.length + discard.length,
    options: s.active === seat ? options : []
  }
}

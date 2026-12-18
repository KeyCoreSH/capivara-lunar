import { personagens, setores, regras } from '../jogo.js'
import { nodes, cards, prompt } from './motor.js'

export const heroes = personagens.slice(0, 4)
export const hero = id => heroes.find(h => h[0] === id)
export const art = (id, css = '') => `<img class="${css}" src="../arte/${id}.webp" alt="" draggable="false">`
export function escape(value) {
  const span = document.createElement('span')
  span.textContent = value
  return span.innerHTML
}

const paths = {
  play: 'M6 4q0-2 2-1l13 8q1.6 1 0 2L8 21q-2 1-2-1Z',
  back: 'M20 12H4m7-7-7 7 7 7',
  book: 'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14',
  sound: 'M3 9v6h4l5 4V5L7 9ZM16 8q4 4 0 8m3-11q7 7 0 14',
  mute: 'M3 9v6h4l5 4V5L7 9Zm13 0 6 6m0-6-6 6',
  expand: 'M4 9V4h5m6 0h5v5m0 6v5h-5m-6 0H4v-5',
  close: 'M6 6l12 12M6 18 18 6',
  menu: 'M3 5h18M3 12h18M3 19h18',
  globe: 'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM2 12h20M12 2q-9 10 0 20 9-10 0-20',
  users: 'M14 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0ZM2 20c0-8 15-8 15 0M17 4q6 4 0 8m1 3q4 1 4 5',
  bot: 'M4 7h16v13H4zM12 7V3m-1 0h2M8 12v2m8-2v2M2 12v3m20-3v3',
  check: 'M4 12l5 5L20 6',
  copy: 'M8 8h12v13H8zM4 16V3h12',
  plus: 'M5 12h14M12 5v14', minus: 'M5 12h14',
  reset: 'M20 12a8 8 0 1 1-16 0 8 8 0 1 1 16 0ZM12 2v5m0 10v5M2 12h5m10 0h5',
  history: 'M3 10a9 9 0 1 1 2 8M2 4v6h6m4-3v6l4 2',
  fast: 'M2 5l9 7-9 7ZM12 5l9 7-9 7Z',
  bolt: 'M14 2 4 14h7l-1 8 10-13h-7Z',
  star: 'm12 2 3 6 7 1-5 5 1 7-6-3-6 3 1-7-5-5 7-1Z',
  cards: 'm9 6 11-2 2 15-11 2ZM6 4 2 5l3 15h2',
  dice: 'M6 3h12q3 0 3 3v12q0 3-3 3H6q-3 0-3-3V6q0-3 3-3ZM8 8h.1M12 12h.1m3.9 4h.1m-8.1 0h.1M16 8h.1',
  rocket: 'M6 13Q10 2 21 3q0 11-10 15Zm0 0-4-1q1-5 7-5m2 11 1 4q5-1 5-7m-9 2-4 4M16 9a1 1 0 1 1-2 0 1 1 0 1 1 2 0Z',
  flag: 'M5 22V3q4-2 7 0t8 0v11q-5 2-8 0t-7 0'
}
export function icon(name) {
  return `<svg class="ico ${name}" viewBox="0 0 24 24" fill="${['play','star','bolt','fast'].includes(name) ? 'currentColor':'none'}" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${paths[name]}"/></svg>`
}
export const button = (key, sym, label, css='soft', attrs='') =>
  `<button data-do="${key}" class="${css}" ${attrs}>${sym ? icon(sym) : ''}${label}</button>`
export const circle = (key, sym, label, css='') =>
  button(key, sym, '', 'round '+css, `aria-label="${label}" title="${label}"`)

export function title(saved, invite) {
  const cta = invite ? button('join','globe','Entrar na sala','primary') + button('home','back','Menu inicial','glass') :
    (saved ? button('continue','play','Continuar','primary') : '') +
    button('setup',saved?'plus':'play',saved?'Nova partida':'Jogar agora',saved?'glass':'primary') +
    button('online','globe','Sala online','glass')
  return `<div class="cover"></div><div class="wordmark"><h1>Capivara <span>Lunar</span></h1>
    <p>Missão Artemis-Capivara</p></div><div class="calls"><div>${cta}</div>${invite?'<small>Convite para uma partida por WebRTC • mantenha esta aba aberta.</small>':''}</div>`
}
const modes = { cpu:['bot','Computador'], local:['users','Mesmo aparelho'], online:['globe','Sala online'] }
export function setup(mode, count, roster, slot) {
  const h = hero(roster[slot])
  const picker = (key, label, active, css='') => button(key,null,label,css,`aria-pressed="${active}"`)
  return `<section class="panel setup">
    <h1>Nova partida</h1>
    <p class="note">Complete as quatro missões e volte à Base com 5 Energias para lançar o foguete.</p>
    <div class="modes">${Object.entries(modes).map(([id,[sym,name]])=>picker('mode-'+id,icon(sym)+name,id===mode)).join('')}</div>
    <div class="numbers"><strong>Jogadores</strong>${[2,3,4].map(n=>picker('count-'+n,n,n===count)).join('')}</div>
    <div class="slots">${roster.slice(0,count).map((id,i)=>picker('slot-'+i,
      `<small>${mode==='local'?'Pessoa '+(i+1):!i?'Você':mode==='online'?'Convidado '+i:'CPU '+i}</small>${hero(id)[1]}`,i===slot)).join('')}</div>
    <div class="heroes">${heroes.map(([id,name,,, ,color])=>picker('pick-'+id,`<span style="--color:${color}">${art(id)}<b>${name}</b>${icon('check')}</span>`,id===h[0])).join('')}</div>
    <div class="skill"><strong style="color:${h[5]}">${h[3]}</strong> ${h[4]}</div>
    ${mode==='online'?'<p class="note">Você escolhe os peões e compartilha o link. A sala usa WebRTC e fica aberta enquanto você estiver aqui.</p>':''}
    ${button('start',mode==='online'?'globe':'play',mode==='online'?'Criar sala':'Iniciar partida','primary')}
  </section>`
}
export function lobby(roster, seats, seat, url) {
  const ready = seats.length===roster.length
  return `<section class="panel lobby"><span class="eyebrow">${seats.length} de ${roster.length} na sala</span>
    <h1>Sala online</h1><div class="members">${roster.map((id,i)=>`<div class="member">${art(id)}<strong>${hero(id)[1]}${i===seat?' (você)':''}</strong><small>${!i?'Anfitrião':seats.includes(i)?'Conectado':'Aguardando…'}</small></div>`).join('')}</div>
    ${seat===0 ? `<label for="invite">Envie o convite para seus amigos</label><div class="share"><input id="invite" readonly value="${url}">${button('copy','copy','Copiar')}</div>
    <p class="note">Mantenha a aba aberta. Quem tiver o link poderá ocupar uma vaga.</p>${button('begin','play','Começar partida','primary',ready?'':'disabled')}` :
    '<p>Aguarde o anfitrião iniciar a partida.</p>'}
    </section>`
}

export function table() {
  return `<section id="crew" aria-label="Tripulação"></section>
    <section id="space" aria-label="Tabuleiro lunar">
      <div id="board"><div class="loading">Preparando a Lua…</div></div>
      <div class="camera">${circle('out','minus','Afastar')}${circle('reset','reset','Centralizar tabuleiro')}${circle('in','plus','Aproximar')}</div>
      <button id="feed" data-do="history"></button>
    </section>
    <section id="console" aria-label="Controles do turno"></section>`
}
function modules(p) {
  return setores.map(([,name,mod,,color],i)=>`<i style="--color:${color}" class="${p.modules.includes(i)?'got':''}" title="${name} • ${mod}"></i>`).join('')
}
export function crew(s, mode, seat, seats) {
  return `<h2>Tripulação</h2><div class="players">${s.players.map((p,i)=>{
    const [,name,,,,color] = hero(p.id)
    const sub = p.bot?'CPU':mode==='local'?'P'+(i+1):seat===i?'Você':!seats.includes(i)?'Ausente':'P'+(i+1)
    return `<button class="player ${i===s.active?'active':''}" style="--tint:${color}" data-do="player-${i}" aria-label="${name}, ${sub}, ${p.energy} Energias, ${p.modules.length} módulos">
      ${art(p.id)}<span class="identity">${name} <small>${sub}</small></span>
      <span class="stats">${icon('bolt')}${p.energy} <span class="mods">${modules(p)}</span>${p.modules.length}/4</span>
    </button>`
  }).join('')}</div>
  ${button('legend','star','Guia das casas','glass objectives')}`
}
const symbols = {roll:'dice',end:'check',launch:'rocket',gain:'bolt',power:'bolt',mission:'flag',boost:'fast',buy:'cards',card:'cards',bonus:'bolt',rest:'bolt',draw:'cards'}
export function choice(a, highlight=false, label=a.label) {
  if (a.kind==='draw') {
    const [ ,sector,,,tint] = setores[cards[a.card].sector]
    return `<button class="action soft draw" data-action="${a.id}" style="--card:${tint}"><span><b>${sector}</b>${label}<small>${a.detail}</small></span></button>`
  }
  const sym = a.kind==='gain'&&label.includes('Cordel')?'cards':symbols[a.kind]
  return `<button class="action ${highlight?'primary':'soft'}" data-action="${a.id}">${sym?icon(sym):''}<span>${label}${a.detail&&a.kind!=='card'?`<small>${a.detail}</small>`:''}</span></button>`
}
export function hand(p, available) {
  return p.hand.length ? p.hand.map(id=>{
    const c = cards[id], plays = available.filter(a=>a.kind==='card'&&a.card===id)
    return `<article class="cordel" style="--tint:${setores[c.sector][4]}">
      <small>${setores[c.sector][1]}</small><h3>${c.name}</h3>
      <blockquote>${c.verse}</blockquote><p>${c.text}</p>
      ${plays.length?plays.map(a=>choice(a,true,a.label===c.name?'Jogar carta':a.label)).join(''):'<small>Indisponível nesta etapa</small>'}</article>`
  }).join('') : '<p>Você ainda não tem Cordéis. Pare em uma Estrela ou tire uma estrela no dado para comprar.</p>'
}
const face = value => value === 5?icon('bolt'):value === 6?icon('star'):value
export function controls(s, available, own, seat, mode, seats, fast) {
  const p = s.players[s.active], h = hero(p.id), node = nodes[p.pos]
  const mine = mode==='local'?p:s.players[seat]
  const playable = own && available.some(a=>a.kind==='card')
  const missing = mode==='online'&&!seats.includes(s.active)&&!p.bot
  const moves = available.filter(a=>a.kind==='move')
  const options = available.filter(a=>!['move','card'].includes(a.kind))
  const auto = available.length===1&&available[0].kind==='end'
  let main = ''
  if (own) {
    main = (moves.length?button('destinations','flag',`Ver destinos (${moves.length})`,'soft'):'') +
      (playable && s.phase==='crater'?button('hand','cards','Usar Raízes Firmes','primary'):'') +
      options.map((a,i)=>choice(a,i===0&&!moves.length&&s.phase!=='crater'&&a.kind!=='convert')).join('')
  } else if (p.bot && seat===0) main=button('speed','fast',fast?'Velocidade 2×':'Velocidade 1×')
  else if (missing && !seat) main=button('replace','bot','Substituir por CPU')
  const status = s.winner!==null?'Vitória':own ? mode==='local'?'Pessoa '+(s.active+1):'Sua vez' : p.bot?'Computador':missing?'Desconectado':'Aguardando'
  const info = s.winner!==null?s.log.at(-1):own?(auto?s.log.at(-1):prompt(s)):missing?'Aguardando reconexão de '+h[1]+'.':s.log.at(-1)
  return `<div class="console panel" style="--tint:${h[5]}">
    <div class="turnhead"><div><small class="eyebrow">${status}</small><h2>${h[1]}</h2><small class="location">${node.name}</small></div>
      ${s.dice?`<span class="die" aria-label="Dado ${s.dice}">${face(s.dice)}</span>`:art('dado','unrolled')}</div>
    <p class="prompt" aria-live="polite">${escape(info)}</p>
    <div class="options">${main}</div>
    <div class="tools">${button('hand','cards','Cordéis · '+mine.hand.length,playable?'playable':'') }${button('goals','rocket','Missões','')}</div>
  </div>`
}
export function goals(p) {
  return `<p>Entregue 4 Energias em cada missão ou 3 e um Cordel da mesma cor.</p>${setores.map(([id,name,mod,guide,color],i)=>
    `<div class="member">${art('marco-'+id)}<div><strong style="color:${color}">${name}</strong><br>${mod}<small>${guide}</small></div>${p.modules.includes(i)?icon('check'):''}</div>`).join('')}
    <p><strong>Para vencer</strong>, volte à Base com os quatro módulos e pelo menos 5 Energias. Alcance 4 no teste de lançamento.</p>`
}
export function inspect(node, players) {
  const notes = {star:'Compre um Cordel ou gaste 2 Energias para escolher entre três.',sector:'Ganhe 1 Energia ou pague 1 para avançar mais duas casas.', energy:'Ganhe 1 Energia.', crater:'Perca 1 Energia ou use Raízes Firmes.',base:'Descanse para ganhar 1 Energia ou lance o foguete com 4 módulos e 5 Energias.',mission:'Entregue 4 Energias ou 3 e um Cordel do setor para receber o módulo.'}
  const here = players.filter(p=>p.pos===node.id).map(p=>hero(p.id)[1])
  return `<p>${notes[node.type]}</p>${node.sector!==null?'<p>Módulo do setor • '+setores[node.sector][2]+'</p>':''}${here.length?'<p>Nesta casa • '+here.join(', ')+'</p>':''}`
}
export function legend() {
  return regras[2][1].map(t=>'<p>'+t+'</p>').join('')
}
export function help() {
  return `<p>${regras[0][1][0]}</p>
    <p>O sorteio escolhe quem começa. Role o dado e toque numa casa iluminada ou abra <strong>Ver destinos</strong>. Toque num peão da lista para consultar seu poder e em <strong>Cordéis</strong> para usar as cartas.</p>
    <p>Use os botões para aproximar e centralizar o tabuleiro. Quando estiver ampliado, arraste para explorar.</p>
    ${regras.slice(1,6).map(([name,items])=>`<details><summary>${name}</summary>${items.map(t=>'<p>'+t+'</p>').join('')}</details>`).join('')}`
}

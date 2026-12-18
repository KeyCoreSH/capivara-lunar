import { create, actions, apply, bot, nodes, cards } from './motor.js'
import { viewFor } from './visao.js'
import * as ui from './interface.js'
const { icon, button, circle, hero, art, escape } = ui
const $ = q => document.querySelector(q)
const app = $('#app'), topbar = $('#top'), dialog = $('#popup'), notice = $('#aviso')
const saveKey = 'capivara-lunar.partida.1'
const read = key => { try { return JSON.parse(localStorage.getItem(key)) } catch { return null } }
const write = (key, value) => {
  try {
    if (value === null) localStorage.removeItem(key)
    else localStorage.setItem(key, JSON.stringify(value))
  } catch { if (key === saveKey) notify('Armazenamento indisponível. Jogue sem fechar esta aba.') }
}
let sound = read('lunar.som') !== false, fast = read('lunar.rapido') === true
let audio, timer, toast, board, state, screen, available, popup
let mode = 'cpu', seat = 0, seats = [0], count = 2, slot = 0, roster = ui.heroes.map(h=>h[0])
let connection, pending, revision = 0, sent = false
const inviteCode = () => location.hash.match(/^#sala=([a-f0-9]{32})$/)?.[1]
const url = () => location.href.split('#')[0] + '#sala=' + connection.code
const myTurn = () => state && !state.players[state.active].bot && (mode==='local'||state.active===seat)
const mine = () => state.players[mode==='local'?state.active:seat]
const smallMotion = matchMedia('(prefers-reduced-motion: reduce)')

function chime(notes, time=.065) {
  if (!sound || !window.AudioContext) return
  try {
    audio ||= new AudioContext()
    if (audio.state==='suspended') audio.resume().catch(()=>{})
    notes.forEach((freq,i)=>{
      const o=audio.createOscillator(), g=audio.createGain(), at=audio.currentTime+time*i
      o.frequency.value=freq
      g.gain.setValueAtTime(.001,at)
      g.gain.exponentialRampToValueAtTime(.052,at+.009)
      g.gain.exponentialRampToValueAtTime(.001,at+time*2)
      o.connect(g).connect(audio.destination)
      o.start(at)
      o.stop(at+time*2)
    })
  } catch { /* O jogo também funciona sem áudio. */ }
}
function notify(text) {
  clearTimeout(toast)
  notice.textContent = text
  notice.hidden=false
  toast=setTimeout(()=>notice.hidden=true,3500)
}
function page(name, html) {
  screen = name
  document.body.dataset.page = name
  app.innerHTML = html
  header()
  window.scrollTo(0,0)
}
function header() {
  const back = screen==='title' ? `<a class="glass home" href="../">${icon('back')}<span>Jogo de mesa</span></a>` :
    screen==='table'?circle('pause','menu','Menu da partida')+`<div class="brand"><img src="../arte/emblema.svg" alt="">Capivara <b>Lunar</b></div>` :
    button(['lobby','waiting'].includes(screen)?'exit':'home','back','Voltar','glass')
  const progress = screen==='table'?`<strong class="roundno">Rodada ${Math.ceil(state.turn/state.players.length)}</strong>`:''
  topbar.innerHTML=`<div>${back}${progress}</div><div>
    ${screen==='table'?circle('history','history','Histórico da partida'):''}
    ${circle('sound',sound?'sound':'mute',sound?'Desligar som':'Ligar som')}
    ${document.fullscreenEnabled?circle('fullscreen','expand','Alternar tela cheia','fullscreen'):''}
    ${button('help','book','<span>Como jogar</span>','glass help','aria-label="Como jogar"')}</div>`
}
function modal(key,title,html) {
  popup=key
  dialog.innerHTML=`<div class="modalhead"><h2 id="popupTitle">${title}</h2>${circle('close','close','Fechar')}</div>${html}`
  if (!dialog.open) dialog.showModal()
  dialog.scrollTop=0
  if(mode!=='online')clearTimeout(timer)
}
function closeModal() {
  popup=null
  if (dialog.open) dialog.close()
  dialog.replaceChildren()
}
dialog.addEventListener('cancel',e=>{ e.preventDefault(); command('close') })
dialog.addEventListener('click',e=>{
  if(e.target===dialog){
    const {top,bottom,left,right}=dialog.getBoundingClientRect()
    if(e.clientY<top||e.clientY>bottom||e.clientX<left||e.clientX>right) command('close')
  }
})
function leave() {
  clearTimeout(timer)
  closeModal()
  board?.destroy()
  board=null
  pending?.abort()
  connection?.close()
  pending=connection=state=null
  seats=[0]
  seat=revision=0
  sent=false
  notice.hidden=true
}
function home(clear=true) {
  leave()
  if(clear && location.hash)history.replaceState(null,'',location.href.split('#')[0])
  page('title',ui.title(Boolean(read(saveKey)),inviteCode()))
}
function setup() { page('setup', ui.setup(mode,count,roster,slot)) }
function start() {
  closeModal()
  if(mode==='online') return room()
  begin()
}
function begin() {
  if(mode==='online' && (seat!==0||seats.length!==count)) return
  state=create(roster.slice(0,count).map((id,i)=>({id,bot:mode==='cpu'&&i!==0})),crypto.getRandomValues(new Uint32Array(1))[0])
  if(mode==='online') broadcast()
  play()
}
function resume() {
  try {
    const data=read(saveKey)
    if(!['cpu','local'].includes(data.mode)) throw new Error()
    validate(data.state)
    mode=data.mode
    state=data.state
    count=state.players.length
    const ids=state.players.map(p=>p.id)
    roster=[...ids,...ui.heroes.map(h=>h[0]).filter(id=>!ids.includes(id))]
    play()
  } catch {
    write(saveKey,null)
    home()
    notify('A partida salva não pôde ser retomada.')
  }
}
function play() {
  closeModal()
  chime([330,494,660])
  if(screen!=='table'){
    page('table',ui.table())
    loadBoard($('#board'))
  }
  render()
}
async function loadBoard(el) {
  const events={
    onSelect:id=>{
      const a=available.find(a=>a.to===id&&a.kind==='move')
      if(a && !dialog.open) choose(a.id)
    },
    onInspect:id=>{
      const node=nodes[id]
      if(node&&state)modal('inspect',node.name,ui.inspect(node,state.players))
    }
  }
  try {
    const {createBoard}=await import('./cena.js')
    if(!el.isConnected)return
    el.replaceChildren()
    board=createBoard(el,events)
  } catch {
    const {createBoard}=await import('./mapa.js')
    if(!el.isConnected)return
    el.replaceChildren()
    board=createBoard(el,events)
    notify('Modo 2D ativo neste navegador.')
  }
  updateBoard()
}
function updateBoard(path) {
  board?.update({players:state.players,active:state.active,winner:state.winner,
    moves:myTurn()&&!sent?available.filter(a=>a.kind==='move'):[],path})
}
function render(a) {
  clearTimeout(timer)
  sent=false
  if(mode!=='online')write(saveKey,state.winner===null?{mode,state}:null)
  available=actions(state)
  const p=state.players[state.active]
  $('.roundno').textContent='Rodada '+Math.ceil(state.turn/state.players.length)
  $('#crew').innerHTML=ui.crew(state,mode,seat,seats)
  $('#console').innerHTML=ui.controls(state,available,myTurn(),seat,mode,seats,fast)
  $('#feed').innerHTML=icon('history')+`<span>${escape(state.log.at(-1))}</span>`
  updateBoard(a?.path)
  if(a && ['roll','launch'].includes(a.kind)){
    $('.die')?.classList.add('spin')
    chime([240,330,440,560])
  }
  if(a?.kind==='end'&&myTurn())chime([523,784])
  if(a?.kind==='mission'||(a?.card && cards[a.card].effect==='mimi')){
    chime([392,494,587,784],.11)
    notify(state.log.at(-1))
  }
  if(state.winner!==null) return victory()
  schedule(a)
}
function schedule(a) {
  clearTimeout(timer)
  if(!state||state.winner!==null||seat!==0||(dialog.open&&mode!=='online'))return
  const cpu=state.players[state.active].bot
  const auto=available.length===1 && available[0].kind==='end'
  if(!cpu&&!auto)return
  const delay=cpu?(fast?320:830):1350
  const interval=smallMotion.matches?0:Math.min(920,(a?.path?.length||0)*185)
  timer=setTimeout(()=>advance(cpu?bot(state):'end'),Math.max(delay,interval))
}
function advance(id) {
  const a=available.find(v=>v.id===id)
  if(!a)return
  state=apply(state,id)
  if(mode==='online')broadcast(a)
  render(a)
}
function choose(id) {
  if(!myTurn() || sent || !available.some(a=>a.id===id))return
  closeModal()
  if(seat===0) return advance(id)
  sent=connection.send(id,revision)
  if(!sent)notify('Conexão interrompida.')
}
function victory() {
  const p=state.players[state.winner]
  chime([392,494,587,784,988,1175],.14)
  modal('won', hero(p.id)[1]+' venceu!',`<div class="victory">${art(p.id)}${art('foguete')}</div>
    <p>Foguete lançado! A célula de Hélio-3 está a bordo. A viagem durou ${Math.ceil(state.turn/state.players.length)} rodadas.</p>
    ${seat===0?button('again','play','Jogar de novo','primary'):'<p>Aguarde o anfitrião para uma revanche.</p>'}
    ${button('home','back','Menu inicial')}`)
}

// A sala só é carregada a pedido. O anfitrião é a única autoridade sobre o dado e as jogadas.
function validate(s) {
  const ints = (a,max) => Array.isArray(a)&&a.every(i=>Number.isInteger(i)&&i>=0&&i<=max)
  const validCards = a=>Array.isArray(a)&&a.length<=24&&a.every(id=>typeof id==='string'&&Object.hasOwn(cards,id))
  if(!Array.isArray(s.players)||s.players.length<2||s.players.length>4||
    !s.players.every(p=>hero(p.id)&&typeof p.bot==='boolean'&&typeof p.pos==='string'&&Object.hasOwn(nodes,p.pos)&&
      ints([p.energy],7)&&ints([p.handSize??0],24)&&ints(p.modules,3)&&validCards(p.hand))||
    !ints([s.active,s.winner??0],s.players.length-1)||!ints([s.dice??0],6)||!ints([s.steps],8)||
    !Number.isSafeInteger(s.turn)||!validCards(s.options)||!ints([s.quartz],2)||
    (seat ? !ints([s.remaining],24) : !validCards(s.deck)||!validCards(s.discard))||
    !Array.isArray(s.log)||!s.log.every(t=>typeof t==='string')||!Array.isArray(s.visited))throw new Error('Estado inválido')
  actions(s)
}
function broadcast(action) {
  const animation = action ? {kind:action.kind,path:action.path} : null
  connection.broadcast(i=>({roster:roster.slice(0,count),seats,state:viewFor(state,i),animation}),++revision)
}
function showRoom() {
  page('lobby',ui.lobby(roster.slice(0,count),seats,seat,seat===0?url():''))
}
function sync(data,next) {
  if(next<=revision)return
  try {
    if(!Array.isArray(data.roster)||data.roster.length<2||data.roster.length>4||
      !data.roster.every(id=>hero(id))||!Array.isArray(data.seats)||!data.seats.includes(seat))throw new Error()
    if(data.state) {
      validate(data.state)
      if(!data.state.players[seat])throw new Error()
    }
    seats=data.seats
    roster=data.roster
    count=roster.length
    revision=next
    if(!data.state){
      if (state) {
        closeModal()
        board?.destroy()
        board=state=null
      }
      return showRoom()
    }
    const last=data.animation
    if(last?.path && (!Array.isArray(last.path)||last.path.length>37||!last.path.every(id=>typeof id==='string'&&Object.hasOwn(nodes,id))))throw new Error()
    const wasPlaying=state && state.winner===null
    state=data.state
    if(!wasPlaying)return play()
    if(['hand','destinations'].includes(popup))closeModal()
    render(last)
  } catch { disconnected('Esta sala usa uma versão incompatível.') }
}
function disconnected(message) {
  home(false)
  notify(message)
}
async function room(code) {
  leave()
  mode='online'
  pending=new AbortController()
  const {signal}=pending
  page('waiting',`<section class="panel"><h2>${code?'Entrando na sala…':'Criando sala…'}</h2><p>Conectando pelo PeerJS</p></section>`)
  try {
    const {host,join}=await import('./rede.js')
    if(signal.aborted)return
    if(code){
      connection=await join(code,{signal,onState:sync,onClose:disconnected,onError:notify})
      seat=connection.seat
    }else{
      connection=await host({capacity:count,signal,onError:notify,onChange(list){
        seats=list
        if(state)for(const i of seats)state.players[i].bot=false
        broadcast()
        if(state)render()
        else showRoom()
      },onAction(i,id,next){
        if(!state||next!==revision||i!==state.active||state.players[i].bot)return
        if(available.some(a=>a.id===id))advance(id)
      }})
      broadcast()
      showRoom()
    }
  } catch(e) {if(!signal.aborted)disconnected(e.message)}
}

async function command(key) {
  const [cmd,arg]=key.split('-')
  switch(cmd){
    case 'home': return home()
    case 'exit':
      if(screen==='waiting'||!connection) return home()
      return modal('exit',seat?'Sair da sala?':'Encerrar a sala?',`<p>${seat?'Você poderá voltar com o mesmo link se sua vaga estiver livre.':'A partida será encerrada para todos.'}</p>${button('home','back','Confirmar saída','primary')}${button('close',null,'Cancelar')}`)
    case 'close':
      closeModal()
      if(screen==='table')schedule()
      return
    case 'sound':
      sound=!sound
      write('lunar.som',sound)
      if(sound) chime([660])
      return header()
    case 'fullscreen':
      try { await (document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()) }
      catch { notify('Tela cheia indisponível neste navegador.') }
      return
    case 'help':return modal('help','Como jogar',ui.help())
    case 'online':
    case 'setup':
      mode=key==='online'?'online':'cpu'
      slot=0
      roster=[...new Set([...roster,...ui.heroes.map(h=>h[0])])]
      return setup()
    case 'mode':mode=arg;return setup()
    case 'count':count=Number(arg);slot=Math.min(slot,count-1);return setup()
    case 'slot':slot=Number(arg);return setup()
    case 'pick':{
      const j=roster.indexOf(arg)
      ;[roster[slot],roster[j]]=[roster[j],roster[slot]]
      return setup()
    }
    case 'continue':return resume()
    case 'start':
      if(mode!=='online'&&read(saveKey))return modal('overwrite','Nova partida?',`<p>A nova partida substituirá a que está salva neste navegador.</p>${button('confirm','play','Iniciar nova partida','primary')}${button('close',null,'Cancelar')}`)
      return start()
    case 'confirm':return start()
    case 'join':return room(inviteCode())
    case 'begin':return begin()
    case 'again':
      if(mode==='online'&&seats.length!==count){
        closeModal()
        board?.destroy()
        board=state=null
        broadcast()
        return showRoom()
      }
      return begin()
    case 'copy':
      try {await navigator.clipboard.writeText(url());notify('Convite copiado!')}
      catch { $('#invite')?.select();notify('Copie o link selecionado.') }
      return
    case 'replace':
      if(mode!=='online'||seat!==0||seats.includes(state.active))return
      state.players[state.active].bot=true
      broadcast()
      return render()
    case 'history':
      return modal('history','Diário de bordo','<ol class="log">'+state.log.slice().reverse().map(t=>'<li>'+escape(t)+'</li>').join('')+'</ol>')
    case 'hand':return modal('hand','Cordéis de '+hero(mine().id)[1],ui.hand(mine(),myTurn()?available:[]))
    case 'destinations':
      return modal('destinations','Escolha seu destino',available.filter(a=>a.kind==='move').map(a=>{
        const n=nodes[a.to]
        const hint={sector:'Energia ou impulso',star:'Comprar Cordel',mission:'Concluir missão',base:'Voltar à Base',energy:'+1 Energia',crater:'−1 Energia'}
        return ui.choice({...a,detail:hint[n.type]})
      }).join(''))
    case 'player':{
      const p=state.players[Number(arg)],h=hero(p.id)
      return modal('player',h[1],`<div class="member">${art(p.id)}<strong>${h[2]}<br>${p.energy} Energias • ${p.handSize??p.hand.length} Cordéis</strong></div><p><strong>${h[3]}</strong> ${h[4]}</p>${ui.goals(p)}`)
    }
    case 'legend':return modal('legend','Guia das casas',ui.legend())
    case 'goals':return modal('goals','Missões de '+hero(mine().id)[1],ui.goals(mine()))
    case 'speed':
      fast=!fast
      write('lunar.rapido',fast)
      return render()
    case 'pause':
      if(state.winner!==null)return victory()
      return modal('pause',mode==='online'?'Sala online':'Partida pausada',`<p>${mode==='online'?'A partida continua com o menu aberto.':'A partida é salva automaticamente neste navegador.'}</p>
      ${button('close','play','Continuar','primary')}${button('help','book','Como jogar')}
      ${mode==='online'&&!seat?button('copy','copy','Copiar convite'):''}
      ${button(mode==='online'?'exit':'home','back',mode==='online'?'Sair da sala':'Menu inicial')}`)
    case 'reset':return board?.reset()
    case 'in':return board?.zoom(1.23)
    case 'out':return board?.zoom(1/1.23)
  }
}
document.addEventListener('click',e=>{
  const b=e.target.closest('button')
  if(!b||b.disabled)return
  if(b.dataset.do!=='sound')chime([520],.038)
  if(b.dataset.action)choose(b.dataset.action)
  else if(b.dataset.do)command(b.dataset.do)
})
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&!dialog.open&&screen==='table')command('pause')
})
window.addEventListener('beforeunload',e=>{
  if(connection?.code&&seats.length>1&&state?.winner==null){e.preventDefault();e.returnValue=true}
})
window.addEventListener('hashchange',()=>{ if(!connection&&!state)home(false) })
home(false)

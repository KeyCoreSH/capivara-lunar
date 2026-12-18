import {personagens, setores, pecas, grupo, regras, interpretar} from './jogo.js'
const $ = selector => document.querySelector(selector)
const all = selector => [...document.querySelectorAll(selector)]
const paths = {
  play:'M6 4L20 12L6 20Z',
  menu:'M3 6h18M3 12h18M3 18h18', x:'M5 5l14 14M19 5L5 19',
  dice:'M7 3h10q4 0 4 4v10q0 4-4 4H7q-4 0-4-4V7q0-4 4-4M7.5 7.5h.2m8.8 0h.2M12 12h.2M7.5 16.5h.2m8.8 0h.2',
  users:'M15 21v-2a5 5 0 0 0-5-5H7a5 5 0 0 0-5 5v2M9 3a4 4 0 1 0 .01 8A4 4 0 0 0 9 3M16 4a3.5 3.5 0 0 1 0 7M18 14q4 1 4 6',
  clock:'M12 2a10 10 0 1 0 .01 20A10 10 0 0 0 12 2M12 6v6l4 2',
  download:'M12 3v12m-5-5 5 5 5-5M3 15v3q0 3 3 3h12q3 0 3-3v-3',
  book:'M12 6Q8 3 2 5v14q6-2 10 1 4-3 10-1V5q-6-2-10 1v14',
  cube:'M12 1 2 6.5v11L12 23l10-5.5v-11L12 1ZM2.6 7 12 12l9.4-5M12 12v11M7 4l10 5.2',
  stars:'M10 4 Q9 12 2 13Q9 14 10 22Q11 14 18 13Q11 12 10 4ZM19 2v6m-3-3h6',
  orbit:'M12 4a8 8 0 1 0 .01 16A8 8 0 0 0 12 4M5 12C-8 26 28 9 22 6Q21 5 18 6',
  expand:'M9 3H3v6M15 3h6v6M3 15v6h6M15 21h6v-6',
  printer:'M6 8V3h12v5M6 17H3V9q0-1 2-1h14q2 0 2 1v8h-3M6 14h12v7H6zM17 11h1',
  ext:'M5 19 19 5M6 5h13v13', right:'M9 5l7 7-7 7',left:'M15 5l-7 7 7 7',arrow:'M3 12h18m-7-7 7 7-7 7'
}
function icon(k){
  return '<svg aria-hidden="true" class="icon" viewBox="0 0 24 24"><path d="'+paths[k]+'"/></svg>'
}
all('[data-i]').forEach(el=>el.outerHTML=icon(el.dataset.i))
function menu(open){
  $('#hamb').setAttribute('aria-expanded',open)
  $('#hamb').setAttribute('aria-label',open?'Fechar menu':'Abrir menu')
  $('#hamb').innerHTML=icon(open?'x':'menu')
  $('nav').classList.toggle('open',open)
}
$('#hamb').onclick=()=>menu(!$('nav').classList.contains('open'))
document.addEventListener('keydown',e=>{if(e.key==='Escape')menu(false)})
document.addEventListener('click',e=>{if(!e.composedPath().includes($('#hamb')) && $('nav').classList.contains('open'))menu(false)})
const links = all('nav a[href^="#"]')
function local(){
  const atual=links.filter(el=>$(el.hash).getBoundingClientRect().top<innerHeight*.37).at(-1)
  links.forEach(el=>el===atual?el.setAttribute('aria-current','location'):el.removeAttribute('aria-current'))
}
addEventListener('scroll',local,{passive:true})
local()
function tripulacao(g){
  $('#elenco').dataset.lista=g
  all('[data-grupo]').forEach(b=>b.setAttribute('aria-pressed',Number(b.dataset.grupo)===g))
  $('#elenco').innerHTML=personagens.map(([id,nome,especie,,,tinta,fundo],i)=>grupo(i)!==g?'':`
    <button class="card" style="--tint:${tinta};--deep:${fundo}" data-modelo="${id}" aria-label="Ver ${nome} em 3D">
      <span class="cube">${icon('cube')}</span>
      <img src="arte/${id}.webp" alt="" width="320" height="320" style="height:auto">
      <span class="about">${icon('arrow')}<strong>${nome}</strong><small>${especie}</small></span>
    </button>`).join('')
}
tripulacao(0)
all('[data-grupo]').forEach(b=>b.onclick=()=>tripulacao(+b.dataset.grupo))
$('#setores').innerHTML=setores.map(([,nome,modulo,guia,tinta],i)=>`<div class="sector"><span style="--tint:${tinta}">0${i+1}</span><p><b>${nome}</b>${modulo} · ${guia}</p></div>`).join('')
const secao=(nome,corpo,i)=>`<details><summary>${i!=null?'<b>0'+(i+1)+'</b>':''}${nome}</summary>${corpo}</details>`
$('#manual').innerHTML=regras.map(([titulo,paragrafos],i)=>secao(titulo,'<div class="reading">'+paragrafos.map(p=>'<p>'+p+'</p>').join('')+'</div>',i)).join('')
$('#manual details').open=true
const botoes=(url,nome,estilo='')=>`<a download class="${estilo}" href="${url}">${icon('download')}${nome}</a>`
const ver=id=>`<button data-modelo="${id}">${icon('cube')}Ver 3D</button>`
const arquivo=(label,sub,tools)=>`<div class="file"><div>${label}<small>${sub}</small></div><div class="tools">${tools}</div></div>`
const base=id=>'modelos/'+(personagens.some(p=>p[0]===id)?'personagens/':'pecas/')+id
const stl=(id,estilo)=>botoes(base(id)+'.stl','STL',estilo)
const glb=(id,estilo)=>botoes(base(id)+'.glb','GLB',estilo)
const impressos=[
 ['regras','Manual de regras','Objetivo, preparação, turnos e lançamento'],
 ['tabuleiro','Tabuleiro para montar','4 folhas A4 • escala 100%'],
 ['tabuleiro-inteiro','Tabuleiro para gráfica','Página única de 348 × 348 mm'],
 ['cartas','32 cartas','4 folhas A4 de frentes e 4 de versos opcionais'],
 ['fichas','Peões, fichas e foguetes','1 folha A4 • inclui conversão para dado comum'],
 ['montagem','Montagem e impressão 3D','Quantidades, materiais e encaixes']
]
const zip=id=>'arquivos/'+id+'.zip'
function linksModelo(id,estilo=false){
  const agrupado=['tabuleiro','foguete'].includes(id)
  return botoes(agrupado?zip(id):base(id)+'.stl',agrupado?'STLs · ZIP':'STL',estilo?'btn primary':'') + glb(id,estilo?'btn glass':'')
}
const kit = ([id,nome,tipo])=>arquivo(nome,tipo,ver(id)+linksModelo(id))
const trilha=(id,nome,qt=1)=>arquivo(nome,qt+' ×',stl(id))
$('#objetos').innerHTML=pecas.slice(1,5).map(([id,nome])=>`<button data-modelo="${id}" aria-label="Examinar ${nome} em 3D"><img src="arte/${id}.webp" alt="" loading="lazy"><b>${nome}</b>${icon('cube')}</button>`).join('')
const mesas=[
 ['peoes','Peões jogáveis'],['aliados','Aliados'],['npcs','NPCs'],['base-central','Base Central'],
 ...setores.map(([id,nome])=>[id,nome]),['marcos','Quatro marcos'],['foguetes','Quatro foguetes'],['energias','30 fichas de Energia'],['dado','Dado lunar'],['celula','Célula de Hélio-3']
]
$('#catalogo').innerHTML=[
 secao('Manuais e impressos',impressos.map(([id,t,sub])=>arquivo(t,sub,botoes('imprimir/'+id+'.pdf','PDF'))).join('')),
 secao('Mesas de impressão • 3MF',arquivo('Todas as 13 mesas','Inclui a mesa 01 com suportes para A2L e uma cópia universal',botoes(zip('mesas'),'ZIP'))+mesas.map(([id,nome],i)=>{
    const n=String(i+1).padStart(2,'0')
    if(id==='peoes') return arquivo('Mesa 01 · Peões com suportes','Bambu Studio · A2L · Bico de 0,4 mm · PETG',botoes('mesas/01-peoes.3mf','Projeto 3MF'))+
      arquivo('Mesa 01 · Peões universais','Só geometria · Configure os suportes no seu fatiador',botoes('universal/01-peoes.3mf','3MF'))
    return arquivo('Mesa '+n+' · '+nome,'',botoes('mesas/'+n+'-'+id+'.3mf','3MF'))
 }).join('')),
 secao('Personagens • 12 miniaturas',arquivo('Coleção completa','12 arquivos STL e 12 GLB',botoes(zip('personagens'),'ZIP'))+personagens.map(kit).join('')),
 secao('Foguete, dado, célula e Energia',pecas.slice(1,5).map(kit).join('')+['1-base','2-propulsor','3-cabine','4-ogiva'].map((id,i)=>trilha('foguete-'+id,'Módulo '+(i+1)+' • '+setores[i][2]+' por jogador')).join('')),
 secao('Tabuleiro modular e marcos',kit(pecas[0])+trilha('base-central','Base Central')+trilha('estrela','Estrela',4)+setores.map(([id,nome],i)=>kit(pecas[i+5])+['orbita','trilha-a','trilha-b','missao'].map((prefix,j)=>trilha(prefix+'-'+id,nome+' • '+['Órbita','Trilha A','Trilha B','Missão'][j])).join('')).join(''))
].join('')
$('#catalogo details').open=true
for(const a of all('.bundles a')) fetch(a.href,{method:'HEAD'}).then(r=>{
  const size = Number(r.headers.get('content-length'))
  if (r.ok && size) a.querySelector('small').textContent = 'ZIP · '+(size/1048576).toLocaleString('pt-BR',{maximumFractionDigits:1})+' MB'
}).catch(()=>{})
const modal=$('#modelo')
let controller
async function exibir(id){
  controller?.abort()
  controller=new AbortController()
  const {signal}=controller
  const conjunto=personagens.some(p=>p[0]===id)?personagens:pecas
  const i=conjunto.findIndex(p=>p[0]===id)
  const [,nome,tipo,papel,texto,,cor]=conjunto[i]
  const poster=$('#stage img')
  poster.hidden=false
  poster.style.display='block'
  poster.src='arte/'+id+'.webp'
  poster.alt='Prévia de '+nome
  $('#stage').style.setProperty('--deep',cor||'#33508b')
  $('#tip').textContent='Abrindo modelo 3D…'
  $('#info').innerHTML=`<p class="kicker">${tipo}</p><h2 id="model-title">${nome}</h2><h4>${papel}</h4><p>${texto}</p><div class="actions">${linksModelo(id,true)}</div>`
  if(conjunto===personagens && i<4){
    $('#info .actions').insertAdjacentHTML('afterend','<p class="note">Os quatro peões com suportes em árvore · A2L, PETG e bico de 0,4 mm</p>'+botoes('mesas/01-peoes.3mf','Projeto 3MF da A2L','btn glass projeto'))
  }
  for(const [s,d] of [['.next',1],['.prev',-1]]) $(s).onclick=()=>exibir(conjunto[(i+d+conjunto.length)%conjunto.length][0])
  if(!modal.open)modal.showModal()
  modal.scrollTop=0
  try{
    const {abrir}=await import('./lib/visualizador.js')
    if(signal.aborted)return
    await abrir(base(id)+'.glb',$('#webgl'),nome,signal)
    if(signal.aborted)return
    poster.style.display='none'
    $('#tip').textContent='Arraste para girar • Use o zoom para aproximar'
  }catch(e){
    if(!signal.aborted)$('#tip').textContent='Prévia estática • Baixe o GLB para ver em 3D'
  }
}
document.addEventListener('click',e=>{
  const b=e.target.closest('[data-modelo]')
  if(b)exibir(b.dataset.modelo)
})
modal.onclose=()=>controller?.abort()
all('dialog').forEach(d=>{
 d.querySelector('.close').onclick=()=>d.close()
 d.onclick=e=>{if(e.target===d){const b=d.getBoundingClientRect();if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)d.close()}}
})
let final=false
const face=$('#face'),result=$('#result')
function reiniciar(){
 face.innerHTML=icon('dice')
 result.textContent=final?'Tenha 4 módulos e 5 Energias na Base. O dado ignora raio e estrela.':'Role para descobrir quantas casas andar ou se ganhou Energia ou Cordel.'
}
$('[data-dice]').onclick=()=>{reiniciar();$('#rolagem').showModal()}
all('[data-final]').forEach(b=>b.onclick=()=>{
 final=!!Number(b.dataset.final)
 all('[data-final]').forEach(el=>el.setAttribute('aria-pressed',b===el))
 reiniciar()
})
$('#rolar').onclick=()=>{
 const n=Math.floor(Math.random()*(final?4:6))+1
 face.textContent=['1','2','3','4','ϟ','★'][n-1]
 result.textContent=interpretar(n,final)
 if(!matchMedia('(prefers-reduced-motion:reduce)').matches)face.animate([{transform:'rotate(-20deg) scale(.8)'},{transform:'rotate(14deg)'},{transform:'rotate(0)'}],{duration:310})
}

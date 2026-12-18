import { test } from 'node:test'
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { existsSync, readFileSync } from 'node:fs'
import { actions, apply, bot, create } from '../../site/jogar/motor.js'
import { viewFor } from '../../site/jogar/visao.js'
import { heroes, title, hand, setup, choice } from '../../site/jogar/interface.js'

test('a mesa tem URL própria e arquivos estáticos completos',()=>{
  assert.match(readFileSync('site/index.html','utf8'),/href="jogar\/"/)
  const html=readFileSync('site/jogar/index.html','utf8')
  for(const [,path] of html.matchAll(/(?:src|href)="([^"]+)"/g)){
    assert.ok(existsSync('site/jogar/'+path),path)
  }
  for(const id of ['motor','partida','visao','interface','mapa','cena','rede']){
    execFileSync(process.execPath,['--check','site/jogar/'+id+'.js'])
  }
  assert.ok(existsSync('site/jogar/mapa.css'))
  assert.ok(existsSync('site/jogar/peerjs-LICENSE.txt'))
  assert.match(title(true,false),/Continuar/)
  assert.match(title(false,true),/Entrar na sala/)
  for (const mode of ['cpu','local','online']){
    const lobby=setup(mode,4,heroes.map(h=>h[0]),0)
    for(const [id] of heroes)assert.match(lobby,new RegExp('pick-'+id))
  }
})

test('convidados veem só suas cartas e têm as mesmas opções legais do anfitrião',()=>{
  const players=heroes.map(([id])=>({id,bot:false}))
  let seenDraw=false, seenCard=false
  for(let n=2;n<=4;n++){
    let s=create(players.slice(0,n),n)
    for(let i=0;i<1000&&s.winner===null;i++){
      const guest=JSON.parse(JSON.stringify(viewFor(s,s.active)))
      const available=actions(guest)
      assert.deepEqual(available,actions(s))
      for(const a of available){
        const html=a.kind==='card'?hand(guest.players[s.active],available):choice(a)
        assert.ok(html.includes('data-action="'+a.id+'"'))
        if(a.kind==='card')seenCard=true
        if(a.kind==='draw')seenDraw=true
      }
      const other=viewFor(s,(s.active+1)%n)
      assert.deepEqual(other.players[s.active].hand,[])
      assert.equal(other.players[s.active].handSize,s.players[s.active].hand.length)
      assert.deepEqual(other.options,[])
      for(const key of ['seed','deck','discard'])assert.ok(!(key in other))
      s=apply(s,bot(s))
    }
    assert.equal(s.phase,'won')
  }
  assert.ok(seenDraw&&seenCard)
})

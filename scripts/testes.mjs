import test from 'node:test'
import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import { personagens, pecas, setores, grupo, regras, interpretar } from '../site/jogo.js'
import { execFileSync } from 'node:child_process'
test('JavaScript do catálogo e do visualizador',()=>{
  for (const file of ['site/app.js','site/lib/visualizador.js']) execFileSync(process.execPath,['--check',file])
})
test('quatro peões, três aliados, cinco NPCs e nove modelos de peças',()=>{
  assert.deepEqual([0,1,2].map(g=>personagens.filter((_,i)=>grupo(i)===g).length),[4,3,5])
  assert.equal(pecas.length,9)
  assert.equal(new Set([...personagens,...pecas].map(p=>p[0])).size,21)
  for (const [id] of [...personagens,...pecas]){
    const dir=personagens.some(p=>p[0]===id)?'personagens':'pecas'
    assert.ok(existsSync('site/modelos/'+dir+'/'+id+'.glb'),id)
    assert.ok(existsSync('site/arte/'+id+'.webp'),id)
    if(!['tabuleiro','foguete'].includes(id))assert.ok(existsSync('site/modelos/'+dir+'/'+id+'.stl'),id)
  }
})
test('quatro trilhas, cada uma com duas partes, órbita, missão e marco',()=>{
  assert.equal(setores.length,4)
  for (const [id] of setores)for(const prefix of ['trilha-a','trilha-b','orbita','missao','marco'])
    assert.ok(existsSync('site/modelos/pecas/'+prefix+'-'+id+'.stl'))
  assert.equal(regras.length,7)
})
test('dado lunar e teste de lançamento',()=>{
  for(let n=1;n<=4;n++) assert.match(interpretar(n,false),new RegExp('Avance '+n+' casa'))
  assert.match(interpretar(5,false),/2 Energias e role/)
  assert.match(interpretar(6,false),/1 Cordel/)
  assert.match(interpretar(4,true),/autorizado/)
  assert.match(interpretar(3,true),/2 Energias/)
  assert.match(interpretar(2,true),/Gustavo/)
  assert.match(interpretar(1,true),/próximo turno/)
})
test('arquivos estáticos do HTML',()=>{
  const html=readFileSync('site/index.html','utf8')
  for (const [,ref] of html.matchAll(/(?:href|src)="([^"]+)"/g)){
    if(ref.startsWith('#'))assert.ok(html.includes('id="'+ref.slice(1)+'"'),ref)
    else if(!ref.startsWith('https:'))assert.ok(existsSync('site/'+ref),ref)
  }
})

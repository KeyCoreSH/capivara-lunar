// Coordenadas do mapa no plano XZ. Y mede a altura sobre a superfície lunar.
// A câmera ortográfica conserva a escala de todas as casas nas duas bordas.
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'

const TAU = Math.PI * 2
const sector = [
  ['estufa','Estufa','#6fe68d','#145637'],
  ['mineracao','Mineração','#50e9f1','#065473'],
  ['cristais','Cristais','#c99aff','#592595'],
  ['observatorio','Observatório','#ffb854','#78320e']
]
const tint = {heloisa:'#bc93ff',gustavo:'#ff904f',luna:'#5ce9dc',ricardo:'#89caff'}
const types = {
  star:['#293d85','#ffd04d'], power:['#ffe79b','#bc5700'], crater:['#5e6c94','#23304b']
}
const R = 7.7
// O visor inclina o tabuleiro em torno de X. Projeção ortográfica de Z e Y na tela.
const zToScreen=24/Math.hypot(24,19), yToScreen=19/Math.hypot(24,19)
const screenY=({y,z})=>z*zToScreen-y*yToScreen
const halfHeight=6.595, elevation=-.46
const clamp = (a,min,max) => Math.min(max,Math.max(min,a))
const mix = (x,y,t) => x + (y-x)*t
const smooth = t => t*t*(3-2*t)
const polar = (r,a) => [r*Math.sin(a),-r*Math.cos(a)]
function makeMap(){
  const nodes = new Map(), trails = []
  function put(id,[x,z],s,type='sector',r=.55){
    const node = {id,x,z,s,type,r,y:type==='base' ? .42:type==='mission' ? .39:.25}
    nodes.set(id,node)
    return node
  }
  const base = put('base',[0,0],null,'base',1.85)
  const stars = sector.map((_,i)=>put('s'+i,polar(2.84,i*TAU/4),i,'star',.61))
  sector.forEach((_,i)=>{
    const angle = i * TAU/4
    const turn = (x,z)=>[x*Math.cos(angle)-z*Math.sin(angle),z*Math.cos(angle)+x*Math.sin(angle)]
    const branch = [[.69,-4.20,'sector'],[1.44,-5.30,'power'],[.12,-5.81,'crater'],
      [-1.20,-5.75,'sector'],[-3.45,-5.21,'mission']].map(([x,z,type],j)=>
      put('s'+i+'-'+(j+1),turn(x,z),i,type,j===4?1.24:.567))
    const orbit = [1,2,3].map(j=>put('o'+i+'-'+j,
      polar(j===2?3.44:3.21,angle+j*TAU/16), j===1?i:(i+1)%4, j===2?'power':'sector',.502))
    trails.push([i,[base,stars[i],...branch]], [null,[stars[i],...orbit,stars[(i+1)%4]]])
  })
  return {nodes,trails}
}
const {nodes,trails}=makeMap()
const missions=sector.map((_,i)=>nodes.get('s'+i+'-5'))

function circle(c,x,y,r,fill){
  c.fillStyle=fill
  c.beginPath()
  c.arc(x,y,r,0,TAU)
  c.fill()
}
function gradient(g,...stops){
  stops.forEach((s,i)=>g.addColorStop(i/(stops.length-1),s))
  return g
}
function canvasMap(w,h,paint){
  const el=document.createElement('canvas')
  el.width=w; el.height=h
  paint(el.getContext('2d'),w,h)
  const map = new T.CanvasTexture(el)
  map.colorSpace=T.SRGBColorSpace
  map.anisotropy=4
  return map
}
function shadow(c,x,z,r,opacity=.42){
  c.save()
  c.globalAlpha=opacity
  circle(c,x,z,r,gradient(c.createRadialGradient(x,z,0,x,z,r),'#101849','#142556','#19214f9c','#17255500'))
  c.restore()
}
function drawTerrain(c,w){
  // Crateras e sombras são geradas só uma vez, inclusive ao usar o zoom.
  let seed=337
  function random(){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}
  c.translate(w/2,w/2)
  c.scale(w/(2*R),w/(2*R))
  c.fillStyle=gradient(c.createRadialGradient(-2.6,-4.9,1,-2,-2,12),'#e1e7ff','#c8d3ee','#afbfdf','#869cc5')
  c.fillRect(-R,-R,2*R,2*R)
  // Áreas de solo e grãos, distribuídos de maneira reproduzível.
  for(let j=0;j<1300;j++){
    const x=16*random()-8,z=16*random()-8,r=.02+random()**4*.9
    c.globalAlpha=.02+random()*.05
    circle(c,x,z,r,random()>.43?'#5165a1':'#fff')
  }
  c.globalAlpha=1
  // Os impactos maiores ficam entre os caminhos, não embaixo das casas.
  const impacts=[]
  for(let j=0;j<700;j++){
    const x=16*random()-8,z=16*random()-8,r=.045+random()**4*(j<90 ? .83:.26)
    if(Math.hypot(x,z)+r>7.35 || impacts.some(([u,v,k])=>Math.hypot(x-u,z-v)<r+k+.12))continue
    if([...nodes.values()].some(n=>Math.hypot(x-n.x,z-n.z)<r+n.r+.11))continue
    impacts.push([x,z,r])
    const light=gradient(c.createLinearGradient(x-r*.42,z-r,x+r*.42,z+r),'#687dad','#a5b3d5','#e0e8ff')
    const dark=gradient(c.createLinearGradient(x-r*.5,z-r,x+r*.5,z+r),'#526694','#97a9d3','#cad6ec')
    c.globalAlpha=.74
    circle(c,x,z,r,light)
    circle(c,x,z-r*.04,r*.84,dark)
    circle(c,x+r*.06,z+r*.11,r*.67,'#9aacd040')
  }
  c.globalAlpha=1
  for(let j=0;j<6800;j++)circle(c,16*random()-8,16*random()-8,.006+random()*.024,random()>.45?'#2c38652b':'#f8ffff45')
  for(const [s,path] of trails){
    const rail=s==null?'#9eb0d2':sector[s][2]
    const curve=new T.CatmullRomCurve3(path.map(n=>new T.Vector3(n.x,0,n.z)))
    const pts=curve.getPoints(80)
    c.lineCap='round'
    c.lineJoin='round'
    for(const [stroke,width,dy] of [
      ['#22396455',.78,.09],['#485e92',.69,.04],['#475985',.68,0],['#f2fbff',.59,0],[rail,.445,0],['#ffffff99',.17,0]
    ]){
      c.strokeStyle=stroke
      c.lineWidth=width
      c.beginPath()
      for(const p of pts)c.lineTo(p.x,p.z+dy)
      c.stroke()
    }
  }
  for(const n of nodes.values()){
    shadow(c,n.x+n.r*.19,n.z+n.r*.2,n.r*1.47,.69)
    shadow(c,n.x,n.z,n.r*1.37,.83)
  }
}
function polygon(c,vertices,fill){
  c.fillStyle=fill;c.beginPath()
  for(const [x,y] of vertices)c.lineTo(x,y)
  c.closePath();c.fill()
}
function iconMap(n){
  const [bg,fg] = types[n.type] || sector[n.s].slice(2)
  return canvasMap(192,192,c=>{
    c.translate(96,96)
    c.scale(96,96)
    c.fillStyle=bg;c.fillRect(-1,-1,2,2)
    circle(c,0,0,1,gradient(c.createLinearGradient(-.1,-1,0,1),'#ffffff67','#ffffff0a','#00021319'))
    c.strokeStyle='#ffffff75';c.lineWidth=.03
    c.beginPath();c.arc(0,0,.92,0,TAU);c.stroke()
    c.lineCap='round';c.lineJoin='round'
    c.strokeStyle=c.fillStyle=fg
    if(n.type==='star'){
      const star=Array.from({length:10},(_,i)=>polar(i%2===0 ? .82:.40,TAU*i/10))
      polygon(c,star,fg);c.lineWidth=.04;c.strokeStyle='#ffe89a';c.stroke()
    }else if(n.type==='power'){
      const shape=[[-.08,-.74],[.45,-.74],[.10,-.14],[.52,-.14],[-.31,.76],[-.12,.13],[-.47,.13]]
      polygon(c,shape,fg);c.lineWidth=.08;c.stroke()
    }else if(n.type==='crater'){
      circle(c,0,0,.72,'#bad2eb')
      circle(c,-.22,-.14,.284,fg); circle(c,.28,.26,.185,fg);circle(c,.315,-.28,.119,fg)
    }else if(n.s===0){
      c.lineWidth=.13
      c.beginPath();c.moveTo(0,.58);c.lineTo(0,0);c.stroke()
      for(const [sign,h] of [[1,.72],[-1,.53]]){
        c.beginPath();c.moveTo(0,.14)
        c.quadraticCurveTo(-.08*sign,-h*.83,.69*sign,-h*.86)
        c.quadraticCurveTo(.67*sign,.13,0,.14);c.fill()
      }
    }else if(n.s===1){
      for(let i=0;i<8;i++){
        c.rotate(TAU/8);c.fillRect(-.123,.46,.246,.253)
      }
      circle(c,0,0,.55,fg);circle(c,0,0,.23,bg)
    }else if(n.s===2){
      polygon(c,[[0,-.77],[.32,-.24],[.32,.24],[0,.77],[-.32,.24],[-.32,-.24]],fg)
      for(const sign of [1,-1])polygon(c,[[sign*.39,-.41],[sign*.66,-.22],[sign*.66,.22],[sign*.39,.41]],fg)
    }else{
      c.rotate(-.55)
      circle(c,0,0,.505,fg)
      c.lineWidth=.10;c.beginPath();c.ellipse(0,0,.77,.22,0,0,TAU);c.stroke()
      c.strokeStyle=bg;c.beginPath();c.moveTo(-.5,.115);c.quadraticCurveTo(0,.2,.5,.115);c.stroke()
    }
  })
}
function landingMap(){
  return canvasMap(512,512,c=>{
    c.translate(256,256)
    c.scale(256,256)
    c.fillStyle=gradient(c.createRadialGradient(-.5,-.4,.2,0,0,1),'#395a94','#263665','#111b45')
    c.fillRect(-1,-1,2,2)
    c.strokeStyle='#567298';c.lineWidth=.01
    for(let i=-1;i<=1;i+=.22){
      c.beginPath();c.moveTo(i,-1);c.lineTo(i,1);c.moveTo(-1,i);c.lineTo(1,i);c.stroke()
    }
    for(const k of [.66,.88,.95]){
      c.lineWidth=.015
      c.strokeStyle=k===.88?'#d6e8ff':'#62dfff'
      c.setLineDash(k===.88?[.10,.04]:[])
      c.beginPath();c.arc(0,0,k,0,TAU);c.stroke()
    }
    circle(c,0,0,.44,'#172757')
    circle(c,-.02,-.02,.35,'#ffda72')
    circle(c,.1,-.09,.3,'#172757')
    polygon(c,Array.from({length:10},(_,i)=>{
      let [x,y]=polar(i%2===0 ? .155:.078,TAU*i/10)
      return [x+.13,y-.08]
    }),'#ffdb79')
  })
}
function labelMap(text,tone,done){
  return canvasMap(576,132,c=>{
    c.scale(1.5,1.5)
    c.lineWidth=6
    c.fillStyle='#0b1739'
    c.strokeStyle=done?'#fbd877':tone
    c.beginPath();c.roundRect(4,4,376,80,40);c.fill();c.stroke()
    if(done){
      circle(c,44,44,24,'#ffdb62')
      c.strokeStyle='#14304a';c.lineWidth=7;c.lineCap='round';c.lineJoin='round'
      c.beginPath();c.moveTo(32,45);c.lineTo(41,54);c.lineTo(57,35);c.stroke()
    }
    c.fillStyle=done?'#fcdd7a':'#fff'
    c.font='900 49px Nunito, sans-serif'
    c.textAlign='center'
    c.textBaseline='middle'
    c.fillText(text,done?213:192,47,done?280:344)
  })
}

// Mesclas por material reduzem a quantidade de chamadas à GPU.
function metalBatch(scene){
  const meshes=[]
  function add(geometry,color,x,y,z){
    geometry.translate(x,y,z)
    const hue = new T.Color(color)
    const attr = new Float32Array(3*geometry.attributes.position.count)
    for(let i=0;i<attr.length;i+=3)hue.toArray(attr,i)
    geometry.setAttribute('color',new T.BufferAttribute(attr,3))
    meshes.push(geometry)
  }
  function band(x,z,y,r,h,color,top=r,parts=56,start=0,arc=TAU){
    add(new T.CylinderGeometry(top,r,h,parts,1,false,start,arc),color,x,y+h/2,z)
  }
  function hoop(x,z,y,r,t,color,parts=72){
    add(new T.TorusGeometry(r,t,7,parts).rotateX(Math.PI/2),color,x,y,z)
  }
  function build(){
    const geom = mergeGeometries(meshes)
    meshes.forEach(m=>m.dispose())
    scene.add(new T.Mesh(geom,new T.MeshPhongMaterial({vertexColors:true,shininess:32,specular:0x30313a})))
  }
  return {add,band,hoop,build}
}

function planeMap(scene,map,x,y,z,r){
  const disk = new T.Mesh(new T.PlaneGeometry(2*r,2*r),
    new T.MeshBasicMaterial({map,transparent:true,depthWrite:false}))
  disk.rotation.x=-Math.PI/2
  disk.position.set(x,y,z)
  scene.add(disk)
  return disk
}
function face(scene,map,x,y,z,r){
  const disk=new T.Mesh(new T.CircleGeometry(r,64),new T.MeshBasicMaterial({map}))
  disk.rotation.x=-Math.PI/2
  disk.position.set(x,y,z)
  scene.add(disk)
  return disk
}

function landscape(scene){
  const {add,band,hoop,build}=metalBatch(scene)
  // Aros, casco e luzes de posição.
  band(0,0,-1.19,R-.18,.34,'#222649',R+.01,144)
  band(0,0,-.85,R+.01,.53,'#3b4475',R+.07,144)
  hoop(0,0,-.92,R-.01,.05,'#68caff',144)
  hoop(0,0,-1.04,R-.075,.055,'#59659b',144)
  band(0,0,-.33,R+.07,.22,'#8293b5',R+.09,144)
  band(0,0,-.13,R+.08,.12,'#dbe8ff',R,144)
  hoop(0,0,-.4,R+.028,.055,'#86ecff',144)
  hoop(0,0,-.16,R+.078,.046,'#f1f5ff',144)
  hoop(0,0,-.54,R+.027,.05,'#6674a4',144)
  hoop(0,0,-.008,R-.11,.033,'#6c81a8',144)
  const faces=new Map()
  const terrain=face(scene,canvasMap(2048,2048,drawTerrain),0,0,0,R)
  for(let i=0;i<48;i++){
    const a=i*TAU/48
    const [x,z]=polar(R-.34,a)
    band(x,z,.001,.091,.035,'#5a7498',.082,12)
    band(x,z,.036,.052,.016,i%3?'#c7e9fd':'#ffc054',.052,12)
    if(i%3===0){
      const plate=new T.BoxGeometry(.87,.28,.18).rotateY(-a)
      const [u,v]=polar(R+.036,a)
      add(plate,'#162146',u,-.70,v)
      const light=new T.BoxGeometry(.63,.116,.253).rotateY(-a)
      add(light,i%2?'#8cffed':'#ffdd65',u,-.70,v)
    }
  }
  const maps = new Map()
  for(const n of nodes.values()){
    const {x,z,r,y,type,s}=n
    const fill = types[type]?.[0] || sector[s??0][2]
    if(type==='base' || type==='mission'){
      const hub=type==='base'
      const color=hub?'#ffcd56':fill
      band(x,z,0,r,.19,'#293658',r*.99)
      band(x,z,.19,r*.99,.115,'#8096bb',r*.94)
      band(x,z,.305,r*.94,y-.306,hub?'#324474':'#141c42',r*.94)
      hoop(x,z,.21,r*.99,.05,color)
      hoop(x,z,y-.018,r*.946,.05,hub?'#e9fbff':color)
      if(hub)face(scene,landingMap(),x,y,z,r*.925)
      else band(x,z,y-.015,r*.885,.012,fill)
      for(let j=0;j<8;j++){
        const [dx,dz]=polar(r*.972,j*TAU/8)
        band(x+dx,z+dz,.22,.091,.151,'#546388',.091,9)
        band(x+dx,z+dz,.371,.061,.036,'#e6f6ff',.061,9)
      }
    }else{
      band(x,z,0,r,.115,'#2f3e6a',r,36)
      band(x,z,.115,r,.105,fill,r*.98,36)
      hoop(x,z,.2,r*.949,.037,type==='star'?'#ffbf4f':'#fff6dd',40)
      band(x,z,.201,r*.929,.047,'#f8fbff',r*.897,36)
      const k = type==='sector'?s:type
      if(!maps.has(k))maps.set(k,iconMap(n))
      faces.set(n.id,face(scene,maps.get(k),x,y,z,r*.889))
    }
  }
  // Pedrinhas de regolito em torno das crateras.
  let seed = 8192
  const rand=()=>{seed=seed*16807%2147483647;return seed/2147483647}
  for(let i=0;i<100;i++){
    const [x,z]=polar(3.85+rand()*3.34,rand()*TAU)
    if([...nodes.values()].some(n=>Math.hypot(n.x-x,n.z-z)<n.r+.52))continue
    const r=.052+rand()**3*.21
    const stone=new T.DodecahedronGeometry(r,0)
    stone.setIndex([...Array(stone.attributes.position.count).keys()])
    stone.rotateX(rand()*TAU).rotateY(rand()*TAU).scale(1,.78,.83)
    add(stone,rand()>.5?'#91a1c1':'#c4d0e9',x,.018,z)
  }
  build()
  return {terrain,faces}
}

function disposeTree(root){
  const resources=new Set()
  root.traverse(obj=>{
    if(obj.geometry)resources.add(obj.geometry)
    if(obj.material){
      resources.add(obj.material)
      if(obj.material.map)resources.add(obj.material.map)
    }
  })
  for(const resource of resources)resource.dispose()
}
function sprite(scene,map,width,height){
  const label=new T.Sprite(new T.SpriteMaterial({map,depthTest:false,depthWrite:false}))
  label.scale.set(width,height,1)
  label.renderOrder=10
  scene.add(label)
  return label
}
function highlight(scene,color,r,thickness){
  const ring=new T.Mesh(new T.RingGeometry(r-thickness,r,64),new T.MeshBasicMaterial({
    color,transparent:true,depthWrite:false
  }))
  ring.rotation.x=-Math.PI/2
  ring.renderOrder=4
  scene.add(ring)
  return ring
}
function playerSpot(node,count,order,active){
  const base=node.type==='base',station=node.type==='mission'
  const row=count>2
  const width=base ? 1.31 : .97
  const centered=count===1 || (count===3 && order===2)
  const spacing=base ? .716 : station ? .48 : .34
  const dx=centered ? 0 : (order%2 ? 1 : -1)*spacing
  const offset=base ? (row ? .46 : .67) : station ? (row ? .15 : .59) : .298
  const dz=offset + (row ? (order>=2 ? 1 : -1)*(base ? .72 : .429) : 0)
  const size=count===1 ? 1 : base ? (row ? .77 : .94) : row ? .54 : .72
  const scale=width*size*(active ? 1.07 : .958)
  return {x:node.x+dx,y:node.y,z:node.z+dz,scale}
}
function interpolate(a,b,t){
  return {x:mix(a.x,b.x,t),y:mix(a.y,b.y,t),z:mix(a.z,b.z,t),scale:mix(a.scale,b.scale,t)}
}
export function createBoard(container,{onSelect,onInspect}){
  // O jogo troca para o mapa 2D se o contexto WebGL não estiver disponível.
  const renderer=new T.WebGLRenderer({alpha:true,antialias:true,powerPreference:'low-power'})
  const canvas=renderer.domElement
  const scene=new T.Scene()
  const camera=new T.OrthographicCamera(-8,8,7,-7,.1,76)
  const key=new T.DirectionalLight('#fff3dd',1.94)
  const rim=new T.DirectionalLight('#c8ddff',1.2)
  key.position.set(-4,9,4)
  rim.position.set(3,4,-6)
  scene.add(key,rim,new T.HemisphereLight('#fffaff','#9cafe3',1.79))
  const {terrain,faces}=landscape(scene)
  canvas.style.cssText='width:100%;height:100%;display:block;touch-action:manipulation'
  container.append(canvas)

  const motion=window.matchMedia('(prefers-reduced-motion: reduce)')
  const loader=new GLTFLoader()
  const team=new Map(), ports=[], indicators=[]
  const focus={x:0,z:0,zoom:1,follow:true}
  const soft=canvasMap(128,128,c=>shadow(c,64,64,64,.76))
  const cursor=sprite(scene,canvasMap(120,92,c=>{
    c.lineJoin='round'
    c.lineWidth=14;c.strokeStyle='#241842'
    polygon(c,[[13,13],[107,13],[60,79]],'#ffdb51')
    c.stroke();c.fill()
    polygon(c,[[15,14],[105,14],[96,25],[24,25]],'#fffac9')
  }),.55,.425)
  cursor.renderOrder=11
  cursor.visible=false
  const halo=highlight(scene,'#ffd23b',.59,.093)
  halo.visible=false
  const hover=highlight(scene,'#fff',1,.066)
  hover.visible=false
  let frame=0, last=0, ended=false, dirty=true, unit=1, height=1, width=1
  let legal=new Set(), activeId=null, drag=null, hovered=null
  function queue(){
    dirty=true
    if(!ended&&!frame)frame=requestAnimationFrame(paint)
  }
  // Durante a transferência dos GLBs, peões coloridos já permitem jogar.
  function loadPiece(filename,color,isPlayer){
    const model=new T.Group()
    scene.add(model)
    const reserve=new T.Mesh(new T.CylinderGeometry(.32,.48,.47,24),new T.MeshPhongMaterial({color}))
    reserve.position.y=.25
    const dome=new T.Mesh(new T.SphereGeometry(.32,16,12),reserve.material)
    dome.position.y=.4
    model.add(reserve,dome)
    const url=new URL('../modelos/'+filename+'.glb',import.meta.url)
    loader.load(url.href,({scene:asset})=>{
      if(ended){disposeTree(asset);return}
      const bounds=new T.Box3().setFromObject(asset)
      const size=bounds.getSize(new T.Vector3())
      const center=bounds.getCenter(new T.Vector3())
      const diameter=Math.max(size.x,size.z)
      asset.scale.setScalar(1/diameter)
      asset.position.set(-center.x/diameter,-bounds.min.y/diameter,-center.z/diameter)
      model.userData.height=size.y/diameter
      if(!isPlayer){
        asset.traverse(o=>{
          if(!o.isMesh)return
          o.material.metalness=.08
          o.material.roughness=.6
        })
      }
      disposeTree(model)
      model.clear()
      model.add(asset)
      queue()
    },undefined,()=>queue())
    return model
  }
  for(const n of missions){
    const [name,,color]=sector[n.s]
    const model=loadPiece('pecas/marco-'+name,color,false)
    model.rotation.y=(n.s%2?-.45:.4)
    const label=sprite(scene,null,2.72,.623)
    label.position.set(n.x,n.y+.09,n.z+1.27)
    const port={n,model,label}
    ports.push(port)
    model.position.set(n.x,n.y,n.z)
    model.scale.setScalar(2.10)
    updateLabel(port,false)
  }
  function updateLabel(port,done){
    if(port.done===done)return
    port.done=done
    const [,text,color]=sector[port.n.s]
    port.label.material.map?.dispose()
    port.label.material.map=labelMap(text,color,done)
    port.label.material.map.minFilter=T.LinearMipmapNearestFilter
    port.label.material.needsUpdate=true
  }
  function getPlayer(id){
    if(!team.has(id)){
      const model=loadPiece('personagens/'+id,tint[id],true)
      model.rotation.x=-.409
      const shade=planeMap(scene,soft,0,.1,0,.89)
      team.set(id,{model,shade,id})
    }
    return team.get(id)
  }
  function setIndicator(i,n){
    if(!indicators[i]){
      indicators[i]=[
        highlight(scene,'#124059',1.204,.32),
        highlight(scene,'#33ffe5',1.15,.234),
        highlight(scene,'#ffffff',.942,.081),
        highlight(scene,'#cbfff9',1,.096)
      ]
    }
    const ring=indicators[i]
    ring.node=n
    for(const mesh of ring){
      mesh.position.set(n.x,n.y+.02,n.z)
      mesh.scale.setScalar(n.r+.025)
      mesh.visible=true
    }
  }
  function update(data){
    const {players,active,path=[],moves=[],winner}=data
    const previous=team.get(activeId)
    const lastNode=previous?.pos
    activeId=players[winner??active]?.id
    const occupants=n=>players.filter(p=>p.pos===n.id)
    for(const port of ports){
      const {model,n}=port
      const busy=occupants(n).length>0
      model.position.set(n.x,n.y,n.z-(busy ? .46:0))
      model.scale.setScalar(busy?1.26:2.10)
      updateLabel(port,!!players[active]?.modules?.includes(n.s))
    }
    for(const pawn of team.values()){
      pawn.model.visible=pawn.shade.visible=false
    }
    for(const p of players){
      const pawn=getPlayer(p.id)
      const node=nodes.get(p.pos)
      const peers=occupants(node)
      const spot=playerSpot(node,peers.length,peers.indexOf(p),activeId===p.id)
      if(pawn.pos!==p.pos){
        const prev=pawn.spot
        pawn.jump=null
        if(prev&&!motion.matches){
          const steps=path?.length&&path.at(-1)===p.pos?path:[p.pos]
          const points=[prev,...steps.slice(0,-1).map(id=>playerSpot(nodes.get(id),1,0,true)),spot]
          pawn.jump={points,start:performance.now(),duration:Math.min(195*steps.length,900)}
        }
      }
      pawn.spot=spot
      pawn.pos=p.pos
      pawn.model.visible=pawn.shade.visible=true
    }
    const current=team.get(activeId)
    if(focus.zoom>1&&current&&(previous!==current||current.pos!==lastNode)){
      focus.follow=true
      frameCamera()
    }
    legal=new Set(moves.map(m=>m.to))
    terrain.material.color.setScalar(legal.size ? .73:1)
    for(const [id,mesh] of faces){
      const available=legal.has(id)
      mesh.material.color.setScalar(!legal.size||available?1:.59)
    }
    indicators.forEach(r=>r.forEach(m=>m.visible=false))
    let i=0
    for(const to of legal)setIndicator(i++,nodes.get(to))
    setHover(null)
  }
  // Evita apontar sobre uma casa disponível ou fora da tela.
  function pointTo(p,height,scale){
    const headZ=p.z-height*1.122
    const side=p.x>0?1:-1
    const options=[
      [0,headZ-.425,0],
      [side,headZ+.48*scale,1],
      [-side,headZ+.48*scale,1]
    ]
    let best=Infinity
    for(const [direction,z,penalty] of options){
      const x=p.x+direction*(.45*scale+.28)
      const y=screenY({y:p.y,z})
      let score=penalty
      if(y+elevation*yToScreen<.25-halfHeight || Math.abs(x)>7.65)score+=100
      for(const n of nodes.values()){
        const d=Math.hypot(x-n.x,(y-screenY(n))/zToScreen)
        if(d<n.r+.26&&n.type!=='base')score+=legal.has(n.id)?20:3
      }
      if(score<best){
        cursor.position.set(x,p.y,z)
        cursor.material.rotation=-direction*Math.PI/2
        best=score
      }
    }
  }
  function drawPieces(now){
    let animating=false
    halo.visible=cursor.visible=false
    for(const pawn of team.values()){
      const {model,shade,jump}=pawn
      if(!model.visible)continue
      let {x,y,z,scale}=pawn.spot
      let lift=0
      if(jump){
        const t=clamp((now-jump.start)/jump.duration,0,1)
        if(t>=1||motion.matches)pawn.jump=null
        else{
          const step=t*(jump.points.length-1), i=Math.floor(step), frac=step-i
          const spot=interpolate(jump.points[i],jump.points[i+1],smooth(frac))
          x=spot.x;y=spot.y;z=spot.z;scale=spot.scale
          lift=Math.sin(frac*Math.PI)*.91
          animating=true
        }
      }
      const h=model.userData.height||.77
      // Enquanto salta na borda norte, o topo do capacete continua dentro da cena.
      const room=screenY({y,z})+elevation*yToScreen+halfHeight
      const projected=(h*.89+.09)
      scale=Math.min(scale*(pawn.id==='gustavo' ? .922:1),(room-.08)/projected)
      lift=Math.min(lift,Math.max(0,(room-projected*scale-.065)/yToScreen))
      model.position.set(x,y+.14*scale+lift,z)
      model.rotation.y=clamp(-x*.085,-.26,.26)
      model.scale.setScalar(scale)
      shade.position.set(x+.04,y+.014,z+.026)
      shade.scale.setScalar(scale*(1+lift*.28))
      shade.material.opacity=1-lift*.75
      if(activeId===pawn.id){
        halo.visible=true
        cursor.visible=!pawn.jump
        halo.position.set(x,y+.03,z-.107*scale)
        halo.scale.setScalar(scale)
        if(cursor.visible)pointTo(model.position,h*scale,scale)
      }
    }
    return animating
  }
  function paint(now){
    frame=0
    if(ended)return
    const pulse=legal.size&&!motion.matches
    if(dirty||now-last>48){
      last=now
      dirty=drawPieces(now)
      const t=pulse?(Math.sin(now*.005)+1)*.5:.26
      for(const ring of indicators){
        if(!ring[0].visible)continue
        const n=ring.node
        ring[1].material.color.set(n.id===hovered?'#ffda45':'#33ffe5')
        ring[3].scale.setScalar((n.r+.04)*(1.168+.22*t))
        ring[3].material.opacity=.99-.72*t
      }
      renderer.render(scene,camera)
    }
    if(dirty||pulse)frame=requestAnimationFrame(paint)
  }
  function frameCamera(){
    unit=Math.max(15.87/width,2*halfHeight/height)/focus.zoom
    const target=team.get(activeId)?.spot
    if(focus.follow&&target&&focus.zoom>1){
      focus.x=target.x
      focus.z=target.z-1.1
    }
    const halfW=width*unit/2, halfH=height*unit/2
    const xMax=Math.max(0,7.94-halfW),zMax=Math.max(0,halfHeight-halfH)/zToScreen
    focus.x=clamp(focus.x,-xMax,xMax)
    focus.z=clamp(focus.z,-zMax,zMax)
    camera.left=-halfW
    camera.right=halfW
    camera.top=halfH
    camera.bottom=-halfH
    camera.position.set(focus.x,24+elevation,focus.z+19)
    camera.lookAt(focus.x,elevation,focus.z)
    camera.updateProjectionMatrix()
    camera.updateMatrixWorld()
    canvas.style.touchAction=focus.zoom>1?'none':'manipulation'
    queue()
  }
  function resize(){
    width=container.clientWidth||1
    height=container.clientHeight||1
    renderer.setPixelRatio(Math.min(2,window.devicePixelRatio||1))
    renderer.setSize(width,height,false)
    for(const port of ports){
      const w=width<590 ? 3.14 : 2.74
      port.label.scale.set(w,w*88/384,1)
    }
    frameCamera()
  }
  function zoom(factor){
    focus.zoom=clamp(focus.zoom*factor,1,2.8)
    if(focus.zoom===1)focus.follow=true
    frameCamera()
  }
  function reset(){
    focus.x=focus.z=0
    focus.zoom=1
    focus.follow=true
    frameCamera()
  }
  function hit(e){
    const box=canvas.getBoundingClientRect()
    const x=(e.clientX-box.left)/box.width
    const y=(e.clientY-box.top)/box.height
    function distance(world){
      const v=world.project(camera)
      return [(x-(1+v.x)/2)*width*unit,(y-(1-v.y)/2)*height*unit]
    }
    let result=null, score=Infinity
    for(const n of nodes.values()){
      const [dx,dy]=distance(new T.Vector3(n.x,n.y,n.z))
      const d=Math.hypot(dx,dy/zToScreen)
      const radius=Math.max(n.r+(legal.has(n.id) ? .16 : .08),unit*18)
      const weight=d/radius+(legal.has(n.id)?0:.25)
      if(d<=radius&&weight<score){
        result=n;score=weight
      }
    }
    if(!result||!legal.has(result.id)){
      for(const {n,label} of ports){
        const [dx,dy]=distance(label.position.clone())
        if(Math.abs(dx)<=label.scale.x/2&&Math.abs(dy)<=label.scale.y/2)return n
      }
    }
    return result
  }
  function setHover(n){
    hovered=n?.id
    hover.visible=!!n
    if(n){
      hover.position.set(n.x,n.y,n.z)
      hover.scale.setScalar(n.r+.047)
    }
    canvas.style.cursor=n?'pointer':focus.zoom>1?'grab':'default'
    queue()
  }
  function down(e){
    if(!e.isPrimary||e.button!==0)return
    drag={id:e.pointerId,x:e.clientX,y:e.clientY,ox:focus.x,oz:focus.z}
    canvas.setPointerCapture(e.pointerId)
  }
  function move(e){
    if(!e.isPrimary)return
    if(drag){
      const dx=e.clientX-drag.x, dy=e.clientY-drag.y
      if(Math.hypot(dx,dy)>6)drag.moved=true
      if(drag.moved&&focus.zoom>1){
        focus.follow=false
        focus.x=drag.ox-dx*unit
        focus.z=drag.oz-dy*unit/zToScreen
        setHover(null)
        canvas.style.cursor='grabbing'
        frameCamera()
      }
    }else if(e.pointerType==='mouse'){
      const n=hit(e)
      if(hovered!==n?.id)setHover(n)
    }
  }
  function up(e){
    if(drag?.id!==e.pointerId)return
    const click=!drag.moved
    drag=null
    const n=hit(e)
    setHover(e.pointerType==='mouse'?n:null)
    if(n&&click)(legal.has(n.id)?onSelect:onInspect)?.(n.id)
  }
  const events={
    pointerdown:down,pointermove:move,pointerup:up,
    webglcontextrestored:queue,
    pointerleave:()=>setHover(null),
    pointercancel:()=>{drag=null;setHover(null)}
  }
  for(const [type,handler] of Object.entries(events))canvas.addEventListener(type,handler)
  const observer=new ResizeObserver(resize)
  observer.observe(container)
  resize()
  motion.addEventListener('change',queue)
  function destroy(){
    if(ended)return
    ended=true
    cancelAnimationFrame(frame)
    observer.disconnect()
    motion.removeEventListener('change',queue)
    for(const [type,handler] of Object.entries(events))canvas.removeEventListener(type,handler)
    disposeTree(scene)
    soft.dispose()
    renderer.dispose()
    canvas.remove()
    renderer.forceContextLoss()
  }
  return {update,zoom,reset,destroy}
}

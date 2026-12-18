import { Scene, WebGLRenderer, PerspectiveCamera, Box3, Vector3, HemisphereLight, DirectionalLight } from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'

export async function abrir(url, elemento, nome, sinal) {
  const { scene: item } = await new GLTFLoader().loadAsync(url)
  const liberar = () => item.traverse(node => {
    node.geometry?.dispose()
    if (node.material) node.material.dispose()
  })
  if (sinal.aborted) return liberar()
  const render = new WebGLRenderer({alpha: true, antialias: true})
  render.setPixelRatio(Math.min(2, devicePixelRatio))
  const tela = render.domElement
  tela.tabIndex = 0
  tela.setAttribute('aria-label','Modelo de '+nome+'. Use as setas para girar e mais ou menos para aproximar e afastar.')
  const scene = new Scene()
  const camera = new PerspectiveCamera(32, 1, .01, 100)
  const limites = new Box3().setFromObject(item)
  const dim = limites.getSize(new Vector3())
  const escala = 2 / Math.max(dim.x,dim.y,dim.z)
  item.position.sub(limites.getCenter(new Vector3())).multiplyScalar(escala)
  item.scale.multiplyScalar(escala)
  scene.add(item, new HemisphereLight(0xfff9ff,0xcad2ff,1.65))
  for (const [x,y,z,intensity,color] of [[-3,4,4,2.15,0xfff3da],[4,2,2,.95,0xd2e3ff],[2,4,-4,2,0xffe7cf]]) {
    const l = new DirectionalLight(color,intensity)
    l.position.set(x,y,z)
    scene.add(l)
  }
  elemento.append(tela)
  const orbit = new OrbitControls(camera,tela)
  orbit.enablePan = false
  orbit.minDistance = 1.4
  orbit.maxDistance = 10
  const top = /tabuleiro|energia/.test(url)
  const angle = /dado|marco-/.test(url)
  camera.position.set(...(top?[0,4.6,2.45]:angle?[2.7,3.1,4.7]:[1.27,.98,4.36]))
  orbit.update()
  function desenhar(){render.render(scene,camera)}
  const obs = new ResizeObserver(() => {
    const {clientWidth:w,clientHeight:h} = elemento
    if (!w || !h) return
    camera.aspect=w/h
    camera.fov = 2 * Math.atan(.2868/Math.min(1,w/h))*180/Math.PI
    camera.updateProjectionMatrix()
    render.setSize(w,h,false)
    desenhar()
  })
  obs.observe(elemento)
  orbit.addEventListener('change',desenhar)
  tela.onkeydown = e => {
    const a = orbit.getAzimuthalAngle()
    const b = orbit.getPolarAngle()
    const d = camera.position.length()
    const m = { ArrowLeft:[-.22,0,1], ArrowRight:[.22,0,1], ArrowUp:[0,-.18,1], ArrowDown:[0,.18,1], '+':[0,0,.9], '-':[0,0,1.1] }[e.key]
    if(!m) return
    e.preventDefault()
    camera.position.setFromSphericalCoords(d*m[2],Math.max(.01,Math.min(Math.PI-.01,b+m[1])),a+m[0])
    orbit.update()
  }
  sinal.addEventListener('abort',()=>{
    obs.disconnect()
    orbit.dispose()
    liberar()
    render.dispose()
    render.forceContextLoss()
    tela.remove()
  },{once:true})
}

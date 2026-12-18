"""Renderizar prévias transparentes dos próprios GLBs usando Blender 5 em segundo plano."""
import bpy, math, sys, os
from pathlib import Path
from mathutils import Vector
SITE = Path(__file__).resolve().parents[1] / 'site'
def render(arquivo):
    nome = arquivo.stem
    alvo = SITE / 'arte' / (nome + '.webp')
    if alvo.exists() and alvo.stat().st_mtime >= arquivo.stat().st_mtime:
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(arquivo))
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 12
    sc.cycles.max_bounces = 4
    sc.cycles.use_denoising = True
    sc.render.threads_mode = 'FIXED'
    sc.render.threads = 5
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'WEBP'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.image_settings.quality = 94
    sc.render.resolution_x = sc.render.resolution_y = 1280 if nome == 'tabuleiro' else 720
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.world = bpy.data.worlds.new('Luz ambiente')
    sc.world.color = (.48,.52,.65)
    pts = [obj.matrix_world @ Vector(p) for obj in sc.objects if obj.type=='MESH' for p in obj.bound_box]
    centro = Vector([(max(p[i] for p in pts)+min(p[i] for p in pts))/2 for i in range(3)])
    tamanho = 2*max(max(abs(x) for x in p-centro) for p in pts)
    def apontar(obj,dir):
        obj.location = centro + Vector(dir)*tamanho
        obj.rotation_euler = (centro - obj.location).to_track_quat('-Z','Y').to_euler()
        sc.collection.objects.link(obj)
    def luz(dir,pot,cor):
        light=bpy.data.lights.new("luz","AREA")
        light.energy = pot*tamanho*tamanho
        light.size = 1.4*tamanho
        light.color = cor
        apontar(bpy.data.objects.new("luz",light),dir)
    luz((-1.6,-2.6,3),175,(1,.82,.68))
    luz((2,-1.4,1.1),92,(.7,.85,1))
    luz((.7,1.7,2.5),200,(1,.9,.77))
    cam=bpy.data.cameras.new("câmera")
    cam.type='ORTHO'
    cam.clip_start=.0001
    cam.clip_end=100
    camera=bpy.data.objects.new('câmera',cam)
    sc.camera=camera
    angulo = {'tabuleiro':(0,-.55,3.5),'energia':(1,-1,2.3),'dado':(1.7,-2.5,1.7)}.get(nome,(.98,-3.7,.83))
    apontar(camera,angulo)
    bpy.context.view_layer.update()
    verts = [camera.matrix_world.inverted() @ obj.matrix_world @ v.co for obj in sc.objects if obj.type=='MESH' for v in obj.data.vertices]
    cam.ortho_scale = max(max(p[i] for p in verts)-min(p[i] for p in verts) for i in (0,1))*1.06
    cam.shift_x,cam.shift_y = [(min(p[i] for p in verts)+max(p[i] for p in verts))*.5/cam.ortho_scale for i in (0,1)]
    sc.render.filepath=str(alvo)
    bpy.ops.render.render(write_still=True)
for model in sorted((SITE/'modelos').glob('*/*.glb')):
    render(model)

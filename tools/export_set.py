"""Turns the Chat Happens! stage into a web set with its Cycles light baked in. The question board becomes a live display, the bulbs and stars become a list of points the page lights up itself, and the red button can be pressed.
   python -I tools/export_set.py Chat_Happens_V2.blend work [texture size] [samples]"""
import bpy, sys, os, time, math, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blend_common import select
from mathutils import Vector
src, out = sys.argv[1:3]; SIZE = int(sys.argv[3]) if len(sys.argv) > 3 else 3072; SPP = int(sys.argv[4]) if len(sys.argv) > 4 else 48
os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src), use_scripts=False); S = bpy.context.scene; D = bpy.data; O = D.objects; base = lambda o: o.name.split('.')[0]; mat = lambda o: o.data.materials[0].name if o.data and getattr(o.data, 'materials', None) else ''
def mid(o): b = [o.matrix_world @ Vector(c) for c in o.bound_box]; return sum(b, Vector()) / 8
host = set(D.collections['Valentina Vega'].all_objects); words = {o for c in ('Quiz | Gameplay', 'Quiz | Opening', 'Quiz | Standings') for o in D.collections[c].all_objects}
L = []
for o in S.objects:
    if o.type == 'LIGHT': q = o.matrix_world.to_quaternion() @ Vector((0, 0, -1)); L.append(dict(type=o.data.type, e=o.data.energy, c=list(o.data.color), p=[round(x, 3) for x in o.matrix_world.translation], d=[round(x, 3) for x in q], size=getattr(o.data, 'size', 0)))
L.sort(key=lambda l: (l['p'][1] > 0, -l['e']))                             # the front lamps first: those cast her shadow
bulbs, stars = [], []
for o in S.objects:
    if o.type != 'MESH' or o in host or o in words: continue
    if base(o) in ('Lamp', 'Felt') and mat(o) == 'Marquee': c = mid(o); g = 'arch' if base(o) == 'Lamp' else 'board' if c.y > 0 else 'podium'; bulbs.append([g, *[round(x, 3) for x in c], round(max(o.dimensions) / 2, 4)])
    if base(o) == 'Star' and mat(o) in ('Neon', 'Indigo', 'LED'): c = mid(o); stars.append([mat(o), *[round(x, 3) for x in c], round(max(o.dimensions) / 2, 4)])
print(len(bulbs), 'bulbs', len(stars), 'stars')
P0 = O['Podium logo']; sc = O['Question frame.003']; J = dict(lamps=L, bulbs=bulbs, stars=stars, pivots=dict(BUZZER=[round(x, 4) for x in mid(O['BUZZER'])])); json.dump(J, open(os.path.join(out, 'stage.json'), 'w'))
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.use_denoising = True
for o in words: o.hide_render = True
for o in host: o.hide_render = True
cam = O.new('ENV', D.cameras.new('ENV')); S.collection.objects.link(cam); cam.location = (.4, -2.8, 2.1); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.type = 'PANO'; cam.data.panorama_type = 'EQUIRECTANGULAR'
S.camera = cam; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 512, 256, 100; S.cycles.samples = 128; S.render.image_settings.file_format = 'HDR'; S.render.filepath = os.path.join(out, 'env.hdr'); bpy.ops.render.render(write_still=True)
for o in host: o.hide_render = '| nap' in o.name or base(o) == 'Felt fibers'         # she stays for the bake, so a soft shadow is on the stage
def merge(obs, name):
    for o in obs:
        if o.data.users > 1: o.data = o.data.copy()
        if o.type == 'CURVE': o.data.bevel_resolution = min(3, o.data.bevel_resolution)
    select(obs); bpy.ops.object.convert(target='MESH'); obs = list(bpy.context.selected_objects); select(obs); bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); select(obs); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); select(obs)
    if len(obs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = o.data.name = name; return o
parts = {}; GL = {'Neon', 'Indigo', 'LED', 'Marquee', 'Timer'}; light = []
for o in list(S.objects):
    if o.type not in ('MESH', 'CURVE', 'FONT') or o in host or o in words: continue
    if mat(o) == 'Marquee' or base(o) == 'Star': light.append(o); continue      # lit by the page
    k = 'BUZZER' if o.name == 'BUZZER' else 'PLATE' if o == P0 else 'SCREEN_BOARD' if o == sc else 'GLOW' if mat(o) in GL else 'SET'; parts.setdefault(k, []).append(o)
print({k: len(v) for k, v in parts.items()}, flush=True)
BU = O['BUZZER']; BU.animation_data_clear()
P = {k: merge(v, k) for k, v in parts.items()}; P['BUZZER'].hide_render = False
im = next(i for i in D.images if i.packed_file); open(os.path.join(out, 'logo.png'), 'wb').write(im.packed_file.data); print('logo', im.size[:])
for k in P:
    if k != 'PLATE':
        for l in list(P[k].data.uv_layers): P[k].data.uv_layers.remove(l)
o = P['SCREEN_BOARD']; v = np.array([x.co for x in o.data.vertices]); lo, hi = v.min(0), v.max(0); print('board', lo, hi); u = o.data.uv_layers.new(name='UV')
for l in o.data.loops: c = o.data.vertices[l.vertex_index].co; u.data[l.index].uv = ((c.x - lo[0]) / (hi[0] - lo[0]), (c.z - lo[2]) / (hi[2] - lo[2]))
SET = P['SET']; uv = SET.data.uv_layers.new(name='LM'); SET.data.uv_layers.active = uv; uv.active_render = True
select([SET]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0008, area_weight=0., scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); print('unwrapped', len(SET.data.polygons), flush=True)
img = D.images.new('BAKE', SIZE, SIZE, float_buffer=True, alpha=False); img.colorspace_settings.name = 'Non-Color'; mine = []
for m in SET.data.materials:
    q = m.node_tree.nodes.new('ShaderNodeTexImage'); q.image = img; mine.append((m, q))
    for x in m.node_tree.nodes: x.select = False
    q.select = True; m.node_tree.nodes.active = q
S.cycles.samples = SPP; S.cycles.use_adaptive_sampling = False; S.cycles.max_bounces = 5; S.cycles.diffuse_bounces = 3; S.cycles.sample_clamp_indirect = 3; S.render.bake.margin = 8; S.render.bake.use_pass_direct = S.render.bake.use_pass_indirect = S.render.bake.use_pass_color = True
t = time.time(); select([SET]); bpy.ops.object.bake(type='DIFFUSE'); print('bake', round(time.time() - t), 's', flush=True)
a = np.empty(SIZE * SIZE * 4, np.float32); img.pixels.foreach_get(a); np.save(os.path.join(out, 'bake.npy'), a.reshape(SIZE, SIZE, 4)[::-1, :, :3].astype(np.float16))
for m, q in mine: m.node_tree.nodes.remove(q)
for m in D.materials:                                                       # noise colours become their middle tone
    b = m.node_tree and next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b:
        for k in ('Base Color', 'Normal'):
            if b.inputs[k].is_linked: m.node_tree.links.remove(b.inputs[k].links[0])
select(list(P.values())); bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'set_raw.glb'), export_format='GLB', use_selection=True, export_animations=False, export_yup=True, export_normals=True, export_texcoords=True, export_materials='EXPORT', export_image_format='NONE'); print('done', flush=True)

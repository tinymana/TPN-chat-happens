"""Turns Valentina into a light, jointed web model: one mesh per joint and material. Her Blender arms have no joints, so this gives them shoulders, elbows and wrists.
Her blink shapes and her mouth shape come along, and the measurements go into host.json.    python -I tools/export_host.py Chat_Happens_V2.blend work"""
import bpy, bmesh, sys, os, random, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blend_common import select, flatten
from mathutils import Matrix, Vector
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src), use_scripts=False); S = bpy.context.scene; D = bpy.data.objects
# her blush is painted on, so it's carried over as a colour at every point of the face
F0 = D['Cheek and crown']; F0.data = F0.data.copy(); F0.data.color_attributes.new('Skin', 'FLOAT_COLOR', 'POINT'); F0.data.color_attributes.active_color = F0.data.color_attributes['Skin']; S.render.engine = 'CYCLES'; S.cycles.samples = 24; select([F0]); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, target='VERTEX_COLORS')
flatten()
ctl, head = D['Valentina | CONTROLS'], D['Valentina | Head']
for k, v in dict(Talk=0., Blink=0., Nod=0., Turn=0., Tilt=0., Brow=0., Buzz=0.).items(): ctl[k] = v
ctl['Side eye'] = ctl['Look up'] = 0.; ctl.update_tag(); S.frame_set(S.frame_current); bpy.context.view_layer.update()
for o in list(D):                                                           # freeze everything at rest, then let go of the drivers
    if o.animation_data: m = o.matrix_basis.copy(); o.animation_data_clear(); o.matrix_basis = m
    if o.type == 'MESH' and o.data.shape_keys and o.data.shape_keys.animation_data: o.data.shape_keys.animation_data_clear()
head.rotation_euler = (0, 0, 0); X0 = ctl.location.x; ctl.location.x = 0.; bpy.context.view_layer.update()
base = lambda n: n.split(' | nap')[0].split('.')[0].strip(); T = Matrix.Translation; J = {}
def fam(o):
    f = []
    while o: f.append(o.name); o = o.parent
    return f
C = [o for o in bpy.data.collections['Valentina Vega'].all_objects if not o.hide_render]; geo = [o for o in C if o.type in ('MESH', 'CURVE')]
def shaped(n, keys, tag):
    """A mesh with its shapes, each with the modifiers already applied."""
    o = D[n]; K = o.data.shape_keys; L = []
    for k in [None, *keys]:
        for x in K.key_blocks[1:]: x.value = 1. if k == x.name else 0.
        K.update_tag(); o.data.update_tag(); bpy.context.view_layer.update(); L.append(bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())))
    assert len({len(m.vertices) for m in L}) == 1, n
    new = D.new(n + ' web', L[0]); S.collection.objects.link(new); new.parent = o.parent; new.matrix_parent_inverse = o.matrix_parent_inverse.copy(); new.matrix_basis = o.matrix_basis.copy(); new.shape_key_add(name='Rest', from_mix=False)
    for k, m in zip(keys, L[1:]): kb = new.shape_key_add(name=k, from_mix=False); co = [0.] * (3 * len(m.vertices)); m.vertices.foreach_get('co', co); kb.data.foreach_set('co', co)
    new['mat'] = o.data.materials[0].name; geo.remove(o); D.remove(o); new.data.polygons.foreach_set('use_smooth', [True] * len(new.data.polygons)); return new, tag
BL = [f'Blink {i:02d}' for i in range(1, 11)]
lids = [shaped(n, BL, s) for n, s in (('Eyelid', 'L'), ('Eyelid.001', 'R'), ('Lashes', 'L'), ('Lashes.001', 'R'))]; mouth = [shaped(n, ['Speak'], 'Head') for n in ('Sculpted jaw', 'Smile', 'Tongue')]
def joint(n, parent, m):
    e = D.new('J_' + n, None); S.collection.objects.link(e); e.parent = parent; e.matrix_world = m; J[n] = e; bpy.context.view_layer.update(); return e
at = lambda n: D[n].matrix_world.translation.copy()
def rigid(o): l, q, _ = o.matrix_world.decompose(); return T(l) @ q.to_matrix().to_4x4()
body = joint('Body', ctl, T((0, .05, .55)))
P = {'L': (at('Shoulder'), at('Elbow'), Vector((.69 - X0, -.68, 1.25))), 'R': (at('Shoulder.001'), at('Elbow.001'), Vector((2.015 - X0, -.60, 1.40)))}
for s, (a, b, c) in P.items(): joint('Wrist_' + s, joint('Elbow_' + s, joint('Shoulder_' + s, body, T(a)), T(b)), T(c))
EY = {'L': 'Eye socket', 'R': 'Eye socket.001'}; INFO = dict(host='valentina', jaw=[0, 0, 0], x=X0, rest={}, pose={})
for s, n in EY.items():
    joint('Eye_' + s, head, rigid(D[n])); joint('Pupil_' + s, head, rigid(D[n])); e = D['Eye' if s == 'L' else 'Eye.001']; v = np.array([J['Eye_' + s].matrix_world.inverted() @ e.matrix_world @ x.co for x in e.data.vertices]); INFO.setdefault('eye', [round(float(x), 4) for x in (v.max(0) - v.min(0)) / 2])
HAIR = ('Salon waves', 'Balayage', 'Combed undercoat'); F = {o.name: fam(o) for o in geo}; kinds = {o.name: 'nap' if '| nap' in o.name or base(o.name) == 'Felt fibers' else 'hair' if base(o.name) in HAIR else 'body' for o in geo}; mats = {o.name: o.data.materials[0].name for o in geo}
for o in geo:
    if o.data.users > 1: o.data = o.data.copy()
    if o.type == 'CURVE' and kinds[o.name] == 'hair': o.data.bevel_resolution = 0; o.data.resolution_u = min(4, o.data.resolution_u)
    elif o.type == 'CURVE': o.data.bevel_resolution = min(2, o.data.bevel_resolution); o.data.resolution_u = min(8, o.data.resolution_u)
select(geo); bpy.ops.object.convert(target='MESH'); geo = list(bpy.context.selected_objects)
def mid(o): v = [o.matrix_world @ x.co for x in o.data.vertices]; return sum(v, Vector()) / max(1, len(v))
M = {o.name: mid(o) for o in geo}
for s, n in (('L', 'Arch'), ('R', 'Arch.001')): joint('Brow_' + s, head, T(M[n]))
SH, EL = {'L': {'Shoulder', 'Sequined sleeve'}, 'R': {'Shoulder.001', 'Sequined sleeve.001'}}, {'L': {'Elbow', 'Sequined sleeve.003', 'Trim.098', 'Trim.126'}, 'R': {'Elbow.001', 'Sequined sleeve.002', 'Trim.099', 'Trim.100'}}
def home(o):
    f = F[o.name]; x = M[o.name].x + X0
    for s in 'LR':
        if EL[s] & set(f): return J['Elbow_' + s]
        if SH[s] & set(f): return J['Shoulder_' + s]
    if 'Buzzer arm' in f: return J['Wrist_L']
    if 'Vintage microphone' in f or 'Palm' in f or base(o.name) == 'Grip' or base(o.name) == 'Felt' and x > 1.75 and mats[o.name] == 'Honey fleece' and 'Valentina | Head' not in f: return J['Wrist_R']
    if base(o.name) == 'Felt' and x > 1.75 and mats[o.name] == 'Stage gold' and 'Valentina | Head' not in f: return J['Elbow_R']
    if 'Valentina | Head' in f:
        for s, e in EY.items():
            if e in f: return J['Eye_' + s] if mats[o.name] == 'Porcelain' else J['Pupil_' + s]
        if base(o.name) == 'Arch': return J['Brow_' + ('L' if o.name == 'Arch' else 'R')]
        return head
    return body
to = {o.name: home(o) for o in geo}; KEEP = {'Felt fibers': .30, 'Button nose': .5}        # the share of the loose fuzz the web model keeps
for o in geo:
    if kinds[o.name] != 'nap': continue
    k = KEEP.get(base(o.name), .6); bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); per = 4 if len(bm.verts) % 4 == 0 else 3; bmesh.ops.delete(bm, geom=[v for i, v in enumerate(bm.verts) if random.Random(i // per).random() > k], context='VERTS'); bm.to_mesh(o.data); bm.free()
final, NM, g = [], {ctl.name: 'Root', head.name: 'Head'}, {}
for o in geo:
    p = to[o.name]; mw = o.matrix_world.copy(); k = (p.name, mats[o.name], kinds[o.name]); o.data.transform(p.matrix_world.inverted() @ mw)
    if mw.determinant() < 0: o.data.flip_normals()
    o.parent = p; o.matrix_parent_inverse = Matrix(); o.matrix_basis = Matrix()
    if k[2] in ('nap', 'hair'): o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    g.setdefault(k, []).append(o)
for (p, m, kind), obs in g.items():
    for o in obs:
        for u in list(o.data.uv_layers): o.data.uv_layers.remove(u)
    select(obs)
    if len(obs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = o.data.name = f"{kind}~{m.replace(' ', '_').replace('.', '_')}~{NM.get(p, p[2:])}"; final.append(o)
for (o, s), kind in [(x, 'lid') for x in lids] + [(x, 'mouth') for x in mouth]:
    p = J['Eye_' + s] if kind == 'lid' else head; m = o.matrix_world.copy(); o.name = o.data.name = f"{kind}~{o['mat'].replace(' ', '_')}~{'Lid_' + s if kind == 'lid' else s}"; o.parent = p; o.matrix_parent_inverse = Matrix(); o.matrix_world = m; final.append(o)
for o, n in NM.items(): D[o].name = 'J_' + n
hm = head.matrix_world.copy(); head.parent = body; head.matrix_parent_inverse = Matrix(); head.matrix_world = hm; bpy.context.view_layer.update()
select([ctl, head, *J.values(), *final])
bpy.ops.export_scene.gltf(filepath=os.path.join(out, 'host_raw.glb'), export_format='GLB', use_selection=True, export_animations=False, export_yup=True, export_texcoords=False, export_materials='EXPORT', export_image_format='NONE', export_morph=True, export_vertex_color='ACTIVE', export_morph_normal=True, export_apply=False)
json.dump(INFO, open(os.path.join(out, 'host.json'), 'w')); print(INFO, {s: [[round(x, 2) for x in v] for v in P[s]] for s in P}); print('parts', len(final), 'faces', sum(len(o.data.polygons) for o in final), flush=True)
for o in sorted(final, key=lambda o: -len(o.data.polygons)): print('  ', o.name, len(o.data.polygons), [m.name for m in o.data.materials][:7])

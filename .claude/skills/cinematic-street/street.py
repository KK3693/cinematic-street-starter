"""Cinematic Street, free starter by Kairo Renders. One old street at night, one light set-up, one slow camera.
Run by Blender (4.2 or newer):   blender -b --factory-startup -P street.py -- --out street.png
Options: --seed 3  --houses 9  --width 13  --mist 1.0  --lens 26  --size 1280x720  --samples 16  --frames 1  --grey
--frames 48 makes a 2 second camera move as numbered pictures. Everything is made by code: no downloads needed."""
import bpy, bmesh, math, random, sys, os, argparse
from mathutils import Vector, Matrix
a = argparse.ArgumentParser(); a.add_argument('--out', default='street.png'); a.add_argument('--seed', type=int, default=3); a.add_argument('--houses', type=int, default=9); a.add_argument('--width', type=float, default=13)
a.add_argument('--mist', type=float, default=1.0); a.add_argument('--lens', type=float, default=26); a.add_argument('--size', default='1280x720'); a.add_argument('--samples', type=int, default=16); a.add_argument('--frames', type=int, default=1); a.add_argument('--grey', action='store_true')
A = a.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []); R = random.Random(A.seed); W, H = map(int, A.size.lower().split('x'))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
S = bpy.context.scene; r = S.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = W, H; r.resolution_percentage = 100; C = S.cycles; C.samples = A.samples; C.use_denoising = True; C.max_bounces = 4; r.use_persistent_data = True
def use_gpu():
    try:
        p = bpy.context.preferences.addons['cycles'].preferences
        for kind in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
            try: p.compute_device_type = kind; p.refresh_devices()
            except Exception: continue
            if any(d.type == kind for d in p.devices):
                for d in p.devices: d.use = d.type == kind
                C.device = 'GPU'; return kind
    except Exception: pass
    return 'CPU'
print('RENDER DEVICE', use_gpu())
S.view_settings.view_transform = 'AgX'
try: S.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
S.view_settings.exposure = .5
def mat(name, col, rough=.75, kind='plain', glow=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; N, L = t.nodes.new, t.links.new; out = [n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'][0]; b = [n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; g = N('ShaderNodeNewGeometry'); src = b.outputs[0]
    if glow: e = N('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = glow; src = e.outputs[0]
    elif kind != 'plain' and not A.grey:
        n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.6; n.inputs['Detail'].default_value = 8; L(g.outputs['Position'], n.inputs['Vector']); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .75; mx.inputs[6].default_value = (*col, 1)
        cr = N('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .35; cr.color_ramp.elements[0].color = (.45, .43, .42, 1); cr.color_ramp.elements[1].position = .65; L(n.outputs[0], cr.inputs[0]); L(cr.outputs[0], mx.inputs[7]); L(mx.outputs[2], b.inputs['Base Color'])
        bu = N('ShaderNodeBump'); bu.inputs['Strength'].default_value = .35; bu.inputs['Distance'].default_value = .03
        if kind == 'cobble':
            v = N('ShaderNodeTexVoronoi'); v.feature = 'DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value = 3.4; L(g.outputs['Position'], v.inputs['Vector']); mr = N('ShaderNodeMapRange'); mr.inputs[2].default_value = .10; L(v.outputs[0], mr.inputs[0]); L(mr.outputs[0], bu.inputs['Height']); bu.inputs['Strength'].default_value = .9; bu.inputs['Distance'].default_value = .035
            p = N('ShaderNodeTexNoise'); p.inputs['Scale'].default_value = .4; L(g.outputs['Position'], p.inputs['Vector']); q = N('ShaderNodeMapRange'); q.inputs[1].default_value = .44; q.inputs[2].default_value = .60; q.inputs[3].default_value = .42; q.inputs[4].default_value = .06; L(p.outputs[0], q.inputs[0]); L(q.outputs[0], b.inputs['Roughness'])     # puddles
        else: L(n.outputs[0], bu.inputs['Height'])
        L(bu.outputs[0], b.inputs['Normal'])
    if A.mist > 0 and not A.grey:       # mist inside the material: far things turn soft and blue, with no noise
        lp = N('ShaderNodeLightPath'); f = N('ShaderNodeMath'); f.operation = 'MULTIPLY'; f.inputs[1].default_value = -.0125 * A.mist; e2 = N('ShaderNodeMath'); e2.operation = 'EXPONENT'; o1 = N('ShaderNodeMath'); o1.operation = 'SUBTRACT'; o1.inputs[0].default_value = 1; L(lp.outputs['Ray Length'], f.inputs[0]); L(f.outputs[0], e2.inputs[0]); L(e2.outputs[0], o1.inputs[1])
        fe = N('ShaderNodeEmission'); fe.inputs[0].default_value = (.045, .085, .17, 1); ms = N('ShaderNodeMixShader'); L(o1.outputs[0], ms.inputs[0]); L(src, ms.inputs[1]); L(fe.outputs[0], ms.inputs[2]); src = ms.outputs[0]
    for l in list(out.inputs['Surface'].links): t.links.remove(l)
    L(src, out.inputs['Surface']); return m
G = (.62, .61, .60); c = lambda col: G if A.grey else col
WALLS = [mat('wall%d' % i, c(k), .85, 'wall') for i, k in enumerate(((.55, .30, .20), (.50, .36, .18), (.24, .42, .44), (.50, .48, .43), (.30, .20, .17)))]
M = dict(trim=mat('trim', c((.42, .39, .34)), .8, 'wall'), stone=mat('stone', c((.17, .17, .18)), .9, 'wall'), roof=mat('roof', c((.13, .085, .085)), .8, 'wall'), wood=mat('wood', c((.10, .05, .028)), .7, 'wall'), shut=mat('shut', c((.05, .15, .12)), .7), iron=mat('iron', c((.012, .012, .014)), .45),
         glass=mat('glass', c((.012, .018, .03)), .08), lit=mat('lit', (.62, .61, .60) if A.grey else (1, .33, .02), .5, 'plain', 0 if A.grey else .85), bulb=mat('bulb', (.62, .61, .60) if A.grey else (1, .55, .2), .5, 'plain', 0 if A.grey else 14), road=mat('road', c((.13, .13, .15)), .4, 'cobble'))
B = {}
def poly(m, vs, fs, T):
    b = B.setdefault(m, bmesh.new()); q = [b.verts.new(T @ Vector(v)) for v in vs]; [b.faces.new([q[i] for i in f]) for f in fs]
def box(m, p, d, T=Matrix(), rot=0):
    x, y, z = (k / 2 for k in d); poly(m, [(sx * x, sy * y, sz * z) for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], T @ Matrix.Translation(p) @ Matrix.Rotation(rot, 4, 'Z'))
def window(T, u, z, w, h, lit, shutters=True):
    Q = T @ Matrix.Translation((u, 0, z)); box(M['lit'] if lit else M['glass'], (0, -.01, h / 2), (w, .04, h), Q)
    for s in (-1, 1): box(M['trim'], (s * (w / 2 + .06), -.07, h / 2), (.13, .18, h + .12), Q)
    box(M['trim'], (0, -.09, h + .09), (w + .4, .24, .18), Q); box(M['trim'], (0, -.12, -.07), (w + .4, .32, .13), Q); box(M['wood'], (0, -.045, h / 2), (.05, .05, h), Q); box(M['wood'], (0, -.045, h * .5), (w, .05, .05), Q)
    if shutters:
        for s in (-1, 1): box(M['shut'], (s * (w * .77 + .1), -.09, h / 2), (w * .5, .06, h), Q, s * R.uniform(-.3, -.05))
def house(side, y, w, h, wall):
    T = Matrix.Translation((side * A.width / 2, y, 0)) @ Matrix.Rotation(-side * math.pi / 2, 4, 'Z') @ Matrix.Rotation(R.uniform(-.015, .015), 4, 'Y'); D = 8; floors = max(1, round((h - 3.2) / 2.9)); fh = (h - 3.3) / floors
    box(wall, (0, D / 2, h / 2), (w, D, h), T); box(M['stone'], (0, -.06, .45), (w + .06, .2, .9), T); box(M['trim'], (0, -.16, 3.15), (w + .12, .4, .24), T); box(M['trim'], (0, -.24, h), (w + .3, .62, .3), T)
    for s in (-1, 1): [box(M['stone'], (s * (w / 2 - .17), -.05, .95 + i * .62), (.52 if i % 2 else .34, .16, .5), T) for i in range(int(h / .62))]
    d = R.choice((-1, 1)) * w * .24; box(M['stone'], (d, -.1, 1.35), (1.7, .3, 2.7), T); box(M['wood'], (d, -.22, 1.2), (1.1, .12, 2.4), T); window(T, -d, .95, w * .34, 1.6, R.random() < .4, False)
    n = 2 if w < 5.4 else 3
    for f in range(floors):
        for k in range(n): window(T, (k - (n - 1) / 2) * w / n, 3.6 + f * fh, .95, min(1.7, fh * .6), R.random() < .22)
    g = w * R.uniform(.6, .85); poly(wall, [(-w / 2, 0, h), (w / 2, 0, h), (0, 0, h + g), (-w / 2, D, h), (w / 2, D, h), (0, D, h + g)], [(0, 1, 2), (3, 5, 4)], T); window(T, 0, h + g * .2, .75, 1, R.random() < .4, False)
    for s in (-1, 1): poly(M['roof'], [(s * (w / 2 + .35), -.35, h - .2), (0, -.35, h + g + .14), (0, D, h + g + .14), (s * (w / 2 + .35), D, h - .2)], [(0, 1, 2, 3)], T)
    box(M['roof'], (R.uniform(-.3, .3) * w, 3, h + g * .55 + 1), (.9, .7, 2.6), T)
def light(p, e, col, size, kind='POINT', aim=None):
    l = bpy.data.lights.new('l', kind); l.energy = e; l.color = col; o = bpy.data.objects.new('l', l); S.collection.objects.link(o); o.location = p
    if kind == 'AREA': l.size = size; o.rotation_euler = (Vector(aim) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    else: l.shadow_soft_size = size
for side in (-1, 1):
    y = -9; last = None
    for i in range(A.houses): w = R.uniform(4.6, 6.6); k = R.choice([q for q in WALLS if q is not last]); last = k; house(side, y + w / 2, w, R.uniform(6.4, 9.8), k); y += w + .03
END = y; box(M['road'], (0, 40, -.05), (160, 260, .1))
for s in (-1, 1): box(M['stone'], (s * (A.width / 2 - .8), 20, .07), (1.7, 90, .18)); box(M['trim'], (s * (A.width / 2 - 1.65), 20, .08), (.16, 90, .22))
for i in range(5):
    for s in (-1, 1):
        x, yy = s * (A.width / 2 - 1.25), 2 + i * 11 + (3 if s > 0 else 0); box(M['iron'], (x, yy, 1.7), (.10, .10, 3.4)); box(M['iron'], (x, yy, .3), (.28, .28, .6)); box(M['iron'], (x, yy, 3.98), (.46, .46, .10)); box(M['bulb'], (x, yy, 3.66), (.20, .20, .34)); [box(M['iron'], (x + a_ * .17, yy + b_ * .17, 3.66), (.03, .03, .56)) for a_ in (-1, 1) for b_ in (-1, 1)]
        if not A.grey: light((x, yy, 3.66), 330, (1, .46, .13), .22)
for m, b in B.items(): bmesh.ops.recalc_face_normals(b, faces=b.faces); me = bpy.data.meshes.new('street'); b.to_mesh(me); b.free(); me.materials.append(m); S.collection.objects.link(bpy.data.objects.new('street', me))
w = bpy.data.worlds.new('sky'); S.world = w; w.use_nodes = True; t = w.node_tree; bg = [n for n in t.nodes if n.type == 'BACKGROUND'][0]
if A.grey: bg.inputs[0].default_value = (.75, .80, .90, 1); bg.inputs[1].default_value = .5; light((-30, -25, 45), 19000, (1, .95, .88), 9, 'AREA', (0, 15, 2))
else:
    tc = t.nodes.new('ShaderNodeTexCoord'); sp = t.nodes.new('ShaderNodeSeparateXYZ'); cr = t.nodes.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].color = (.10, .15, .25, 1); e[1].position = .7; e[1].color = (.006, .016, .055, 1); t.links.new(tc.outputs['Generated'], sp.inputs[0]); t.links.new(sp.outputs[2], cr.inputs[0]); t.links.new(cr.outputs[0], bg.inputs[0])
    light((-45, 70, 60), 210000, (.4, .6, 1), 20, 'AREA', (0, 15, 2)); light((-2, -16, 11), 420, (.42, .6, 1), 6, 'AREA', (0, 5, 2))
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); S.collection.objects.link(cam); S.camera = cam; cd.lens = A.lens; cd.clip_end = 900
def view(u): p = Vector((.35, -8.6 + 1.7 * u, .85)); cam.location = p; cam.rotation_euler = (Vector((0, 30, 7.2)) - p).to_track_quat('-Z', 'Y').to_euler()
out = os.path.abspath(A.out); r.image_settings.file_format = 'PNG'
for i in range(A.frames):
    q = i / max(1, A.frames - 1); view(q * q * (3 - 2 * q)); r.filepath = out if A.frames == 1 else os.path.splitext(out)[0] + '_%04d.png' % (i + 1)
    if A.frames > 1 and os.path.exists(r.filepath): continue       # safe to stop and start again
    bpy.ops.render.render(write_still=True); print('SAVED', r.filepath, flush=True)
def movie(first, n, path):   # joins the numbered pictures into one mp4 with Blender's own encoder, nothing else to install
    v = bpy.data.scenes.new('movie'); v.render.resolution_x, v.render.resolution_y = W, H; v.render.resolution_percentage = 100; v.render.fps = 24; v.frame_start, v.frame_end = 1, n
    v.view_settings.view_transform = 'Standard'; e = v.sequence_editor_create(); q = e.strips if hasattr(e, 'strips') else e.sequences
    s = q.new_image('street', first % 1, 1, 1)
    for i in range(2, n + 1): s.elements.append(os.path.basename(first % i))
    s.frame_final_duration = n; m = v.render.image_settings
    if hasattr(m, 'media_type'): m.media_type = 'VIDEO'
    m.file_format = 'FFMPEG'; f = v.render.ffmpeg; f.format = 'MPEG4'; f.codec = 'H264'; f.constant_rate_factor = 'HIGH'; v.render.filepath = path
    bpy.ops.render.render(animation=True, scene='movie')
if A.frames > 1:
    pics = os.path.splitext(out)[0] + '_%04d.png'; mp4 = os.path.splitext(out)[0] + '.mp4'
    try: movie(pics, A.frames, mp4); print('VIDEO SAVED', mp4)
    except Exception as err: print('The pictures are saved, but the video was not joined:', err); print('Join them with ffmpeg: ffmpeg -framerate 24 -i "%s" -crf 16 -pix_fmt yuv420p "%s"' % (pics, mp4))

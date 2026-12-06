"""Reusable 3D cutaway kit for History Cutaway videos (Blender Workbench).

A story's scene.py does:
    import kit3d as K
    K.setup()                      # reads timings.json in the working folder
    ... build the world with K.box / K.ground_cutaway / K.person / K.hut / K.tree ...
    ... animate with K.key / K.show / K.cover / K.walk ...
    ... camera: K.shot(t, cam_location, look_at, lens) — shots come in pairs (start, end): smooth move inside, hard cut between ...
    ... label points: K.anchor("name", (x, y, z)) ...
    K.finish()                     # merges static objects, saves scene.blend + scene_meta.json
Times: K.T(i) = start of sentence i, K.TE(i) = its end, K.W(i, "word") = start of the first word in sentence i starting with "word".
"""
import bpy, bmesh, math, json, os, random
from mathutils import Vector

HERE = os.getcwd()
KIT = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(KIT, "tex")
FPS = 30
S = []; TOTAL = 0.0; MATS = {}; CUTS = []
sc = None; cam = None; cam_d = None; tgt = None

# ---------------- timing ----------------
def F(t): return max(1, int(round(t * FPS)) + 1)
def T(i): return S[i][0]["s"]
def TE(i): return S[i][-1]["e"]
def W(i, pre):
    p = pre.lower()
    for w in S[i]:
        if w["w"].lower().strip(",.?!\"'").startswith(p) or w.get("sp", "").startswith(p): return w["s"]
    for w in S[i]:
        if p in w["w"].lower(): return w["s"]
    print(f"WARNING: word {pre!r} not in sentence {i}; using sentence start"); return T(i)
def WE(i, pre):
    st = W(i, pre)
    for w in S[i]:
        if w["s"] == st: return w["e"]
    return TE(i)

# ---------------- textures ----------------
def make_textures():
    os.makedirs(TEX, exist_ok=True)
    if os.path.exists(os.path.join(TEX, "sand.png")): return
    import numpy as np
    from PIL import Image, ImageFilter
    rng = np.random.default_rng(3)
    def noise(n=512, scales=((4, .5), (16, .3), (64, .2))):
        out = np.zeros((n, n))
        for s, w in scales:
            g = rng.random((s, s)); out += np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC)) / 255 * w
        return out
    def save(name, base, var=.18, grain=.08, cracks=False, stripes=False, bricks=False):
        n = noise(); g = rng.random((512, 512)); v = (n - n.mean()) * var * 2 + (g - .5) * grain
        img = np.clip(np.array(base)[None, None, :] * (1 + v[..., None]), 0, 1)
        if cracks:
            c = noise(512, ((8, 1),)); img[np.abs(c - .5) < .012] *= .55
        if stripes:
            for k in range(0, 512, 64): img[k:k + 3, :] *= .6
        if bricks:
            for k in range(0, 512, 32): img[k:k + 3, :] *= .7
            for r in range(16):
                off = 0 if r % 2 else 32
                for c in range(off, 512, 64): img[r * 32:(r + 1) * 32, c:c + 3] *= .7
        Image.fromarray((img * 255).astype(np.uint8)).filter(ImageFilter.SMOOTH).save(os.path.join(TEX, f"{name}.png"))
    save("sand", (.86, .70, .38), .12, .12); save("topsoil", (.42, .33, .24), .2, .1); save("grass", (.33, .48, .22), .2, .15)
    save("rock", (.55, .52, .48), .25, .1, cracks=True); save("darkrock", (.36, .34, .33), .25, .1, cracks=True)
    save("wood", (.55, .36, .2), .1, .05, stripes=True); save("hutwood", (.42, .30, .20), .12, .06, stripes=True)
    save("snow", (.93, .95, .98), .05, .04); save("roof", (.25, .25, .27), .1, .08); save("concrete", (.62, .62, .6), .12, .08)
    save("brick", (.62, .3, .22), .1, .06, bricks=True); save("water", (.18, .42, .62), .15, .05); save("clay", (.62, .42, .28), .18, .1)
    save("metal", (.5, .53, .57), .08, .05); save("asphalt", (.2, .2, .22), .1, .12)

def tex_mat(name, img=None, col=(1, 1, 1)):
    key = name
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(name); m.use_nodes = True; m.diffuse_color = (*col, 1)
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1)
    if img:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, f"{img}.png"))
        nt.links.new(t.outputs[0], b.inputs["Base Color"])
    MATS[key] = m; return m

def col(name_or_rgb):
    """A material: texture name ('sand','rock','wood','brick',...) or an (r,g,b) colour or a named colour."""
    named = {"uniform": (.32, .4, .55), "skin": (.85, .66, .52), "dark": (.12, .1, .08), "metal": (.35, .37, .4), "stove": (.15, .15, .17),
             "guard": (.35, .4, .3), "leaf": (.16, .33, .18), "trunk": (.3, .2, .12), "white": (.92, .92, .92), "black": (.08, .08, .09),
             "red": (.8, .15, .15), "yellow": (.95, .78, .2), "orange": (.95, .5, .15), "blue": (.2, .4, .8), "glass": (.65, .82, .9),
             "light": (1, .85, .45), "gold": (.95, .72, .15), "grey": (.5, .5, .52), "green": (.25, .6, .3), "brown": (.45, .3, .18),
             "denim": (.25, .32, .5), "shirt": (.75, .75, .72), "steel": (.55, .58, .62), "rust": (.55, .3, .18), "pile": (.95, .78, .4)}
    texs = {"sand": (.86, .7, .38), "topsoil": (.42, .33, .24), "grass": (.33, .48, .22), "rock": (.55, .52, .48), "darkrock": (.36, .34, .33),
            "wood": (.55, .36, .2), "hutwood": (.42, .3, .2), "snow": (.93, .95, .98), "roof": (.25, .25, .27), "concrete": (.62, .62, .6),
            "brick": (.62, .3, .22), "water": (.18, .42, .62), "clay": (.62, .42, .28), "metal_t": (.5, .53, .57), "asphalt": (.2, .2, .22)}
    if isinstance(name_or_rgb, str):
        if name_or_rgb in texs: return tex_mat("t_" + name_or_rgb, name_or_rgb.replace("_t", ""), texs[name_or_rgb])
        if name_or_rgb in named: return tex_mat("c_" + name_or_rgb, None, named[name_or_rgb])
        raise KeyError(f"unknown material {name_or_rgb}")
    r, g, b = name_or_rgb; return tex_mat(f"c_{r:.2f}_{g:.2f}_{b:.2f}", None, (r, g, b))

# ---------------- setup ----------------
def setup(sky=(0.55, 0.72, 0.9)):
    global S, TOTAL, sc
    tj = json.load(open(os.path.join(HERE, "timings.json"))); S = tj["sents"]; TOTAL = tj["dur"] + 1.0
    make_textures()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = F(TOTAL)
    sc.render.engine = 'BLENDER_WORKBENCH'; sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.display.render_aa = 'FXAA'
    sh = sc.display.shading
    sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sh.show_shadows = True; sh.shadow_intensity = .45
    sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.cavity_ridge_factor = 1; sh.cavity_valley_factor = 1
    sh.curvature_ridge_factor = .6; sh.curvature_valley_factor = .8
    sh.background_type = 'VIEWPORT'; sh.background_color = sky
    sc.display.light_direction = (.45, -.35, .82); sc.display.shadow_shift = .05
    sc.view_settings.view_transform = 'Standard'
    _camera()

def fcurves(o):
    ad = o.animation_data
    if not ad or not ad.action: return []
    act = ad.action
    if hasattr(act, "fcurves"): return list(act.fcurves)
    out = []
    for layer in act.layers:
        for strip in layer.strips:
            for cb in strip.channelbags: out += list(cb.fcurves)
    return out

def world_uv(obj, tile=2.0):
    me = obj.data; bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv.verify(); mw = obj.matrix_world
    for f in bm.faces:
        n = mw.to_3x3() @ f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            p = mw @ l.vert.co; u, v = [(p.y, p.z), (p.x, p.z), (p.x, p.y)][ax]; l[uv].uv = (u / tile, v / tile)
    bm.to_mesh(me); bm.free()

# ---------------- primitives ----------------
def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); o.location = loc; sc.collection.objects.link(o)
    if parent: o.parent = parent
    return o

def box(name, x0, x1, y0, y1, z0, z1, mat, tile=2.0, parent=None):
    """Axis-aligned box from corner coordinates (metres). mat = material name or colour."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    o = bpy.context.object; o.name = name; o.scale = (x1 - x0, y1 - y0, z1 - z0); bpy.ops.object.transform_apply()
    o.data.materials.append(col(mat) if not isinstance(mat, bpy.types.Material) else mat); world_uv(o, tile)
    if parent: o.parent = parent
    return o

def cyl(name, x, y, z0, z1, r, mat, verts=16, parent=None, rot=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=z1 - z0, location=(x, y, (z0 + z1) / 2))
    o = bpy.context.object; o.name = name; o.data.materials.append(col(mat) if not isinstance(mat, bpy.types.Material) else mat)
    if rot: o.rotation_euler = rot
    if parent: o.parent = parent
    return o

def tube(name, p0, p1, r, mat, verts=12, parent=None):
    """Cylinder between two points (pipes, beams, rails)."""
    a, b = Vector(p0), Vector(p1); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object; o.name = name; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    o.data.materials.append(col(mat));
    if parent: o.parent = parent
    return o

def cone(name, x, y, z0, h, r, mat, parent=None, verts=10):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, depth=h, location=(x, y, z0 + h / 2))
    o = bpy.context.object; o.name = name; o.data.materials.append(col(mat))
    if parent: o.parent = parent
    return o

def sphere(name, x, y, z, r, mat, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=r, location=(x, y, z))
    o = bpy.context.object; o.name = name; o.data.materials.append(col(mat))
    if parent: o.parent = parent
    return o

def cut(target, x0, x1, y0, y1, z0, z1):
    """Carve a box-shaped hole out of an object (tunnels, rooms, shafts)."""
    c = box("_cutter", x0, x1, y0, y1, z0, z1, "dark")
    m = target.modifiers.new("b", 'BOOLEAN'); m.object = c; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = target; bpy.ops.object.modifier_apply(modifier="b"); bpy.data.objects.remove(c)

def ground_cutaway(x0=-200, x1=300, depth=90, layers=(("grass", .15), ("topsoil", .85), ("sand", None)), holes=(), hole_depth=.7,
                   strata=(-3.2, -5.5, -12.5, -16, -22), strata_col=(.72, .56, .29), front=True):
    """The classic cutaway: ground sliced at y=0 (camera looks from -y). holes = [(x0,x1,z0,z1), ...] carved into the cut face
    hole_depth metres deep, with a rock back wall. Returns the FRONT empty (the front half; drop it away to reveal the cut)."""
    z = 0.0; backs = []
    for k, (mat, th) in enumerate(layers):
        zb = -depth if th is None else z - th
        backs.append(box(f"ground_{mat}", x0, x1, 0, 200, zb, z, mat, tile=3)); z = zb
    for g in backs:
        zs = [v[2] for v in g.bound_box]; gz0, gz1 = min(zs), max(zs)
        for (hx0, hx1, hz0, hz1) in holes:
            if hz1 > gz0 and hz0 < gz1: cut(g, hx0, hx1, -1, hole_depth, hz0, max(hz1, gz1 + .5) if hz1 >= -0.01 else hz1)
        world_uv(g, 3)
    for (hx0, hx1, hz0, hz1) in holes:
        box("hole_back", hx0, hx1, hole_depth - .02, hole_depth, hz0, min(hz1, 0), "rock", tile=1.5)
    for zz in strata:
        if zz > -depth: box(f"strata{zz}", x0, x1, -.02, 0, zz, zz + .35, strata_col, tile=3)
    fr = empty("FRONT")
    if front:
        z = 0.0
        for mat, th in layers:
            zb = -depth if th is None else z - th; box(f"front_{mat}", x0, x1, -200, 0, zb, z, mat, tile=3, parent=fr); z = zb
    return fr

def drop_front(fr, t0, t1=None):
    """The front half of the ground slides down and away, revealing the cut."""
    t1 = t1 or t0 + 1.4
    key(fr, "location", t0, (0, 0, 0)); key(fr, "location", t1, (0, -40, -140)); show(fr, None, t1 + .1)

def person(name, mat="uniform", parent=None, pose="stand", skin="skin", hat=True):
    root = empty(name, (0, 0, 0), parent)
    def part(n, x0, x1, y0, y1, z0, z1, m): return box(f"{name}_{n}", x0, x1, y0, y1, z0, z1, m, tile=10, parent=root)
    if pose == "stand":
        part("legL", -.13, -.01, -.1, .1, 0, .85, mat); part("legR", .01, .13, -.1, .1, 0, .85, mat)
        part("body", -.2, .2, -.13, .13, .85, 1.45, mat); part("head", -.12, .12, -.12, .12, 1.48, 1.74, skin)
        part("armL", -.28, -.2, -.08, .08, .85, 1.42, mat); part("armR", .2, .28, -.08, .08, .85, 1.42, mat)
        if hat: part("cap", -.13, .13, -.13, .13, 1.7, 1.8, mat)
    elif pose == "sit":
        part("legs", -.13, .13, -.1, .45, .4, .55, mat); part("shins", -.13, .13, .35, .5, 0, .45, mat)
        part("body", -.2, .2, -.13, .13, .55, 1.15, mat); part("head", -.12, .12, -.12, .12, 1.18, 1.44, skin)
    else:  # prone, head toward +x
        part("legs", -.95, -.1, -.14, .14, 0, .22, mat); part("body", -.1, .55, -.2, .2, 0, .3, mat)
        part("head", .58, .82, -.12, .12, .05, .3, skin); part("arms", .55, .95, -.2, .2, .02, .12, mat)
    return root

def tree(name, x, y, s=1.0, parent=None):
    r = empty(name, (x, y, 0), parent)
    cyl(name + "_t", 0, 0, 0, 2.2 * s, .25 * s, "trunk", 8, parent=r)
    cone(name + "_c1", 0, 0, 1.6 * s, 4.5 * s, 1.8 * s, "leaf", parent=r); cone(name + "_c2", 0, 0, 3.6 * s, 3.8 * s, 1.3 * s, "leaf", parent=r)
    return r

def forest(x0, x1, y0, y1, n, seed=4, parent=None, smin=.9, smax=1.4):
    rnd = random.Random(seed)
    for i in range(n): tree(f"tree_{seed}_{i}", rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(smin, smax), parent)

def hut(name, x, y, length=12, width=6, height=3, wall="hutwood", roof="roof", parent=None, cut_open=False, windows=True):
    """Simple building with a pitched roof. cut_open=True = only the back half (y>=0) for cutaway shots."""
    r = empty(name, (x, y, 0), parent); y0 = 0 if cut_open else -width / 2
    box(name + "_floor", -length / 2, length / 2, (.7 if cut_open else y0), width / 2, 0, .5, wall, parent=r)
    box(name + "_wallB", -length / 2, length / 2, width / 2 - .2, width / 2, .5, height, wall, parent=r)
    if not cut_open: box(name + "_wallF", -length / 2, length / 2, -width / 2, -width / 2 + .2, .5, height, wall, parent=r)
    box(name + "_wallL", -length / 2, -length / 2 + .2, y0, width / 2, .5, height, wall, parent=r)
    box(name + "_wallR", length / 2 - .2, length / 2, y0, width / 2, .5, height, wall, parent=r)
    for s in (-1, 1):
        if cut_open and s < 0: continue
        bpy.ops.mesh.primitive_cube_add(size=1); rf = bpy.context.object; rf.name = name + f"_roof{s}"
        rf.scale = (length + .6, width / 2 / math.cos(.45) + .2, .2); rf.rotation_euler = (-s * .45, 0, 0)
        rf.location = (0, s * width / 4, height + width / 4 * math.tan(.45)); rf.data.materials.append(col(roof)); rf.parent = r
    if windows and not cut_open:
        for k in range(int(length // 3)):
            wx = -length / 2 + 1.5 + k * 3; box(name + f"_win{k}", wx - .5, wx + .5, -width / 2 - .02, -width / 2 + .05, 1.4, 2.2, "light", parent=r)
    return r

def ladder(name, x, y, z0, z1, parent=None):
    r = empty(name, (x, y, 0), parent)
    for dx in (-.35, .35): box(f"{name}_s{dx}", dx - .05, dx + .05, -.05, .05, z0, z1, "wood", tile=1, parent=r)
    z = z0 + .3
    while z < z1 - .1: box(f"{name}_r{z:.1f}", -.35, .35, -.04, .04, z, z + .07, "wood", tile=1, parent=r); z += .55
    return r

def tower(name, x, y, parent=None, guard=True):
    r = empty(name, (x, y, 0), parent)
    for dx in (-1.2, 1.2):
        for dy in (-1.2, 1.2): box(f"{name}_leg{dx}{dy}", dx - .12, dx + .12, dy - .12, dy + .12, 0, 6, "wood", tile=1, parent=r)
    box(f"{name}_cab", -1.6, 1.6, -1.6, 1.6, 6, 8, "hutwood", parent=r); box(f"{name}_roof", -1.9, 1.9, -1.9, 1.9, 8, 8.4, "roof", parent=r)
    box(f"{name}_win", -1.62, 1.62, -1.62, 1.62, 7, 7.6, "dark", parent=r)
    if guard: g = person(f"{name}_guard", "guard", r); g.location = (0, 0, 6.2)
    return r

def mountain(name, x, y, height, radius, mat="rock", snow_cap=True, parent=None, verts=9):
    """Low-poly mountain (cone). For a mountain you tunnel THROUGH in a cutaway, build it as boxes/cones on the back half."""
    m = cone(name, x, y, 0, height, radius, mat, parent, verts)
    if snow_cap: cone(name + "_snow", x, y, height * .72, height * .28, radius * .28, "snow", parent, verts)
    return m

def prism(name, pts, y0, y1, mat, tile=4, parent=None):
    """Extrude a 2D outline (list of (x, z) points, counter-clockwise) between y0 and y1. Great for mountain profiles,
    hills, dams, ship hulls seen from the side."""
    import bmesh as _bm
    me = bpy.data.meshes.new(name); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    bm = _bm.new(); front = [bm.verts.new((x, y0, z)) for x, z in pts]; back = [bm.verts.new((x, y1, z)) for x, z in pts]
    bm.faces.new(front[::-1]); bm.faces.new(back)
    n = len(pts)
    for i in range(n): bm.faces.new((front[i], front[(i + 1) % n], back[(i + 1) % n], back[i]))
    _bm.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o.data.materials.append(col(mat)); world_uv(o, tile)
    if parent: o.parent = parent
    return o

def cut_cyl(target, axis, c1, c2, r, a0, a1, verts=32):
    """Carve a round tunnel: axis 'x' -> centre (y=c1, z=c2) from x=a0..a1; axis 'y' -> centre (x=c1, z=c2) from y=a0..a1."""
    if axis == "x": loc, rot = ((a0 + a1) / 2, c1, c2), (0, math.pi / 2, 0)
    else: loc, rot = (c1, (a0 + a1) / 2, c2), (math.pi / 2, 0, 0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=abs(a1 - a0), location=loc, rotation=rot)
    cc = bpy.context.object
    m = target.modifiers.new("b", 'BOOLEAN'); m.object = cc; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = target; bpy.ops.object.modifier_apply(modifier="b"); bpy.data.objects.remove(cc)

def _xcyl(name, x0, x1, y, z, r, mat, verts=24, parent=None):
    """Cylinder lying along the x axis (pipes, machines, tunnel linings, train cars)."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=x1 - x0, location=((x0 + x1) / 2, y, z), rotation=(0, math.pi / 2, 0))
    o = bpy.context.object; o.name = name; bpy.ops.object.transform_apply(); o.data.materials.append(col(mat)); world_uv(o, 2)
    if parent: o.parent = parent
    return o

def spin(o, t0, t1, turns_per_sec=1.0, axis=0):
    """Rotate an object continuously (cutter heads, wheels, fans)."""
    r = list(o.rotation_euler); o.keyframe_insert("rotation_euler", index=axis, frame=F(t0))
    r[axis] += 2 * math.pi * turns_per_sec * (t1 - t0); o.rotation_euler = r; o.keyframe_insert("rotation_euler", index=axis, frame=F(t1))
    for fc in fcurves(o):
        if fc.data_path == "rotation_euler":
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

def train(name, cars=4, color="red", stripe="white", parent=None):
    """A simple train pointing +x, wheels at z=0, ~3.6 m tall. Returns the root empty."""
    r = empty(name, (0, 0, 0), parent)
    for k in range(cars):
        x0 = -k * 26.5
        box(f"{name}_car{k}", x0 - 25, x0, -1.5, 1.5, .8, 4.1, color, tile=10, parent=r)
        box(f"{name}_str{k}", x0 - 25, x0, -1.52, 1.52, 2.6, 2.9, stripe, tile=10, parent=r)
        box(f"{name}_win{k}", x0 - 24, x0 - 1, -1.53, 1.53, 3.0, 3.6, "glass", tile=10, parent=r)
    box(f"{name}_nose", 0, 3, -1.4, 1.4, .8, 3.2, color, tile=10, parent=r)
    return r

xcyl = None  # set below
# ---------------- animation ----------------
def key(o, path, t, val, interp='BEZIER'):
    setattr(o, path, val); o.keyframe_insert(data_path=path, frame=F(t))
    for fc in fcurves(o):
        if fc.data_path == path:
            for kp in fc.keyframe_points:
                if int(kp.co[0]) == F(t): kp.interpolation = interp

def move(o, t0, p0, t1, p1, ease=True):
    o.location = p0; o.keyframe_insert("location", frame=F(t0)); o.location = p1; o.keyframe_insert("location", frame=F(t1))
    for fc in fcurves(o):
        if fc.data_path == "location":
            for kp in fc.keyframe_points:
                if F(t0) <= kp.co[0] <= F(t1): kp.interpolation = 'SINE' if ease else 'LINEAR'; kp.easing = 'EASE_IN_OUT'

def show(o, t_on=None, t_off=None):
    """Visible from t_on (None = from the start) until t_off (None = to the end). Applies to children too."""
    for x in [o] + list(o.children_recursive):
        x.hide_render = t_on is not None and t_on > 0; x.keyframe_insert("hide_render", frame=1)
        if t_on is not None and t_on > 0: x.hide_render = False; x.keyframe_insert("hide_render", frame=F(t_on))
        if t_off is not None: x.hide_render = True; x.keyframe_insert("hide_render", frame=F(t_off))
        for fc in fcurves(x):
            if fc.data_path == "hide_render":
                for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

def cover(name, x0, x1, z0, z1, axis, t0, t1, mat="sand", y0=-.05, y1=.72):
    """'Dig' animation: a block that hides part of a hole and shrinks away. axis: 'x' (reveals left->right),
    '-x' (right->left), 'down' (top->bottom), 'up' (bottom->top)."""
    o = box(name, x0, x1, y0, y1, z0, z1, mat, tile=3)
    px = {"x": x1, "-x": x0}.get(axis, (x0 + x1) / 2); pz = {"down": z0, "up": z1}.get(axis, (z0 + z1) / 2)
    sc.cursor.location = (px, (y0 + y1) / 2, pz)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.origin_set(type='ORIGIN_CURSOR'); o.select_set(False)
    i = 0 if axis in ("x", "-x") else 2; s = [1, 1, 1]
    o.scale = s; o.keyframe_insert("scale", frame=F(t0)); s[i] = .001; o.scale = s; o.keyframe_insert("scale", frame=F(t1))
    for fc in fcurves(o):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    show(o, None, t1 + .05); return o

def grow(o, t0, t1, axis=2):
    """Object grows from nothing along an axis (0=x,1=y,2=z) around its origin."""
    s = list(o.scale); s0 = s.copy(); s0[axis] = .001
    o.scale = s0; o.keyframe_insert("scale", frame=F(t0)); o.scale = s; o.keyframe_insert("scale", frame=F(t1))

def bob(o, t0, t1, amp=.12, speed=7):
    for fr in range(F(t0), F(t1) + 1, 3):
        o.location.z = abs(math.sin((fr / FPS) * speed)) * amp; o.keyframe_insert("location", index=2, frame=fr)

def pulse_scale(o, t0, t1, smin=.3, smax=2.5, period=.7):
    for fr in range(F(t0), F(t1) + 1, 2):
        ph = ((fr / FPS) / period) % 1.0; o.scale = (smin + ph * (smax - smin),) * 3; o.keyframe_insert("scale", frame=fr)

# ---------------- camera ----------------
def _camera():
    global cam, cam_d, tgt
    cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("CAM", cam_d); sc.collection.objects.link(cam); sc.camera = cam
    cam_d.clip_start = .1; cam_d.clip_end = 3000; cam_d.sensor_fit = 'VERTICAL'; cam_d.sensor_height = 24
    tgt = empty("TARGET"); c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'

def shot(t0, loc0, look0, t1, loc1, look1, lens=26, lens1=None):
    """One camera shot from t0 to t1: smooth move from (loc0 looking at look0) to (loc1 looking at look1); hard cut to the next shot."""
    for t, loc, look, ln in ((t0, loc0, look0, lens), (t1, loc1, look1, lens1 or lens)):
        cam.location = loc; cam.keyframe_insert("location", frame=F(t)); tgt.location = look; tgt.keyframe_insert("location", frame=F(t))
        cam_d.lens = ln; cam_d.keyframe_insert("lens", frame=F(t))
    if t0 > .05: CUTS.append(t0)

def _finish_camera():
    for o in (cam, tgt, cam_d):
        for fc in fcurves(o):
            kps = sorted(fc.keyframe_points, key=lambda k: k.co[0])
            for i, kp in enumerate(kps):
                if i % 2 == 0: kp.interpolation = 'SINE'; kp.easing = 'EASE_IN_OUT'
                else: kp.interpolation = 'CONSTANT'

ANCHORS = {}
def anchor(name, loc): ANCHORS[name] = empty("A_" + name, loc)

# ---------------- finish ----------------
def finish():
    _finish_camera()
    def animated(o):
        while o:
            if o.animation_data and o.animation_data.action: return True
            o = o.parent
        return False
    statics = [o for o in bpy.data.objects if o.type == 'MESH' and not animated(o) and not any(m.type == 'ARRAY' for m in o.modifiers)]
    if len(statics) > 1:
        bpy.ops.object.select_all(action='DESELECT')
        for o in statics:
            mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; o.select_set(True)
        bpy.context.view_layer.objects.active = statics[0]; bpy.ops.object.join(); bpy.context.object.name = "MERGED_static"
    sc.frame_set(1)
    json.dump({"cuts": sorted(CUTS), "total": TOTAL, "fps": FPS, "objects": len(bpy.data.objects)}, open(os.path.join(HERE, "scene_meta.json"), "w"))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "scene.blend"))
    print("scene saved,", len(bpy.data.objects), "objects,", sc.frame_end, "frames")

xcyl = _xcyl

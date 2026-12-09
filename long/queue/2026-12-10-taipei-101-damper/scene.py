import math, random
import bpy
import kit3d as K
from kit3d import T, TE, W, WE
K.setup(sky=(0.60, 0.76, 0.93))

GLASS = (0.30, 0.52, 0.54)
GLASS2 = (0.22, 0.40, 0.44)

def frustum(name, x, y, z0, z1, hw0, hw1, mat, parent=None):
    """Square block that changes width from hw0 (bottom half-width) to hw1 (top half-width)."""
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=hw0 * math.sqrt(2), radius2=hw1 * math.sqrt(2), depth=z1 - z0,
                                    location=(x, y, (z0 + z1) / 2), rotation=(0, 0, math.pi / 4))
    o = bpy.context.object; o.name = name; bpy.ops.object.transform_apply()
    o.data.materials.append(K.col(mat)); K.world_uv(o, 4)
    if parent: o.parent = parent
    return o

def wave(o, t0, t1, amp0, amp1=None, period=2.4, idx=1, phase=0.0, step=3):
    """Rotate an object back and forth (sway / pendulum) around one axis, amplitude in degrees."""
    amp1 = amp0 if amp1 is None else amp1
    f0, f1 = K.F(t0), K.F(t1)
    for fr in range(f0, f1 + 1, step):
        u = (fr - f0) / max(1, f1 - f0); a = amp0 + (amp1 - amp0) * u
        ramp = min(1.0, (fr - f0) / 20.0)
        o.rotation_euler[idx] = math.radians(a) * ramp * math.sin(2 * math.pi * ((fr - f0) / K.FPS / period + phase))
        o.keyframe_insert("rotation_euler", index=idx, frame=fr)
    o.rotation_euler[idx] = 0; o.keyframe_insert("rotation_euler", index=idx, frame=f1 + 4)

# ================= SET A: the whole tower + its foundations (x = 0, real metres) =================
front = K.ground_cutaway(x0=-400, x1=400, depth=90, layers=(("grass", .3), ("topsoil", 3), ("clay", 52), ("darkrock", None)),
                         strata=(-14, -27, -40), strata_col=(.55, .40, .27))
for (x0, x1, y0, y1) in ((-3000, 3000, 200, 4000), (-3000, -400, -200, 200), (400, 3000, -200, 200), (-3000, 3000, -4000, -200)):
    K.box(f"plain{x0}{y0}", x0, x1, y0, y1, -1, 0, "grass", tile=8)
tower = K.empty("TOWER", (0, 0, 0))
frustum("t_base", 0, 0, 0, 100, 30, 24, GLASS, tower)
for k in range(8):
    z = 100 + k * 34
    frustum(f"t_mod{k}", 0, 0, z, z + 34, 21, 27, GLASS, tower)
    K.box(f"t_band{k}", -21.6, 21.6, -21.6, 21.6, z, z + 1.2, GLASS2, tile=6, parent=tower)
frustum("t_top1", 0, 0, 372, 398, 17, 14, GLASS, tower)
K.box("t_top2", -10, 10, -10, 10, 398, 425, GLASS2, tile=6, parent=tower)
K.box("t_top3", -6, 6, -6, 6, 425, 440, GLASS, tile=6, parent=tower)
K.cyl("t_spire", 0, 0, 440, 482, 2.4, "steel", 12, parent=tower)
K.cone("t_tip", 0, 0, 482, 26, 1.4, "steel", parent=tower)
K.box("mall", 40, 150, -20, 70, 0, 28, "concrete", tile=6)
# foundations in the cut face
K.box("raft", -32, 32, -2.2, 30, -4.5, 0, "concrete", tile=3)
piles = []
for i in range(15):
    x = -28 + i * 4
    piles.append(K.cyl(f"pile{i}", x, -1.0, -55, -4.5, 1.0, (.85, .85, .82), 10))
# city + hills behind
rnd = random.Random(7)
for i in range(70):
    x = rnd.uniform(-900, 900); y = rnd.uniform(110, 1100)
    if abs(x) < 170 and y < 300: continue
    w = rnd.uniform(20, 45); h = rnd.uniform(18, 95)
    K.box(f"city{i}", x - w / 2, x + w / 2, y - w / 2, y + w / 2, 0, h, rnd.choice(["concrete", "grey", "white", (.7, .66, .6)]), tile=6)
for i, (x, y, h, r) in enumerate([(-900, 2200, 380, 700), (-100, 2500, 460, 800), (800, 2300, 400, 700), (1700, 2000, 330, 600), (-1700, 2000, 300, 600)]):
    K.mountain(f"hill{i}", x, y, h, r, "grass", snow_cap=False, verts=11)
K.anchor("t_top", (0, 0, 508)); K.anchor("t_base", (0, 0, 0)); K.anchor("t_name", (0, 0, 300))
K.anchor("piles", (0, -1, -30)); K.anchor("bedrock", (-150, 0, -70)); K.anchor("t_mid", (0, -25, 250))
K.anchor("windA", (-150, -60, 330))
# wind streaks (sentences 2 and 5)
streaks = []
for i in range(14):
    s = K.box(f"streak{i}", -18, 18, -.6, .6, -.6, .6, "white", tile=10); streaks.append(s)

# ================= SET B: the damper room, floors 87 to 92 (x = 3000, real metres) =================
BX, BY = 3000, 4
K.box("b_floor", 2986, 3014, -14, 14, -1, 0, "concrete", tile=3)
K.box("b_back", 2986, 3014, 13, 14, 0, 22, "concrete", tile=3)
for k in range(6):
    K.box(f"b_win{k}", 2988 + k * 4.4, 2991.5 + k * 4.4, 12.9, 13.0, 9.5, 20, "glass", tile=3)
for xs in ((2985, 2986), (3014, 3015)):
    K.box(f"b_side{xs[0]}", xs[0], xs[1], -1, 14, 0, 22, "concrete", tile=3)
    for k in range(1, 5):
        K.box(f"b_line{xs[0]}{k}", xs[0] - .02, xs[1] + .02, -1.02, 14, 4.2 * k - .12, 4.2 * k + .12, "dark", tile=3)
K.box("b_ceiling", 2985, 3015, -3, 14, 21, 22.5, "concrete", tile=3)
K.box("b_frame", BX - 4, BX + 4, BY - 4, BY + 4, 20.2, 21, "steel", tile=2)
# viewing balcony (back wall) with visitors
K.box("b_balcony", 2988, 3012, 9.2, 13, 8.0, 8.4, "concrete", tile=2)
K.box("b_rail", 2988, 3012, 9.2, 9.35, 8.4, 9.5, "glass", tile=2)
tourists = []
for k in range(7):
    p = K.person(f"tourist{k}", ["red", "blue", "orange", "green", "denim", "yellow", "white"][k], hat=False)
    p.location = (2991 + k * 3.1, 10.2 + (k % 2) * .9, 8.4); tourists.append(p)
for k in range(3):
    p = K.person(f"visitor{k}", ["blue", "red", "green"][k], hat=False); p.location = (2993 + k * 5.5, 10.5, 0)
# pendulum: pivot under the ceiling, ball 13 m below it
piv = K.empty("PIVOT", (BX, BY, 21))
L, R = 13.0, 2.75
n = 41; th = 2 * R / n
for i in range(n):
    zc = -R + th * (i + .5)
    r = max(.35, math.sqrt(max(0.0, R * R - zc * zc)) * 1.02)
    K.cyl(f"plate{i}", 0, 0, -L + zc - th / 2, -L + zc + th / 2, r, "gold" if i % 2 else (.82, .6, .12), 32, parent=piv)
for k in range(8):
    a = k * math.pi / 4
    K.tube(f"cable{k}", (2.2 * math.cos(a), 2.2 * math.sin(a), -.5), (1.3 * math.cos(a), 1.3 * math.sin(a), -L + 2.4), .12, "steel", 8, parent=piv)
K.cyl("pin", 0, 0, -L - R - 1.0, -L - R + .1, .35, "steel", 12, parent=piv)
# bumper ring on a pedestal
K.cyl("pedestal", BX, BY, 0, 4.1, 3.4, "grey", 32)
bpy.ops.mesh.primitive_torus_add(major_radius=2.55, minor_radius=.25, location=(BX, BY, 4.5), major_segments=40, minor_segments=10)
ring = bpy.context.object; ring.name = "bumper_ring"; ring.data.materials.append(K.col("red"))
K.anchor("ball", (BX, BY - 2.8, 8)); K.anchor("ball_l", (BX - R, BY - 3, 8)); K.anchor("ball_r", (BX + R, BY - 3, 8))
K.anchor("f87", (2990, -3, 0.1)); K.anchor("f92", (2990, -3, 21)); K.anchor("cable", (BX - 1.8, BY, 15))
K.anchor("ring", (BX - 2.6, BY - 1, 4.6)); K.anchor("tourists", (2994.1, 11.1, 10.2))

# ================= SET C: mega columns (x = 6000, real metres, one chunk of the tower) =================
K.box("c_ground", 5800, 6200, -200, 200, -1, 0, "asphalt", tile=6)
for k in range(6):
    K.box(f"c_slab{k}", 5975, 6025, -25, 25, 4.2 * k - .35, 4.2 * k, "concrete", tile=4)
megas = []
for s in (-1, 1):
    for o in (-8.5, 8.5):
        megas.append(K.box(f"mega_y{s}{o}", 6000 + o - 1.5, 6000 + o + 1.5, s * 22.6 - 1.2, s * 22.6 + 1.2, 0, 22, "orange", tile=3))
        megas.append(K.box(f"mega_x{s}{o}", 6000 + s * 22.6 - 1.2, 6000 + s * 22.6 + 1.2, o - 1.5, o + 1.5, 0, 22, "orange", tile=3))
for i in range(4):
    for j in range(4):
        K.box(f"core{i}{j}", 5993 + i * 4.2, 5994 + i * 4.2, -6.5 + j * 4.2, -5.5 + j * 4.2, 0, 22, "steel", tile=2)
for p in range(4):
    w = K.person(f"cworker{p}", "orange"); w.location = (5985 + p * 7, -20, 0)
K.anchor("mega", (5991.5, -23.8, 14)); K.anchor("core", (6000, -6, 18))

# ================= SET D: how the damper works, simple diagram (x = 9000) =================
K.box("d_ground", 8800, 9200, -200, 200, -1, 0, "grass", tile=6)
tw2 = K.empty("TOWER2", (9000, 0, 0))
K.box("d_back", -9, 9, 4, 5, 0, 120, GLASS, tile=6, parent=tw2)
for s in (-1, 1): K.box(f"d_side{s}", s * 9 - .5, s * 9 + .5, -4, 5, 0, 120, GLASS2, tile=6, parent=tw2)
K.box("d_roof", -9.5, 9.5, -4, 5, 120, 121.5, GLASS2, tile=6, parent=tw2)
for k in range(1, 12): K.box(f"d_fl{k}", -8.5, 8.5, -4, 4, k * 10 - .3, k * 10, "white", tile=6, parent=tw2)
piv2 = K.empty("PIVOT2", (0, 0, 119), tw2)
K.tube("d_cable", (0, 0, 0), (0, 0, -7), .15, "steel", 8, parent=piv2)
K.sphere("d_ball", 0, 0, -10.5, 4.0, "gold", parent=piv2)
arrows = K.empty("ARROWS", (0, 0, 0))
for i, z in enumerate((40, 70, 100)):
    K.tube(f"arr_s{i}", (8930, -8, z), (8950, -8, z), .7, "white", 10, parent=arrows)
    c = K.cone(f"arr_h{i}", 8952, -8, z - 2.5, 5, 2.0, "white", parent=arrows, verts=12)
    c.rotation_euler = (0, math.pi / 2, 0); c.location = (8952, -8, z)
K.anchor("d_wind", (8945, -8, 108)); K.anchor("d_top", (9009, 0, 121)); K.anchor("d_ball", (9000, -4, 109))

# ================= camera =================
K.shot(0, (BX - 3, BY - 30, 3), (BX, BY, 8.5), T(1) - .1, (BX - 2, BY - 22, 4), (BX, BY, 9), 24)
K.shot(T(1), (120, -900, 200), (0, 0, 250), T(2) - .1, (70, -830, 190), (0, 0, 250), 30)
K.shot(T(2), (150, -470, 390), (0, 0, 330), T(3) - .1, (120, -430, 370), (0, 0, 330), 28)
K.shot(T(3), (0, -82, -20), (0, 0, -26), T(4) - .1, (0, -70, -22), (0, 0, -27), 24)
K.shot(T(4), (5945, -75, 15), (6000, 0, 11), T(5) - .1, (5960, -64, 17), (6000, 0, 11), 26)
K.shot(T(5), (200, -860, 240), (0, 0, 250), T(6) - .1, (150, -810, 235), (0, 0, 250), 30)
K.shot(T(6), (BX + 6, BY - 28, 6), (BX, BY, 10), T(7) - .1, (BX + 3, BY - 21, 7), (BX, BY, 9.5), 26)
K.shot(T(7), (BX - 1, BY - 15, 8.5), (BX, BY, 8), T(8) - .1, (BX, BY - 12.5, 8.2), (BX, BY, 8), 26)
K.shot(T(8), (2998, -46, 11), (BX, BY, 11), T(9) - .1, (3000, -42, 11), (BX, BY, 11), 24)
K.shot(T(9), (8988, -235, 66), (8988, 0, 64), T(10) - .1, (8988, -215, 64), (8988, 0, 64), 30)
K.shot(T(10), (8982, -215, 70), (8988, 0, 66), T(11) - .1, (8986, -200, 68), (8988, 0, 66), 30)
K.shot(T(11), (BX, BY - 26, 8), (BX, BY, 9), T(12) - .1, (BX, BY - 22, 8), (BX, BY, 9), 26)
K.shot(T(12), (BX - 4, BY - 13, 6.5), (BX, BY, 5), T(13) - .1, (BX - 2, BY - 11, 6.5), (BX, BY, 5), 26)
K.shot(T(13), (2989, -3, 10.5), (2999, 8, 9), T(14) - .1, (2990, -1.5, 10.3), (2999, 8, 9), 18)
K.shot(T(14), (-150, -950, 300), (0, 0, 260), K.TOTAL, (-185, -1010, 320), (0, 0, 260), 30)

# ================= animation =================
# ball sways gently in calm air; big swings in the typhoon (1 m) and at the bumper limit (1.5 m)
deg = lambda d: math.degrees(math.atan(d / L))
wave(piv, 0, T(1) - .1, 1.2, period=3.0)
wave(piv, T(6), T(9) - .1, .8, period=3.0)
wave(piv, T(11), T(12) - .1, 1.0, deg(1.0), period=2.6)
wave(piv, T(12), T(13) - .1, deg(1.5), period=2.6, phase=.25)
wave(piv, T(13), T(14) - .1, .6, period=3.0)
# tower: shakes in the earthquake, sways in the wind
qt = W(2, "earthquakes")
for k, fr in enumerate(range(K.F(qt), K.F(min(qt + 1.6, TE(2) + .3)), 2)):
    tower.location.x = (2.2 if k % 2 else -2.2) * (1 - k / 25); tower.keyframe_insert("location", index=0, frame=fr)
tower.location.x = 0; tower.keyframe_insert("location", index=0, frame=K.F(TE(2) + .5))
wave(tower, T(5), T(6) - .1, .9, period=2.8)
# diagram: tower leans one way, ball swings the other way; then sway gets smaller
wave(tw2, T(9), T(10) - .1, 2.5, period=3.0)
wave(piv2, T(9), T(10) - .1, -9.0, period=3.0)
wave(tw2, T(10), T(11) - .1, 2.5, 1.5, period=3.0)
wave(piv2, T(10), T(11) - .1, -9.0, -6.0, period=3.0)
K.show(arrows, T(9), T(11))
for t0 in (T(9), T(9) + 1.6, T(9) + 3.2, T(9) + 4.8, T(9) + 6.4, T(9) + 8.0):
    if t0 < T(11): K.move(arrows, t0, (0, 0, 0), min(t0 + 1.55, T(11)), (35, 0, 0), ease=False)
# piles appear one by one
w3 = W(3, "three")
for i, p in enumerate(piles): K.show(p, w3 + i * .1)
K.drop_front(front, T(3) - .05, T(3) + 1.0)
# mega columns appear in pairs
wm = W(4, "eight")
for i, m in enumerate(megas): K.show(m, wm + (i // 2) * .25)
# wind streaks across the tower
for i, s in enumerate(streaks):
    rr = random.Random(i); z = rr.uniform(150, 470); y = rr.uniform(-90, -40); off = rr.uniform(0, 1.2)
    K.show(s, T(2), T(6))
    for (a, b) in ((T(2), T(3)), (T(5), T(6))):
        t = a + off
        while t < b:
            K.move(s, t, (-320, y, z), min(t + 1.3, b), (320, y, z), ease=False); t += 1.35
    s.location = (-2000, y, z); s.keyframe_insert("location", frame=K.F(T(3)) + 1); s.keyframe_insert("location", frame=K.F(T(5)) - 1)
K.finish()

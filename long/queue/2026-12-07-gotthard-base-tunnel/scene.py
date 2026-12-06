import math
import kit3d as K
from kit3d import T, TE, W, WE
K.setup(sky=(0.58, 0.74, 0.92))

# ================= SET A: the Alps in cross-section (x = 0..570 at 1 unit = 100 m) =================
prof = [(-300, -60), (900, -60), (900, 0), (600, 0), (575, 2), (555, 8), (520, 12), (480, 20), (440, 16), (400, 24), (360, 19),
        (330, 29), (300, 22), (260, 25), (220, 17), (180, 21), (140, 13), (100, 15), (60, 7), (30, 2), (0, 0), (-300, 0)]
alps = K.prism("alps_back", prof, 0, 220, "rock", tile=6)
K.cut(alps, 0, 570, -1, .7, 0, 1.6)
K.box("tunnel_back", 0, 570, .68, .7, 0, 1.6, "darkrock", tile=2)
front = K.empty("FRONT")
K.prism("alps_front", prof, -220, 0, "rock", tile=6, parent=front)
for x0, x1 in ((-300, 2), (568, 900)):
    K.box(f"valley{x0}", x0, x1, -220, 220, -.4, .02, "grass", tile=4)
peaks = [(80, 70, 48, 30), (190, 90, 62, 38), (300, 120, 75, 45), (420, 80, 60, 40), (510, 140, 55, 36), (240, 190, 70, 50), (380, 200, 66, 46), (130, 170, 50, 34)]
for i, (x, y, h, r) in enumerate(peaks): K.mountain(f"peak{i}", x, y, h, r)
for i, (x, y, h, r) in enumerate([(150, -80, 50, 30), (330, -60, 66, 40), (470, -90, 52, 34)]): K.mountain(f"fpeak{i}", x, y, h, r, parent=front)
K.forest(-120, -10, 20, 200, 60, seed=1); K.forest(580, 700, 20, 200, 60, seed=2)
K.anchor("peak", (330, 0, 29)); K.anchor("tun_peak", (330, 0, .8)); K.anchor("tun_start", (2, 0, .8)); K.anchor("tun_end", (568, 0, .8))
K.anchor("tun_mid", (285, 0, .8)); K.anchor("over", (200, 0, 21))

# ================= SET B: the boring machine (real metres, around x = 3000) =================
rockB = K.box("rockB", 2850, 3300, 0, 80, -45, 60, "darkrock", tile=5)
K.cut_cyl(rockB, "x", 0, 0, 4.75, 2850, 3110)
K.box("floorB", 2850, 3110, -4.6, 0, -4.75, -3.6, "concrete", tile=3)
tbm = K.empty("TBM", (0, 0, 0))
K._xcyl("tbm_shield", 3096, 3110, 0, 0, 4.6, "yellow", 32, tbm)
head = K.empty("HEAD", (3110.4, 0, 0), tbm)
K._xcyl("head_disc", -.4, .4, 0, 0, 4.75, "orange", 32, head)
for k in range(8):
    a = k * math.pi / 4; s = K.box(f"spoke{k}", .35, .55, -.25, .25, 0, 4.6, "dark", tile=1, parent=head); s.rotation_euler = (a, 0, 0)
    for j in range(4):
        rr = 1.2 + j * 1.0; K.box(f"tooth{k}_{j}", .5, .75, -.12, .12, rr - .12, rr + .12, "steel", tile=1, parent=head).rotation_euler = (a + .3, 0, 0)
for k, (x0, x1) in enumerate(((3060, 3094), (3024, 3058), (2988, 3022), (2952, 2986))):
    K.box(f"gantry{k}_top", x0, x1, -3.2, 3.2, 1.6, 2.0, "yellow", tile=2, parent=tbm)
    for xx in (x0 + .5, x1 - .9):
        for yy in (-3.2, 2.8): K.box(f"gantry{k}_leg{xx}{yy}", xx, xx + .4, yy, yy + .4, -3.6, 1.6, "yellow", tile=1, parent=tbm)
    K.box(f"gantry{k}_box", x0 + 4, x1 - 4, -2.2, 1.0, -1.2, 1.6, "grey", tile=2, parent=tbm)
belt = K.box("belt", 2850, 3096, 2.0, 3.0, -2.4, -2.2, "black", tile=2)
for k in range(5): p = K.person(f"worker{k}", "orange"); p.location = (2995 + k * 17, -2.2 - (k % 2) * .9, -3.6)
rocks = []
for k in range(26):
    r = K.box(f"rk{k}", -.25, .25, 2.2, 2.8, -2.2, -1.75, "rock", tile=1); r.location = (0, 0, 0); rocks.append(r)
K.anchor("head_top", (3111, 0, 4.75)); K.anchor("head_bot", (3111, 0, -4.75)); K.anchor("tbm", (3060, 0, 2.2)); K.anchor("belt", (3010, 0, -2.2))
K.anchor("worker", (3029, -2.2, -1.7)); K.anchor("rockface", (3112, 0, 2))

# ================= SET C: blasting face (x = 5000) =================
rockC = K.box("rockC", 4900, 5120, 0, 70, -40, 50, "darkrock", tile=5)
K.cut_cyl(rockC, "x", 0, 0, 4.75, 4900, 5048)
K.box("floorC", 4900, 5048, -4.6, 0, -4.75, -3.6, "concrete", tile=3)
plug = K._xcyl("plug", 5040, 5048, 0, 0, 4.74, "rock", 32, None)
K.cut(plug, 5039, 5049, -6, 0, -6, 6)
for zz in (-3, -1.5, 0, 1.5, 3):
    for yy in (.6, 2.0, 3.3):
        if yy * yy + zz * zz < 4.3 ** 2: K._xcyl(f"hole{yy}{zz}", 5039.95, 5040.05, yy, zz, .09, "black", 8)
debris = []
for k in range(36):
    import random as _r; _r.seed(k)
    d = K.box(f"debris{k}", -.35, .35, -.3, .3, -.3, .3, "rock", tile=1); debris.append((d, _r.uniform(-1, 1), _r.uniform(0, 4.2), _r.uniform(-4, 4)))
K.anchor("face", (5040, 1.5, 0))

# ================= SET D: twin tubes + cross-passages (x = 7000) =================
K.box("groundD", 6800, 7400, -120, 120, -6, -4.8, "sand", tile=6)
t1 = K._xcyl("tube1", 6850, 7350, -9, 0, 4.75, "concrete", 32); t2 = K._xcyl("tube2", 6850, 7350, 9, 0, 4.75, "concrete", 32)
xps = []
for k in range(8):
    x = 6880 + k * 55
    bpy_c = K.cyl(f"xp{k}", x, 0, -1.6, 1.6, 1.4, "orange", 16, rot=(math.pi / 2, 0, 0)); xps.append(bpy_c)
K.anchor("tube1", (7120, -9, 4.8)); K.anchor("tube2", (7180, 9, 4.8)); K.anchor("xp", (7045, 0, 1.4))

# ================= SET E: rock pile (x = 6000) =================
K.box("groundE", 5800, 6250, -200, 200, -.2, 0, "grass", tile=5)
pile = K.cone("pile", 6020, 40, 0, 34, 70, "rock", verts=14)
house = K.hut("house", 6080, -18, 10, 7, 3)
for k in range(6): p = K.person(f"onlooker{k}", ["red", "blue", "orange", "green", "denim", "yellow"][k]); p.location = (6066 + k * 2.5, -28, 0)
K.forest(5880, 5960, -60, 120, 25, seed=9)
K.anchor("pile_top", (6020, 40, 34)); K.anchor("house", (6080, -18, 6))

# ================= SET F: train in the finished tunnel (x = 4000) =================
rockF = K.box("rockF", 3800, 4500, 0, 70, -40, 50, "darkrock", tile=5)
K.cut_cyl(rockF, "x", 0, 0, 4.75, 3800, 4500)
K.box("floorF", 3800, 4500, -4.6, 0, -4.75, -3.6, "concrete", tile=3)
for yy in (-.75, .75): K.box(f"railF{yy}", 3800, 4500, yy - .05, yy + .05, -3.6, -3.45, "steel", tile=2)
for k in range(0, 700, 18): K.box(f"lightF{k}", 3800 + k, 3801 + k, 3.0, 3.6, 3.4, 3.6, "light", tile=1)
tr = K.train("TRAIN", cars=5, color="red"); tr.location = (3700, 0, -3.45)
K.anchor("trainview", (4150, 0, 1))

# ================= camera + animation =================
d0 = W(0, "under")
K.shot(0, (40, -390, 150), (300, 0, 6), T(1) - .1, (90, -330, 120), (300, 0, 4), 30)
K.drop_front(front, d0 - .6, d0 + .9)
K.shot(T(1), (-50, -70, 12), (180, 0, 2), T(2) - .1, (10, -80, 16), (240, 0, 2), 24)
K.shot(T(2), (110, -430, 120), (285, 0, 4), T(3) - .1, (130, -460, 130), (285, 0, 4), 28)
K.shot(T(3), (3015, -30, 7), (3070, 0, 0), T(4) - .1, (3045, -33, 9), (3080, 0, 0), 24)
K.shot(T(4), (3125, -15, 2.5), (3109, 0, 0), T(5) - .1, (3127, -13, 1.5), (3109, 0, 0), 26)
K.shot(T(5), (5008, -16, 2), (5042, 0, 0), T(6) - .1, (5014, -14, 1.2), (5042, 0, 0), 24)
K.shot(T(6), (3068, -20, -1), (3100, 0, 0), T(7) - .1, (3082, -18, 0), (3104, 0, 0), 26)
K.shot(T(7), (2985, -9, -.3), (3005, 2, -2.3), T(8) - .1, (3015, -9, -.3), (3035, 2, -2.3), 28)
K.shot(T(8), (5900, -150, 40), (6020, 15, 12), T(9) - .1, (5925, -160, 46), (6020, 15, 14), 28)
K.shot(T(9), (6975, -75, 58), (7100, 0, 0), T(10) - .1, (7010, -80, 60), (7120, 0, 0), 28)
K.shot(T(10), (180, -330, 70), (285, 0, 4), T(11) - .1, (210, -350, 80), (285, 0, 4), 28)
K.shot(T(11), (4150, -16, 1), (4080, 0, 0), T(12) - .1, (4150, -16, 1), (4080, 0, 0), 24)
K.shot(T(12), (260, -560, 230), (285, 0, 12), K.TOTAL, (290, -620, 260), (285, 0, 12), 28)

# machine: creeps forward, head spins, rocks ride the belt
K.move(tbm, T(3), (0, 0, 0), T(8), (1.5, 0, 0), ease=False)
K.spin(head, T(3), T(8), .5)
for k, r in enumerate(rocks):
    st = T(3) + k * .35
    while st < T(9):
        K.move(r, st, (3094, 0, 0), st + 9, (2860, 0, 0), ease=False); st += 9.1
# blast
bt = W(5, "blast"); K.show(plug, None, bt + .05)
for d, vy, vz, vx in debris:
    d.location = (5044, 0, 0); K.show(d, bt, T(6))
    for k in range(0, 31, 3):
        tt = k / 30 * 1.6; x = 5044 - (8 + 6 * abs(vx)) * tt; z = vz - 4.75 * .3 + 6 * tt - 9.8 * tt * tt * 1.4
        d.location = (x, -vy * 2 * tt - .5, max(-4.3, z)); d.keyframe_insert("location", frame=K.F(bt + tt))
        d.rotation_euler = (tt * 4 * vx, tt * 3, tt * 5); d.keyframe_insert("rotation_euler", frame=K.F(bt + tt))
# cross-passages appear one by one
for k, xp in enumerate(xps): K.show(xp, W(9, "linked") + k * .25)
# rock pile grows
K.grow(pile, T(8) + .3, TE(8) + .5)
# train speeds through
K.move(tr, T(11), (3830, 0, -3.45), TE(11) + .6, (4470, 0, -3.45), ease=True)
K.finish()

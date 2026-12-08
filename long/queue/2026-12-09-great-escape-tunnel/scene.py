import math, random
import kit3d as K
from kit3d import T, TE, W, WE
K.setup(sky=(0.62, 0.72, 0.84))
GREY = (.38, .36, .33)

# ================= SET A: the camp in cross-section, tunnel Harry (real metres, x = 0..102) =================
front = K.ground_cutaway(x0=-120, x1=240, depth=220, layers=((GREY, .6), ("sand", None)),
                         holes=[(-.4, .4, -9, 0), (-.4, 102, -9, -8.3), (101.6, 102.4, -9, 0)], hole_depth=.7,
                         strata=(-3, -6.5, -13), strata_col=(.78, .62, .32))
K.hut("hut104", 0, 0, 10, 8, 3, cut_open=True)
K.box("stoveA", -.5, .5, 1.0, 1.7, .5, 1.6, "stove", tile=1)
for k, (x, y) in enumerate([(-50, 20), (-25, 22), (25, 20), (50, 22), (-40, 48), (-12, 46), (16, 48), (44, 46)]):
    K.hut(f"campA{k}", x, y, 12, 8, 3)
for fx in (74, 77):
    for y in range(1, 100, 4): K.box(f"post{fx}_{y}", fx - .1, fx + .1, y - .1, y + .1, 0, 3.2, "wood", tile=1)
    for z in (1.0, 2.0, 3.0): K.box(f"wire{fx}_{z}", fx - .03, fx + .03, .3, 100, z, z + .04, "dark", tile=1)
K.tower("towerA", 84, 4)
K.forest(106, 195, 2, 120, 80, seed=3)
mics = [K.sphere(f"mic{k}", x, .15, -2.4, .35, "black") for k, x in enumerate((-7, 7))]
cov_shaft = K.cover("c_shaft", -.4, .4, -9, 0, "down", T(4), W(4, "straight") + .4)
cov_tun = K.cover("c_tun", .4, 101.6, -9, -8.3, "x", T(10) + .2, W(10, "broke") - .2)
cov_exit = K.cover("c_exit", 101.6, 102.4, -9, -.6, "up", W(10, "broke") - .3, W(10, "broke") + .4)
K.anchor("hut104", (0, 0, 3.4)); K.anchor("shaft_top", (0, 0, 0)); K.anchor("shaft_bot", (0, 0, -9))
K.anchor("tun_start", (0, 0, -8.65)); K.anchor("tun_mid", (51, 0, -8.65)); K.anchor("tun_end", (102, 0, -8.65)); K.anchor("exit_top", (102, 0, 0))
K.anchor("topsoil", (18, 0, -.3)); K.anchor("sandA", (22, 0, -6)); K.anchor("mic", (7, 0, -2.4)); K.anchor("forest", (125, 10, 9))
K.anchor("camp", (0, 20, 6)); K.anchor("tower", (84, 4, 7.6)); K.anchor("fence", (75.5, 0, 3.2))

# men climbing out at night
escapers = []
for k in range(7):
    p = K.person(f"esc{k}", ["shirt", "orange", "shirt", "yellow", "shirt", "orange", "white"][k], hat=False)
    escapers.append(p)

# ================= SET B: the camp from above, three tunnels (x = 3000) =================
K.box("groundB", 2840, 3200, -110, 160, -.2, 0, GREY, tile=5)
hutsB = [(2950, -30), (2960, 50), (3000, 10), (2920, -30), (2920, 50), (3000, 50), (3000, -30), (2920, 10), (2960, 10)]
for k, (x, y) in enumerate(hutsB): K.hut(f"hutB{k}", x, y, 12, 8, 3)
for k, (x0, x1, y0, y1) in enumerate([(2880, 2880.3, -60, 100), (3080, 3080.3, -60, 100), (2880, 3080, -60, -59.7), (2880, 3080, 99.7, 100)]):
    K.box(f"fenceB{k}", x0, x1, y0, y1, 0, 3, "dark", tile=1)
for k, (x, y) in enumerate([(2878, -62), (3082, -62), (2878, 102), (3082, 102), (3082, 20)]): K.tower(f"towerB{k}", x, y, guard=False)
K.forest(3106, 3190, -100, 150, 90, seed=5, smin=1.6, smax=2.2)
K.forest(2850, 2870, -100, 150, 20, seed=6, smin=1.6, smax=2.2)
K.anchor("tom0", (2950, -30, .3)); K.anchor("tom1", (2895, -30, .3))
K.anchor("dick0", (2960, 50, .3)); K.anchor("dick1", (2925, 70, .3))
K.anchor("harry0", (3000, 10, .3)); K.anchor("harry1", (3102, 10, .3))
rnd = random.Random(7)
for k in range(140):
    p = K.person(f"pow{k}", rnd.choice(["denim", "brown", "uniform", "grey", "shirt"]), hat=False)
    p.location = (rnd.uniform(3012, 3070), rnd.uniform(-22, 38), 0)
    if abs(p.location.y - 10) < 5 and p.location.x < 3010: p.location.x += 12
K.anchor("crowd", (3040, 8, 2))

# ================= SET C: inside Hut 104, the stove (x = 5000) =================
floorC = K.box("floorC", 4994, 5006, -.5, 6, 0, .5, "hutwood", tile=1.5)
K.cut(floorC, 4999.6, 5000.4, .9, 1.7, -1, 1)
K.box("wallC", 4994, 5006, 6, 6.2, .5, 3.2, "hutwood", tile=2)
K.box("wallCL", 4994, 4994.2, -.5, 6, .5, 3.2, "hutwood", tile=2)
K.box("bunk", 5002.5, 5005.5, 4.6, 6, .9, 1.0, "wood", tile=1); K.box("bunk2", 5002.5, 5005.5, 4.6, 6, 2.0, 2.1, "wood", tile=1)
sandC = K.box("sandC", 4997, 5003, .4, 3, -9, 0, "sand", tile=2)
K.cut(sandC, 4999.6, 5000.4, .9, 1.7, -10, 1)
K.ladder("ladderC", 5000, 1.62, -8, .5)
stove = K.empty("STOVE", (0, 0, 0))
K.box("tiles", 4999.4, 5000.6, .8, 1.8, .5, .56, "brick", tile=.6, parent=stove)
K.box("stoveC", 4999.55, 5000.45, .95, 1.65, .56, 1.6, "stove", tile=1, parent=stove)
K.tube("pipeC", (5000, 1.3, 1.6), (5000, 1.3, 3.2), .08, "stove", parent=stove)
pc = K.person("lookout", "uniform", hat=False); pc.location = (4998.2, 2.6, .5)
K.anchor("stove", (5000, 1.3, 1.6)); K.anchor("hole", (5000, 1.3, .5))

# ================= SET D: inside the tunnel (x = 7000) =================
sandD = K.box("sandD", 6900, 7100, 0, 10, -15, -2, "sand", tile=2)
K.cut(sandD, 6930, 7100, -1, .7, -9, -8.3)
K.cut(sandD, 6930, 6940, -1, .7, -9, -7.6)
K.cut(sandD, 6939.6, 6940.4, -1, .7, -9, -1)
K.box("backD", 6930, 7100, .7, .72, -9, -8.3, "sand", tile=1)
boards = []
for k in range(70):
    x = 6941 + k * .8
    b = K.empty(f"frame{k}", (0, 0, 0))
    K.box(f"top{k}", x, x + .12, -.02, .7, -8.38, -8.3, "wood", tile=.5, parent=b)
    K.box(f"post{k}", x, x + .12, .62, .7, -9, -8.38, "wood", tile=.5, parent=b)
    boards.append(b)
for yy in (.2, .5): K.box(f"rail{yy}", 6940, 7100, yy - .02, yy + .02, -9, -8.96, "wood", tile=1)
K._xcyl("airpipe", 6938, 7100, .58, -8.45, .045, "metal", 10)
pumpbase = K.box("pump", 6936.6, 6938, .15, .65, -9, -8.5, "hutwood", tile=1)
pe = K.empty("PUMPTOP", (6937.3, .4, -8.5))
K.box("pumptop", -.7, .7, -.25, .25, 0, .08, "steel", tile=1, parent=pe)
pumper = K.person("pumper", "brown", pose="sit", hat=False); pumper.location = (6935.4, .05, -9); pumper.rotation_euler = (0, 0, -math.pi / 2)
trolley = K.empty("TROLLEY", (0, 0, 0))
K.box("cart", -.5, .5, .12, .58, -8.96, -8.86, "wood", tile=1, parent=trolley)
dg = K.person("digger", "orange", parent=trolley, pose="prone", hat=False); dg.location = (0, .35, -8.86); dg.scale = (.9, .9, .9)
K.anchor("pump", (6937.3, .3, -8.4)); K.anchor("trolley", (6960, .3, -8.6)); K.anchor("boards", (6955, .3, -8.33)); K.anchor("rails", (6970, .3, -8.96))

# ================= SET E: the camp garden, hiding the sand (x = 9000) =================
K.box("groundE", 8900, 9100, -60, 100, -.2, 0, GREY, tile=4)
K.hut("hutE", 9000, 24, 14, 8, 3)
for k in range(4): K.box(f"bed{k}", 9006 + k * 4, 9009 + k * 4, -8, 10, 0, .08, "topsoil", tile=2)
pile = K.cone("pile", 8988, 2, 0, 2.6, 5.2, "sand", verts=14)
patches = []
rnd = random.Random(11)
for k in range(18):
    x = 9006 + (k % 4) * 4 + rnd.uniform(.3, 2.2); y = rnd.uniform(-7, 9)
    patches.append(K.box(f"patch{k}", x, x + .8, y, y + .6, .08, .1, "sand", tile=1))
walkers = []
for k in range(4):
    w = K.person(f"walker{k}", ["denim", "brown", "uniform", "grey"][k], hat=False); walkers.append(w)
sc_man = K.person("scale_man", "uniform", hat=False); sc_man.location = (8995, -4, 0)
K.forest(8920, 9060, 50, 90, 25, seed=8)
K.anchor("pile", (8988, 2, 2.7)); K.anchor("garden", (9014, 0, .2)); K.anchor("walker", (9002, -3, 1.8))

# ================= camera =================
K.shot(0, (52, -170, 30), (52, 0, -14), T(1) - .1, (56, -160, 27), (52, 0, -14), 20)
K.drop_front(front, W(0, "through") - .4, W(0, "through") + 1.0)
K.shot(T(1), (16, -22, -2.5), (20, 0, -4.5), T(2) - .1, (22, -20, -3), (24, 0, -4.5), 24)
K.shot(T(2), (2992, -235, 255), (2990, 15, 0), T(3) - .1, (2995, -215, 235), (2995, 15, 0), 18)
K.shot(T(3), (4996.6, -3.2, 4.4), (5000.4, 1.4, .5), T(4) - .1, (4997.0, -2.8, 4.0), (5000.4, 1.4, .5), 20)
K.shot(T(4), (-6, -28, -3.5), (0, 0, -4.5), T(5) - .1, (-4, -24, -4), (0, 0, -4.8), 24)
K.shot(T(5), (6953, -3.0, -8.4), (6953.5, .4, -8.6), T(6) - .1, (6955, -2.7, -8.45), (6956.5, .4, -8.6), 22)
K.shot(T(6), (6937.5, -3.1, -8.3), (6938, .4, -8.5), T(7) - .1, (6949, -3.1, -8.4), (6949.5, .4, -8.5), 22)
K.shot(T(7), (8975, -26, 9), (8994, 0, 1), T(8) - .1, (8978, -24, 8), (8994, 0, 1), 24)
K.shot(T(8), (8990, -34, 11), (9008, 0, .5), T(9) - .1, (8994, -32, 10), (9010, 0, .5), 24)
K.shot(T(9), (3045, -55, 30), (3040, 8, 0), T(10) - .1, (3040, -45, 25), (3040, 8, 0), 24)
K.shot(T(10), (50, -165, 26), (52, 0, -14), T(11) - .1, (58, -158, 24), (56, 0, -14), 20)
K.shot(T(11), (95, -13, 2.6), (103, 6, .9), T(12) - .1, (96, -12, 2.4), (103, 6, .9), 22)
K.shot(T(12), (80, -34, 6), (95, 6, 3), T(13) - .1, (82, -33, 5.5), (95, 6, 3), 20)
K.shot(T(13), (52, -185, 32), (55, 0, -14), K.TOTAL, (52, -200, 36), (55, 0, -14), 20)

# ================= animation =================
# stove slides aside, revealing the hole
K.move(stove, T(3), (0, 0, 0), T(3) + .01, (0, 0, 0))
K.move(stove, W(3, "stove") + .2, (0, 0, 0), W(3, "stove") + 1.4, (1.3, 0, 0))
# mics pulse
for m in mics: K.pulse_scale(m, W(4, "below"), TE(4) + .3, .8, 1.5, .6)
# bed boards appear one by one, trolley rolls, pump works
for k, b in enumerate(boards): K.show(b, T(5) + .3 + k * .05)
K.move(trolley, T(5), (6950, 0, 0), T(6) + .05, (6950, 0, 0))
K.move(trolley, T(6) + .1, (6936.8, 0, 0), TE(6) + .5, (6949, 0, 0))
K.bob(pe, T(5), TE(6) + .5, .12, 7)
# sand pile appears, then shrinks as it's spread on the gardens
K.grow(pile, T(7) + .2, W(7, "tonnes") + .4)
K.key(pile, "scale", T(8) + .5, (1, 1, 1)); K.key(pile, "scale", TE(8), (.35, .35, .35))
for k, p in enumerate(patches): K.show(p, T(8) + .6 + k * (TE(8) - T(8) - .8) / len(patches))
for k, w in enumerate(walkers):
    t0 = T(8) + k * .6
    K.move(w, t0, (8993, -5 + k * 2.5, 0), t0 + 2.6, (9008 + k * 4, -5 + k * 3, 0))
# exit cover, men climb out at night and run for the trees
t_go = W(11, "escape"); gap = (TE(12) - t_go) / 7.5
for k, p in enumerate(escapers):
    ts = t_go + k * gap
    K.show(p, ts)
    K.move(p, ts, (102, .35, -1.8), ts + .7, (102, .35, 0))
    K.move(p, ts + .75, (102, .35, 0), ts + 3.0, (108 + k * .8, 6 + k * 2.2, 0))
K.finish()

import math
import kit3d as K
from kit3d import T, TE, W, WE
K.setup(sky=(0.60, 0.76, 0.93))

STONE = (0.84, 0.76, 0.62)
STONE2 = (0.76, 0.68, 0.55)
CITY = [(0.88, 0.82, 0.72), (0.80, 0.72, 0.62), (0.90, 0.86, 0.80)]


def spire(name, x, y, H, r, mat=STONE, parent=None):
    """A Gaudí-style tower: round shaft, tall pointed cone, small ball on top. Root empty sits at the base (grow it)."""
    root = K.empty(name, (x, y, 0), parent)
    K.cyl(name + "_shaft", 0, 0, 0, .6 * H, r, mat, 16, parent=root)
    K.cone(name + "_cone", 0, 0, .6 * H, .4 * H - r * .3, r, mat, parent=root, verts=16)
    K.sphere(name + "_ball", 0, 0, H - r * .3, r * .35, "gold", parent=root)
    return root


def basilica(prefix, x0, parent=None, grow_list=None, with_jesus=True):
    """Simplified basilica around (x0, 0): nave + transept + apse + 18 towers. Returns dict of key parts."""
    out = {}
    out["body"] = [K.box(prefix + "nave", x0 - 50, x0 + 40, -22, 22, 0, 45, STONE2, tile=6, parent=parent),
                   K.box(prefix + "trans", x0 - 16, x0 + 16, -45, 45, 0, 45, STONE2, tile=6, parent=parent),
                   K.cyl(prefix + "apse", x0 + 40, 0, 0, 45, 22, STONE2, 20, parent=parent)]
    towers = []
    for yy in (-47, 47):                                   # Passion + Nativity facades (apostles)
        for k, xx in enumerate((-13, -4.5, 4.5, 13)):
            towers.append(spire(f"{prefix}ap{yy}_{k}", x0 + xx, yy, (98, 110, 110, 98)[k], 3.6, parent=parent))
    for k, yy in enumerate((-13, -4.5, 4.5, 13)):          # Glory facade (apostles)
        towers.append(spire(f"{prefix}gl{k}", x0 - 53, yy, (100, 112, 112, 100)[k], 3.6, parent=parent))
    for k, (dx, dy) in enumerate(((-18, -18), (18, -18), (-18, 18), (18, 18))):  # evangelists
        towers.append(spire(f"{prefix}ev{k}", x0 + dx, dy, 135, 6.5, parent=parent))
    towers.append(spire(prefix + "mary", x0 + 38, 0, 138, 7, parent=parent))  # Virgin Mary
    out["towers"] = towers
    if with_jesus:
        j = K.empty(prefix + "jesus", (x0, 0, 0), parent)
        K.cyl(prefix + "j_shaft", 0, 0, 0, 100, 11, STONE, 20, parent=j)
        K.cone(prefix + "j_cone", 0, 0, 100, 55.5, 11, STONE, parent=j, verts=20)
        out["jesus"] = j
        cr = K.empty(prefix + "cross", (x0, 0, 155.5), parent)
        K.box(prefix + "cr_v", -1.2, 1.2, -1.2, 1.2, 0, 17, "white", tile=4, parent=cr)
        K.box(prefix + "cr_x", -6.75, 6.75, -1.1, 1.1, 9.5, 12, "white", tile=4, parent=cr)
        K.box(prefix + "cr_y", -1.1, 1.1, -6.75, 6.75, 9.5, 12, "white", tile=4, parent=cr)
        out["cross"] = cr
    return out


# ================= SET A: Barcelona block + basilica (x = 0, real metres) =================
K.box("streetA", -700, 700, -700, 700, -1, 0, "asphalt", tile=8)
for i in range(-3, 4):
    for j in range(-3, 4):
        if i == 0 and j in (-1, 0, 1):
            if j: K.box(f"park{j}", -56, 56, j * 133 - 56, j * 133 + 56, 0, .4, "grass", tile=6); K.forest(-50, 50, j * 133 - 45, j * 133 + 45, 18, seed=20 + j, smin=1.6, smax=2.2)
            continue
        cx, cy = i * 133, j * 133; h = 20 + ((i * 7 + j * 3) % 4) * 3
        K.box(f"block{i}_{j}", cx - 56, cx + 56, cy - 56, cy + 56, 0, h, CITY[(i + j) % 3], tile=8)
K.box("plaza", -66, 66, -66, 66, 0, .3, "concrete", tile=6)
stone = K.box("first_stone", -.6, .6, -60.6, -59.4, .3, 1.0, "rock", tile=1)
gaudi = K.person("gaudi", "dark"); gaudi.location = (2.2, -61.5, .3)
for k in range(3):
    w = K.person(f"mason{k}", "shirt"); w.location = (-2.5 - k * 1.3, -62 + k * .9, .3)
A = basilica("A_", 0)
crowd = []
for k in range(110):
    p = K.person(f"vis{k}", ["red", "blue", "orange", "green", "denim", "yellow", "white"][k % 7])
    p.location = (-40 + (k * 37 % 80) + (k % 3) * .4, -54 - (k * 13 % 11) * 1.1, .3); crowd.append(p)
K.anchor("stone", (0, -60, 1.0)); K.anchor("gaudi", (2.2, -61.5, 1.8)); K.anchor("jesus_top", (0, 0, 172.5))
K.anchor("jesus_mid", (0, -11, 120)); K.anchor("ground0", (0, -11, 0)); K.anchor("cross", (0, 0, 166)); K.anchor("cross_bot", (0, -1.3, 155.5)); K.anchor("cross_top", (0, -1.3, 172.5))
K.anchor("passion", (0, -47, 112)); K.anchor("mary", (38, 0, 138)); K.anchor("crowd", (0, -60, 2))

# ================= SET B: hanging string model (x = 2000, model scale) =================
HANG = K.empty("HANG", (2000, 0, 5))
K.box("ceiling", -7, 7, -2.6, 2.6, 5, 5.4, "wood", tile=2, parent=HANG)
arch_pts = []


def catenary(xa, xb, sag, n=24):
    half = (xb - xa) / 2; a = half
    for _ in range(60):                                   # solve a*(cosh(half/a)-1) = sag
        f = a * (math.cosh(half / a) - 1) - sag
        a *= 1.05 if f > 0 else .95
    lo, hi = .05, 1000
    for _ in range(80):
        a = (lo + hi) / 2
        if a * (math.cosh(half / a) - 1) > sag: lo = a
        else: hi = a
    xm = (xa + xb) / 2
    return [(xa + (xb - xa) * k / n, 5 - sag + a * (math.cosh((xa + (xb - xa) * k / n - xm) / a) - 1)) for k in range(n + 1)]


for ci, (xa, xb, sag, yy) in enumerate(((-6, 6, 8.5, 1.4), (-4.2, 4.2, 6.0, 0.0), (-2.4, 2.4, 3.6, -1.4))):
    pts = catenary(xa, xb, sag); arch_pts.append((pts, yy))
    for k in range(len(pts) - 1):
        K.tube(f"str{ci}_{k}", (pts[k][0], yy, pts[k][1]), (pts[k + 1][0], yy, pts[k + 1][1]), .05, "white", 6, parent=HANG)
    for k in range(3, len(pts) - 2, 4):
        px, pz = pts[k]
        K.tube(f"hk{ci}_{k}", (px, yy, pz), (px, yy, pz - .7), .02, "white", 4, parent=HANG)
        K.box(f"bag{ci}_{k}", px - .22, px + .22, yy - .22, yy + .22, pz - 1.15, pz - .7, "brown", tile=1, parent=HANG)
# the flipped stone arches (world coords: rotating 180 deg about x through z=5 maps (y, z) -> (-y, 10 - z))
stone_arch = K.empty("STONE_ARCH", (0, 0, 0))
for ci, (pts, yy) in enumerate(arch_pts):
    for k in range(len(pts) - 1):
        (xa, za), (xb, zb) = pts[k], pts[k + 1]
        K.tube(f"sa{ci}_{k}", (2000 + xa, -yy, 5 - za), (2000 + xb, -yy, 5 - zb), .32, STONE, 8, parent=stone_arch)
K.box("floorB", 1960, 2040, -20, 20, -1, -.02, "concrete", tile=4)
K.anchor("strings", (2000, 0, 4.0)); K.anchor("bag", (2000 + arch_pts[0][0][7][0], 1.4, 5 + arch_pts[0][0][7][1] - 1)); K.anchor("arch_top", (2000, 0, 8.5))
K.anchor("ceiling", (2000, 0, 10.4))

# ================= SET C: tensioned-stone wall cutaway (x = 3000) =================
K.box("groundC", 2960, 3040, -30, 30, -1, 0, "concrete", tile=4)
cables = []
CX = [2991.5, 2996.5, 3001.5, 3006.5]
for zi in range(10):
    z0 = zi * 3.0
    for xi in range(5):
        x0 = 2989 + xi * 5 - (0 if zi % 2 == 0 else 0); x1 = x0 + 5
        pieces = [x0 + .05]
        for c in CX:
            if x0 < c < x1: pieces += [c - .18, c + .18]
        pieces.append(x1 - .05)
        for p in range(0, len(pieces), 2):
            K.box(f"pan{zi}_{xi}_{p}", pieces[p], pieces[p + 1], 0, 1.4, z0 + .05, z0 + 2.95, "sand", tile=2)
        for c in CX:
            if x0 < c < x1: K.box(f"grv{zi}_{xi}_{c}", c - .18, c + .18, .4, 1.4, z0 + .05, z0 + 2.95, "sand", tile=2)
for k, c in enumerate(CX):
    cb = K.box(f"cable{k}", c - .11, c + .11, .1, .32, 0, 30, (0.85, 0.22, 0.18), tile=2); cables.append(cb)
    K.sphere(f"anchorplate{k}", c, .2, 30.2, .3, "steel")
mason = K.person("masonC", "orange"); mason.location = (3010, -2, 0)
K.anchor("cable", (2996.5, .2, 22)); K.anchor("panel", (3004, 0, 13.5)); K.anchor("wall_top", (2999, 0, 30))

# ================= SET D: cranes lifting pieces (x = 4000) =================
K.box("groundD", 3800, 4200, -200, 200, -1, 0, "asphalt", tile=8)
spire("D_tower", 4000, 20, 175, 11)
K.box("D_nave", 3930, 4070, 0, 60, 0, 45, STONE2, tile=6)
for k, (xx, yy) in enumerate(((3960, 30), (4040, 10))):
    spire(f"D_side{k}", xx, yy, 125, 6.5)


def crane(name, x, y, h, jl, jr):
    K.box(name + "_mast", x - 1.2, x + 1.2, y - 1.2, y + 1.2, 0, h, "yellow", tile=2)
    for z in range(4, int(h), 8): K.box(f"{name}_rung{z}", x - 1.3, x + 1.3, y - 1.3, y + 1.3, z, z + .4, "dark", tile=1)
    K.box(name + "_jib", x - jl, x + jr, y - .9, y + .9, h, h + 2, "yellow", tile=2)
    K.box(name + "_cw", x - jl, x - jl + 8, y - 1.5, y + 1.5, h - 3, h, "grey", tile=2)
    K.box(name + "_cab", x - 2, x + 2, y - 2.2, y + 2.2, h - 4, h, "white", tile=2)
    K.cone(name + "_top", x, y, h + 2, 12, 1.5, "yellow", verts=4)


crane("crA", 4040, -10, 195, 20, 60)
crane("crB", 3950, -5, 160, 15, 45)
HOOKX, HOOKY, JIBZ = 4012, -10, 195
cabl = K.empty("CABLE", (HOOKX, HOOKY, JIBZ))
K.box("cable_line", -.12, .12, -.12, .12, -1, 0, "black", tile=1, parent=cabl)
piece = K.empty("PIECE", (HOOKX, HOOKY, 2))
K.box("piece_box", -3, 3, -.8, .8, -4, 0, "sand", tile=2, parent=piece)
for k in range(3): K.box(f"piece_rib{k}", -2.6 + k * 2.4, -2.2 + k * 2.4, -.85, .85, -4, 0, (0.85, 0.22, 0.18), tile=1, parent=piece)
K.anchor("crane", (4040, -10, 190)); K.anchor("piece", (HOOKX, HOOKY, 60))

# ================= SET E: tower vs Montjuic hill (x = 6000) =================
K.box("seaE", 5500, 7000, -2000, 2000, -1.5, -.5, "water", tile=20)
K.box("landE", 5500, 6800, -100, 300, -1, 0, "grass", tile=10)
E = basilica("E_", 6000)
hill = [(6090, 0), (6130, 40), (6170, 95), (6210, 140), (6250, 166), (6280, 177), (6310, 179), (6345, 172), (6390, 140), (6430, 90), (6470, 35), (6510, 0)]
K.prism("montjuic", hill, -60, 160, "grass", tile=10)
K.forest(6120, 6480, -70, -62, 24, seed=7, smin=4, smax=6)
K.anchor("E_top", (6000, 0, 172.5)); K.anchor("E_ground", (6000, 0, 0)); K.anchor("hill_top", (6310, -60, 179))
K.anchor("hill_label", (6330, -60, 150))

# ================= camera + animation =================
# 0: the first stone, pull back over the city
K.shot(0, (-3, -67, 2.4), (0, -60, .8), T(1) - .1, (-120, -330, 160), (0, -40, 10), 26)
# 1: Gaudí by the stone
K.shot(T(1), (4.5, -69, 2.2), (1.2, -61, 1.2), T(2) - .1, (6, -71, 2.6), (1.2, -61, 1.4), 28)
# 2: towers rise
K.shot(T(2), (-230, -470, 120), (0, 0, 75), T(3) - .1, (-190, -480, 140), (0, 0, 80), 34)
# 3-5: hanging string model, then flip
K.shot(T(3), (2003, -26, 4), (2000, 0, 4.2), T(4) - .1, (2002, -24, 4.5), (2000, 0, 4.6), 26)
K.shot(T(4), (2010, -18, 2.5), (2002, 0, 2.5), T(5) - .1, (2007, -17, 3), (2001, 0, 2.8), 28)
K.shot(T(5), (2003, -27, 4), (2000, 0, 4.3), T(6) - .1, (2006, -24, 2.5), (2000, 0, 4.3), 26)
# 6: the unfinished basilica with cranes (set D, from far)
K.shot(T(6), (3880, -330, 40), (4010, 0, 85), T(7) - .1, (3900, -300, 50), (4010, 0, 88), 28)
# 7: tensioned stone cutaway
K.shot(T(7), (3016, -42, 5), (2999, 0, 15), T(8) - .1, (3010, -36, 9), (2999, 0, 16), 26)
# 8: crane lifts a piece
K.shot(T(8), (3920, -250, 60), (4015, 0, 95), T(9) - .1, (3935, -240, 80), (4015, 0, 105), 28)
# 9: crowds look up
K.shot(T(9), (-22, -96, 9), (0, -30, 24), T(10) - .1, (-16, -92, 7), (0, -30, 34), 18)
# 10: the cross goes on top
K.shot(T(10), (-60, -95, 175), (0, 0, 160), T(11) - .1, (-50, -85, 178), (0, 0, 162), 28)
# 11: full height
K.shot(T(11), (-180, -470, 90), (0, 0, 88), T(12) - .1, (-150, -500, 95), (0, 0, 90), 26)
# 12: vs Montjuic
K.shot(T(12), (6220, -1300, 172), (6220, 0, 100), T(13) - .1, (6220, -1220, 172), (6220, 0, 100), 28)
# 13: final wide
K.shot(T(13), (-300, -520, 230), (0, 0, 80), K.TOTAL, (-240, -560, 260), (0, 0, 85), 26)

# --- set A build-up: plaza only at the start, basilica rises in sentence 2
for o in A["body"]:
    K.grow(o, T(2) - .05, T(2) + 1.2)
order = sorted(A["towers"], key=lambda o: (o.location.x, o.location.y))
for k, tw in enumerate(order):
    st = T(2) + .3 + k * (TE(2) - T(2) - 1.0) / len(order)
    K.grow(tw, st, st + .9)
K.grow(A["jesus"], W(2, "tallest"), W(2, "tallest") + 1.6)
K.grow(A["cross"], W(10, "cross"), W(10, "cross") + 1.4)
for p in crowd: K.show(p, T(9), TE(9) + .3)
K.show(gaudi, T(1), T(2)); K.show(stone, None, T(2))

# --- string model flip (sentence 5)
ft = W(5, "upside")
K.key(HANG, "rotation_euler", ft - .1, (0, 0, 0)); K.key(HANG, "rotation_euler", ft + 1.3, (math.pi, 0, 0))
K.show(HANG, None, ft + 1.5)
K.show(stone_arch, ft + 1.3)

# --- steel cables push up through the wall (sentence 7)
for k, cb in enumerate(cables):
    K.grow(cb, W(7, "steel") + k * .2, W(7, "steel") + 1.4 + k * .2)

# --- crane lifts a piece (sentence 8)
t0, t1 = W(8, "cranes") - .6, TE(8) + .4
for fr in range(K.F(t0) - 1, K.F(t1) + 2, 3):
    u = min(1, max(0, ((fr - 1) / K.FPS - t0) / (t1 - t0))); u = u * u * (3 - 2 * u)
    pz = 2 + u * 120
    piece.location = (HOOKX, HOOKY, pz + 4); piece.keyframe_insert("location", frame=fr)
    cabl.scale = (1, 1, JIBZ - pz - 4); cabl.keyframe_insert("scale", frame=fr)
K.finish()

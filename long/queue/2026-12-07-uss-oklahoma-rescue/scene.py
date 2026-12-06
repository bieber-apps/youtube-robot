import math
import kit3d as K
from kit3d import T, TE, W, WE
K.setup(sky=(0.60, 0.76, 0.93))

ROLL = -2.62           # about -150 degrees: she rolls to port (towards -x, the torpedo side)
DROP = (0, 0, -5)    # and settles a little, masts sinking into the mud

# ================= SET A: Pearl Harbor, the ship cut in half (x = 0, real metres) =================
# water is cut at y = 1 so we see the ship's slice (y = 0..1) in front of it
K.box("waterA", -500, 500, 1, 700, -15, 0, "water", tile=8)
K.box("mudA", -500, 500, 0, 700, -120, -15, "clay", tile=4)
for zz in (-30, -48, -70): K.box(f"strataA{zz}", -500, 500, -.03, 0, zz, zz + .8, (.5, .34, .22), tile=4)
K.box("ford_island", -400, 400, 260, 600, -1, 1.2, "grass", tile=8)
for k in range(6): K.hut(f"hangar{k}", -220 + k * 80, 300, 40, 20, 9, wall="concrete")
K.forest(-380, 380, 330, 420, 60, seed=5, smin=2, smax=3)
# USS Maryland, moored inboard (to starboard)
K.box("md_hull", 24, 54, 1.5, 190, -9, 5, "grey", tile=6)
K.box("md_deck", 24, 54, 1.5, 190, 5, 5.3, "wood", tile=4)
K.box("md_bridge", 32, 46, 40, 60, 5.3, 14, "grey", tile=4)
K.cyl("md_mast", 39, 50, 14, 30, 1.2, "grey", 10)
K.box("md_top", 35, 43, 46, 54, 30, 32, "grey", tile=3)

ship = K.empty("SHIP", (0, 0, 0))
def P(name, x0, x1, y0, y1, z0, z1, mat, tile=2): return K.box(name, x0, x1, y0, y1, z0, z1, mat, tile=tile, parent=ship)
# lower hull (red anti-fouling paint) as a U-shaped outline, extruded along the ship
low = [(-14.6, -1), (-14.6, -5), (-13.5, -8), (-11, -9), (11, -9), (13.5, -8), (14.6, -5), (14.6, -1),
       (14, -1), (14, -5), (13, -7.6), (10.8, -8.4), (-10.8, -8.4), (-13, -7.6), (-14, -5), (-14, -1)]
K.prism("hull_low", low, 0, 170, "rust", tile=3, parent=ship)
P("side_port", -14.6, -14, 0, 170, -1, 5.4, "grey", 4); P("side_stbd", 14, 14.6, 0, 170, -1, 5.4, "grey", 4)
P("deck_main", -14.6, 14.6, 0, 170, 5, 5.4, "wood", 4)
P("bulk_back", -14, 14, .8, 1, -8.4, 5, (.16, .16, .18), 2)          # back wall of the slice: hides the water behind
for z in (2, -1, -4.4): P(f"deck{z}", -14, 14, 0, .9, z, z + .3, "grey", 2)
for x in (-7.2, 0, 7.2): P(f"wall{x}", x - .15, x + .15, 0, .9, -4.1, 5, "grey", 2)
P("fueltank_l", -13, -8, 0, .85, -8.2, -4.4, (.22, .14, .06)); P("fueltank_r", 8, 13, 0, .85, -8.2, -4.4, (.22, .14, .06))
P("engine", -5, 5, 0, .85, -8.2, -4.4, "steel")
# crew figures inside (small, it is a big ship)
for k, (x, z) in enumerate([(-10, -1), (-4, -1), (3, -1), (10, -1), (-11, 2.3), (-3, 2.3), (5, 2.3), (11, -4.1)]):
    p = K.person(f"crewA{k}", "white", parent=ship, hat=False); p.location = (x, .45, z + .3)
# superstructure in the slice: bridge, tripod mast, top
P("bridge", -6, 6, 0, 1, 5.4, 12, "grey", 3); P("bridge_win", -6.02, 6.02, -.02, .2, 10.4, 11.2, "dark")
for dx in (-1.2, 1.2): K.tube(f"mastleg{dx}", (dx * 3, .5, 12), (dx * .4, .5, 22), .35, "grey", parent=ship)
P("mast_top", -3, 3, 0, 1, 22, 24.5, "grey", 2)
# turrets + funnel further back on deck
for k, yy in enumerate((22, 125)):
    K.cyl(f"turret{k}", 0, yy, 5.4, 9.5, 5.5, "grey", 14, parent=ship)
    for gx in (-1.6, 0, 1.6): K.tube(f"gun{k}{gx}", (gx, yy, 7.8), (gx, yy + (-18 if k == 0 else 18), 7.8), .35, "grey", parent=ship)
K.cyl("funnel", 0, 55, 5.4, 20, 3.2, "grey", 14, parent=ship)
holes = [P(f"dmg{k}", -14.7, -14.4, 0, 1, z0, z0 + 2.2, "black") for k, z0 in enumerate((-4.2, -7, -2.6))]
K.anchor("ship_top", (0, 0, 24.5)); K.anchor("hull_mid", (-1, 0, -6)); K.anchor("mast_mud", (-6.5, 0, -15.5))

# torpedoes run in the slice plane towards the port side
torps, splashes = [], []
for k in range(3):
    tp = K.empty(f"TORP{k}"); K._xcyl(f"torp{k}", -3.5, 3.5, .5, 0, .6, "dark", 12, tp); torps.append(tp)
    sp = K.cone(f"splash{k}", 0, 0, 0, 16, 4, "white", verts=10); sp.location = (-16, .4, 5); splashes.append(sp)

# ================= SET C: close-up of the upturned hull bottom (x = 3000) =================
K.box("waterC", 2900, 3100, 1, 200, -60, 0, "water", tile=4)
K.box("plate_L", 2984, 2996, 0, 40, 1, 1.5, "rust", tile=2)            # hull bottom (now the top) ...
K.box("plate_R", 2999, 3021, 0, 40, 1, 1.5, "rust", tile=2)
patch = K.box("plate_patch", -1.5, 1.5, 0, 6, -.25, .25, "rust", tile=1); patch.location = (2997.5, 0, 1.25)
K.box("plate_back", 2996, 2999, 6, 40, 1, 1.5, "rust", tile=2)
K.box("skin_L", 2984, 2985.5, 0, 40, -40, 1.5, "rust", tile=2); K.box("skin_R", 3019.5, 3021, 0, 40, -40, 1.5, "rust", tile=2)
K.box("roomC_back", 2985.5, 3019.5, .8, 1, -10, 1, (.2, .21, .25), tile=2)
K.box("roomC_floor", 2985.5, 3019.5, 0, .9, -4.6, -4, "grey", tile=2)     # was a ceiling, now the floor
K.box("roomC_below", 2985.5, 3019.5, 0, .9, -40, -4.6, (.2, .2, .22), tile=2)
for k, zz in enumerate((-8, -11.5, -15)): K.box(f"deckC{k}", 2985.5, 3019.5, -.02, .9, zz, zz + .3, "grey", tile=2)
K.box("roomC_wall", 3002, 3003, 0, .9, -4, 1, "grey", tile=2)
K.box("fuelC", 3003, 3019.5, 0, .85, -4, 1, (.22, .14, .06), tile=2)
for k in range(5): K.tube(f"pipe{k}", (2986 + k * 3.2, .4, .9), (2986 + k * 3.2, .4, .2), .12, "steel")
K.box("ledge", 2998, 3001.8, 0, .9, -2.2, -1.9, "steel", tile=1)
inwater = K.box("inwater", -8.25, 8.25, 0, .82, 0, 1, "water", tile=2); inwater.location = (2993.75, 0, -4)
men = []
for k, x in enumerate((2988.5, 2991.5, 2994.5)):
    p = K.person(f"sailor{k}", "white", hat=False); p.location = (x, .4, -4); men.append(p)
tapper = K.person("tapper", "white", hat=False); tapper.location = (2999.8, .4, -1.9)
wr = K.empty("WRENCH"); K.tube("wrench", (3000.1, .4, -.5), (3000.25, .4, .9), .07, "steel", parent=wr)
rescuers = []
for k, (x, y) in enumerate(((2989, .5), (2993, .5), (3008, .5), (3013, 3), (2991, 4))):
    p = K.person(f"rescuer{k}", ["denim", "orange", "denim", "brown", "denim"][k]); p.location = (x, y, 1.5); rescuers.append(p)
decastro = K.person("decastro", "yellow"); decastro.location = (2996.2, .5, 1.5)
ham = K.empty("HAMMER"); K.tube("hammer", (2997.3, .5, 1.6), (2996.9, .5, 2.5), .12, "steel", parent=ham)
flame = K.cone("flame", 2997.4, .5, 1.5, .7, .3, "orange", verts=8)
bubbles = [K.sphere(f"bub{k}", 0, 0, 0, .22, "white") for k in range(8)]
K.anchor("men", (2991.5, 0, -2.1)); K.anchor("air", (2992, 0, -.4)); K.anchor("water", (2990, 0, -3.3))
K.anchor("tapper", (3000.2, 0, .9)); K.anchor("rescuers", (2991, 0, 3.4)); K.anchor("decastro", (2996.2, 0, 3.4))
K.anchor("fuel", (3006, 0, -1.5)); K.anchor("hole", (2997.5, 0, 1.3)); K.anchor("hammer", (2997, 0, 2.5))

# ================= SET D: the deck plans (x = 6000) =================
K.box("floorD", 5980, 6020, -20, 20, -.2, 0, "concrete", tile=3)
K.box("table", 5996.5, 6003.5, -2.2, 2.2, 0, .9, "wood", tile=2)
K.box("sheet", 5996.9, 6003.1, -1.9, 1.9, .9, .93, (.12, .3, .62), tile=2)
def line(n, x0, x1, y0, y1): K.box(n, x0, x1, y0, y1, .93, .95, "white", tile=1)
# upside-down cross-section drawn on the sheet (keel at the top of the page)
line("l_keel", 5998.5, 6001.5, 1.3, 1.36); line("l_sideL", 5997.6, 5997.66, -1.3, .9); line("l_sideR", 6002.34, 6002.4, -1.3, .9)
line("l_bilL", 5997.6, 5998.5, .9, .96); line("l_bilR", 6001.5, 6002.4, .9, .96)
for k, yy in enumerate((.5, 0, -.5, -1)): line(f"l_deck{k}", 5997.66, 6002.34, yy, yy + .04)
for k, xx in enumerate((5999, 6000, 6001)): line(f"l_wall{k}", xx, xx + .04, -.5, .9)
xmark = K.empty("XMARK", (5999.5, .75, .96))
for a in (.785, -.785):
    b = K.box(f"x{a}", -.35, .35, -.06, .06, 0, .03, "red", tile=1, parent=xmark); b.rotation_euler = (0, 0, a)
for k, (x, y, c) in enumerate(((5995.6, .3, "uniform"), (6004.4, -.4, "yellow"), (6000.5, 2.9, "denim"))):
    p = K.person(f"planner{k}", c); p.location = (x, y, 0)
K.anchor("plans", (6000, -1.9, .95)); K.anchor("xmark", (5999.5, .75, 1))

# ================= SET E: 1947, sinking at sea under tow (x = 9000) =================
K.box("waterE", 8500, 9600, 20, 900, -400, 0, "water", tile=10)
hulkE = K.empty("HULK", (0, 0, 0))
K.box("hulk", -88, 88, 0, 18, -9, 5, "grey", tile=6, parent=hulkE); K.box("hulk_bot", -88, 88, -.05, 18.05, -9.3, -4, "rust", tile=6, parent=hulkE)
K.box("hulk_deck", -88, 88, 0, 18, 5, 5.3, "wood", tile=6, parent=hulkE)
tug = K.box("tug", 9112, 9132, 4, 14, -2, 3, "black", tile=3); K.box("tug_cab", 9118, 9126, 6, 12, 3, 7, "white", tile=2)
towline = K.tube("towline", (9088, 9, 3), (9112, 9, 1), .25, "black")
K.anchor("hulk", (9000, 9, 6))

# ================= camera + animation =================
LOOK_A = (-4, 0, -3)
K.shot(0, (-4, -88, 2), LOOK_A, T(1) - .05, (-4, -80, 0), LOOK_A, 24)
K.shot(T(1), (40, -150, 60), (10, 60, 0), T(2) - .05, (25, -130, 45), (5, 40, 0), 24)
K.shot(T(2), (-30, -80, 0), (-14, 0, -3), T(3) - .05, (-28, -75, 0), (-12, 0, -3), 24)
K.shot(T(3), (-4, -90, 0), LOOK_A, T(4) - .05, (-4, -84, -1), (-4, 0, -4), 24)
K.shot(T(4), (2992, -14, -1.5), (2993, 0, -2.2), T(5) - .05, (2992.5, -12.5, -1.6), (2993, 0, -2.2), 24)
K.shot(T(5), (2991, -10, -2.6), (2992, 0, -3), T(6) - .05, (2991.5, -9.5, -2.5), (2992, 0, -3), 24)
K.shot(T(6), (2996, -18, 0), (2996, 0, 0), T(7) - .05, (2996.5, -17, .5), (2996.5, 0, .3), 24)
K.shot(T(7), (2996, -11, 4.5), (2996.5, 0, 2), T(8) - .05, (2996.5, -10, 4), (2996.8, 0, 2), 24)
K.shot(T(8), (3001, -24, 3), (3001, 0, .5), T(9) - .05, (2999.5, -20, 3), (2999, 0, .8), 24)
K.shot(T(9), (6000, -8.5, 9.5), (6000, 0, .9), T(10) - .05, (6000, -7.5, 8.5), (5999.8, .3, .9), 24)
K.shot(T(10), (2996, -15, -.5), (2995.5, 0, -1), T(11) - .05, (2996, -14, -.3), (2995.5, 0, -1), 24)
K.shot(T(11), (2993, -20, 1.5), (2993, 0, -.5), T(12) - .05, (2993, -22, 2), (2993, 0, -.5), 24)
K.shot(T(12), (-4, -105, 6), LOOK_A, T(13) - .05, (-4, -115, 9), LOOK_A, 24)
tS = W(13, "sank") - .3
K.shot(T(13), (-4, -95, 4), LOOK_A, tS - .05, (-4, -90, 3), LOOK_A, 24)
K.shot(tS, (9065, -240, -8), (9065, 10, -14), T(14) - .05, (9060, -230, -14), (9060, 10, -22), 24)
K.shot(T(14), (2999, -26, 12), (2999, 0, 0), K.TOTAL, (2999, -30, 15), (2999, 0, 0), 24)

# the roll: a quick flash-forward in the hook, then the real roll in sentence 3, back upright in sentence 13
r0, r1 = (0, 0, 0), (0, ROLL, 0)
K.key(ship, "rotation_euler", 0, r0); K.key(ship, "location", 0, (0, 0, 0))
K.key(ship, "rotation_euler", W(0, "rolled") - .2, r0); K.key(ship, "location", W(0, "rolled") - .2, (0, 0, 0))
K.key(ship, "rotation_euler", W(0, "hundreds"), r1, 'CONSTANT'); K.key(ship, "location", W(0, "hundreds"), DROP, 'CONSTANT')
K.key(ship, "rotation_euler", T(1) - .02, r0, 'CONSTANT'); K.key(ship, "location", T(1) - .02, (0, 0, 0), 'CONSTANT')
K.key(ship, "rotation_euler", W(3, "within"), r0); K.key(ship, "location", W(3, "within"), (0, 0, 0))
K.key(ship, "rotation_euler", W(3, "masts") + .4, r1, 'CONSTANT'); K.key(ship, "location", W(3, "masts") + .4, DROP, 'CONSTANT')
K.key(ship, "rotation_euler", W(13, "turned"), r1); K.key(ship, "location", W(13, "turned"), DROP)
K.key(ship, "rotation_euler", W(13, "1943") + .8, r0, 'CONSTANT'); K.key(ship, "location", W(13, "1943") + .8, (0, 0, 0), 'CONSTANT')


# torpedoes + splashes + damage
for k in range(3):
    t0 = T(2) + k * .55; hit = t0 + .9
    K.show(torps[k], t0, hit); K.move(torps[k], t0, (-60, 0, -4 - k), hit, (-17.5, 0, -4 - k), ease=False)
    K.show(splashes[k], hit, hit + 1.0); K.grow(splashes[k], hit, hit + .4)
    K.show(holes[k], hit)
# set C: water rises, tapping, cutting, the hole, bubbles, rescue
K.key(inwater, "scale", 0, (1, 1, .7)); K.key(inwater, "scale", T(5), (1, 1, .8)); K.key(inwater, "scale", TE(5), (1, 1, 1.15))
K.key(inwater, "scale", W(10, "air"), (1, 1, 1.2)); K.key(inwater, "scale", TE(10), (1, 1, 1.7))
K.bob(wr, W(6, "tapping") - .3, T(7), .18, 9)
K.show(flame, W(8, "torch"), W(8, "so")); K.pulse_scale(flame, W(8, "torch"), W(8, "so"), .7, 1.3, .25)
K.show(ham, W(7, "cut"))
K.bob(ham, W(8, "air"), TE(9) + 1, .15, 18)
K.bob(ham, T(10), T(10) + .6, .15, 18)
K.move(patch, T(10) + .5, (2997.5, 0, 1.25), T(10) + 1.3, (2992.5, 0, 1.75))
for k, b in enumerate(bubbles):
    t0 = T(10) + .8 + k * .35
    K.show(b, t0, t0 + 1.2); K.move(b, t0, (2997.5 + (k % 3 - 1) * .4, .4, -1.5), t0 + 1.2, (2997.5, .4, 4.5), ease=False)
# sailors climb out one by one
for k, p in enumerate(men + [tapper]):
    t0 = W(11, "pulled") - 1.6 + k * .7; x0 = p.location.x; z0 = p.location.z
    K.move(p, t0, (x0, .4, z0), t0 + .5, (2997.5, .4, z0), ease=True)
    K.move(p, t0 + .5, (2997.5, .4, z0), t0 + .9, (2997.5, .4, 1.5), ease=True)
    K.move(p, t0 + .9, (2997.5, .4, 1.5), t0 + 1.3, (2985.5 + k * 1.2, -1.5, 1.5), ease=True)
# 1947: the empty hulk sinks under tow
K.move(hulkE, T(13), (9000, 0, 0), K.TOTAL, (9000, 0, -55))
K.show(towline, None, W(13, "sank") + .8)
K.finish()

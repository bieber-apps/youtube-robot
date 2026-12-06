"""Shared drawing helpers (cairo)."""
import math, os, json
import cairo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1080, 1920
PALETTE = {"gold": "#FFB81C", "red": "#FF3B4E", "green": "#1FD17A", "blue": "#3DA5FF", "purple": "#C04BFF",
           "orange": "#FF7A1A", "teal": "#00C2B8", "pink": "#FF6FB5", "white": "#FFFFFF", "lime": "#9BE15D"}
AUTO = ["#1FD17A", "#FF4D5E", "#FFB81C", "#3DA5FF", "#C04BFF", "#FF7A1A", "#00C2B8", "#9BE15D", "#FF6FB5", "#8C9EFF"]

def hexc(h, a=1.0):
    h = PALETTE.get(h, h).lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

clamp = lambda x, a=0.0, b=1.0: max(a, min(b, x))
ease = lambda u: 1 - (1 - clamp(u)) ** 3
def ease_back(u):
    u = clamp(u); c1 = 1.9; c3 = c1 + 1
    return max(.001, 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2)
def lin(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)

def font(cr, fam, size):
    cr.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(size)

def has_glyphs(s):
    return all(ord(ch) < 0x2000 for ch in s)

def text(cr, s, x, y, size=40, rgba=(1, 1, 1, 1), align="left", fam="Poppins", stroke=0):
    if not has_glyphs(s): fam = "Inter"
    font(cr, fam, size); e = cr.text_extents(s)
    if align == "center": x -= e.x_advance / 2
    elif align == "right": x -= e.x_advance
    if stroke:
        cr.move_to(x, y); cr.text_path(s); cr.set_source_rgba(0, 0, 0, rgba[3] * .85)
        cr.set_line_width(stroke); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()
    cr.move_to(x, y); cr.set_source_rgba(*rgba); cr.show_text(s)
    return e.x_advance

def tw(cr, s, size, fam="Poppins"):
    if not has_glyphs(s): fam = "Inter"
    font(cr, fam, size); return cr.text_extents(s).x_advance

def fit_size(cr, s, size, maxw, fam="Poppins"):
    while size > 18 and tw(cr, s, size, fam) > maxw: size -= 2
    return size

def rrect(cr, x, y, w, h, r):
    r = min(r, h / 2, max(w, .1) / 2); cr.new_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cr.close_path()

_flags = {}
def flag_surface(code):
    code = code.lower()
    if code not in _flags:
        p = os.path.join(ROOT, "assets", "flags", f"{code}.png")
        _flags[code] = cairo.ImageSurface.create_from_png(p) if os.path.exists(p) else None
    return _flags[code]

def flag(cr, code, x, y, r, a=1.0, ring=(1, 1, 1)):
    if r <= 1: return
    cr.save(); cr.new_path(); cr.arc(x, y, r + max(3, r * .06), 0, 2 * math.pi); cr.set_source_rgba(*ring[:3], a); cr.fill()
    cr.arc(x, y, r, 0, 2 * math.pi); cr.clip(); s = flag_surface(code)
    if s is None:
        cr.set_source_rgba(.3, .35, .5, a); cr.paint()
    else:
        sc = 2 * r / s.get_width(); cr.translate(x - r, y - r); cr.scale(sc, sc); cr.set_source_surface(s, 0, 0); cr.paint_with_alpha(a)
    cr.restore()

def flag_rect(cr, code, cx, cy, w, a=1.0):
    """Full (square) flag in a rounded card."""
    s = flag_surface(code); h = w
    cr.save(); cr.new_path(); rrect(cr, cx - w / 2 - 8, cy - h / 2 - 8, w + 16, h + 16, 30); cr.set_source_rgba(1, 1, 1, a); cr.fill()
    rrect(cr, cx - w / 2, cy - h / 2, w, h, 24); cr.clip()
    if s is not None:
        sc = w / s.get_width(); cr.translate(cx - w / 2, cy - h / 2); cr.scale(sc, sc); cr.set_source_surface(s, 0, 0); cr.paint_with_alpha(a)
    cr.restore()

def glow(cr, x, y, r, col, a):
    c = hexc(col); g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *c[:3], a); g.add_color_stop_rgba(1, *c[:3], 0)
    cr.new_path(); cr.set_source(g); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()

def crown(cr, x, y, s, a=1.0):
    cr.save(); cr.translate(x, y); cr.scale(s, s)
    cr.move_to(-50, 30); cr.line_to(-58, -22); cr.line_to(-25, 2); cr.line_to(0, -38); cr.line_to(25, 2); cr.line_to(58, -22); cr.line_to(50, 30); cr.close_path()
    g = cairo.LinearGradient(0, -38, 0, 30); g.add_color_stop_rgba(0, 1, .9, .4, a); g.add_color_stop_rgba(1, 1, .62, .05, a)
    cr.set_source(g); cr.fill_preserve(); cr.set_source_rgba(.4, .25, 0, a); cr.set_line_width(3); cr.stroke()
    for px, py in ((-58, -22), (0, -38), (58, -22)):
        cr.arc(px, py, 7, 0, 2 * math.pi); cr.set_source_rgba(1, .95, .6, a); cr.fill()
    cr.restore()

def background():
    bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c0 = cairo.Context(bg)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, .03, .04, .09); g.add_color_stop_rgb(1, .05, .065, .14)
    c0.set_source(g); c0.paint(); c0.set_source_rgba(1, 1, 1, .028)
    for yy in range(0, H, 36):
        for xx in range(0, W, 36): c0.arc(xx, yy, 1.4, 0, 2 * math.pi); c0.fill()
    return bg

def fmt(v, prefix="", suffix="", decimals=None):
    if decimals is None: decimals = 0 if abs(v) >= 100 or float(v).is_integer() else 1
    s = f"{abs(v):,.{decimals}f}"
    return ("-" if v < 0 else "") + prefix + s + suffix

# ---------- maps ----------
REGIONS = {"africa": (-18, 52, -35, 38), "europe": (-25, 45, 34, 71), "world": (-170, 190, -58, 84),
           "asia": (25, 150, -11, 56), "south_america": (-82, -34, -56, 13), "north_america": (-170, -50, 7, 84),
           "middle_east": (25, 63, 12, 42)}
_world = None
def world():
    global _world
    if _world is None: _world = json.load(open(os.path.join(ROOT, "assets", "world.json")))
    return _world

class MapView:
    def __init__(self, region, box=(70, 300, 940, 1000)):
        lon0, lon1, lat0, lat1 = REGIONS[region]
        bx, by, bw, bh = box
        kx = math.cos(math.radians((lat0 + lat1) / 2)) if region != "world" else 1.0
        s = min(bw / ((lon1 - lon0) * kx), bh / (lat1 - lat0))
        ox = bx + (bw - (lon1 - lon0) * kx * s) / 2; oy = by + (bh - (lat1 - lat0) * s) / 2
        self.p = lambda lon, lat: (ox + (lon - lon0) * kx * s, oy + (lat1 - lat) * s)
        self.paths = {}
        for c in world():
            rings = [[self.p(x, y) for x, y in r] for r in c["rings"]]
            # keep countries whose points touch the region
            if any(lon0 - 5 <= x <= lon1 + 5 and lat0 - 5 <= y <= lat1 + 5 for r in c["rings"] for x, y in r[::10]):
                self.paths[c["iso2"].upper()] = rings
        self.base = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cm = cairo.Context(self.base)
        cm.rectangle(0, 250, W, 1150); cm.clip()
        for iso in self.paths:
            self.path(cm, iso); cm.set_source_rgba(.17, .21, .33, 1); cm.fill_preserve()
            cm.set_source_rgba(.05, .07, .14, 1); cm.set_line_width(2); cm.stroke()

    def path(self, cr, iso):
        for ring in self.paths.get(iso.upper(), []):
            cr.move_to(*ring[0])
            for p in ring[1:]: cr.line_to(*p)
            cr.close_path()

    def center(self, iso):
        rings = self.paths.get(iso.upper(), [])
        if not rings: return (540, 800)
        big = max(rings, key=len); xs = [p[0] for p in big]; ys = [p[1] for p in big]
        return (sum(xs) / len(xs), sum(ys) / len(ys))

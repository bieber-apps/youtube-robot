"""Overlays, captions and sound for History Cutaway videos, driven by overlays.json."""
import json, math, os, re, subprocess, sys
import cairo
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "engine"))
from draw import hexc, ease, ease_back, lin, clamp, text, tw, fit_size, rrect, glow, W, H
import audio

FPS = 30

class Ctx:
    def __init__(self, folder, story, tj, meta):
        self.folder, self.story, self.S = folder, story, tj["sents"]; self.total = meta["total"]; self.cuts = meta["cuts"]
        p = os.path.join(folder, "anchors.json"); self.AN = json.load(open(p)) if os.path.exists(p) else {}
        self.items = json.load(open(os.path.join(folder, "overlays.json"))) if os.path.exists(os.path.join(folder, "overlays.json")) else []
        self.nf = int(self.total * FPS) + 1
    def ref(self, r, default=None):
        """'3' sentence start | '3:word' word start | 'e3' sentence end | 'end' | number (seconds) | any of these + '+0.5'/'-1'."""
        if r is None: return default
        if isinstance(r, (int, float)): return float(r)
        m = re.match(r"^(.*?)([+-]\d+(?:\.\d+)?)?$", str(r).strip()); base, off = m.group(1), float(m.group(2) or 0)
        if base == "end": return self.total + off
        if base.startswith("e") and base[1:].isdigit(): return self.S[int(base[1:])][-1]["e"] + off
        si, _, w = base.partition(":"); si = int(si)
        if not w: return self.S[si][0]["s"] + off
        k = w.lower()
        for x in self.S[si]:
            if x["w"].lower().strip(",.?!\"'").startswith(k) or x.get("sp", "").startswith(k): return x["s"] + off
        for x in self.S[si]:
            if k in x["w"].lower(): return x["s"] + off
        print(f"WARNING overlay ref {r!r}: word not found; using sentence start"); return self.S[si][0]["s"] + off
    def anc(self, t, name):
        fr = str(min(self.nf, max(1, int(round(t * FPS)) + 1)))
        d = self.AN.get(fr) or self.AN.get("1") or {}
        if name not in d: return 540, 900, False
        x, y, z = d[name]; return x, y, z > 0

def _alpha(t, a, b, f=.3): return clamp(min(lin(t, a, a + f), 1 - lin(t, b - f, b)))

def label(cr, c, t, it):
    a0, a1 = c.ref(it["from"]), c.ref(it.get("to"), c.total); a = _alpha(t, a0, a1, .25)
    if a <= 0: return
    x, y, vis = c.anc(t, it["anchor"])
    if not vis or not (-200 < x < 1280 and -200 < y < 2100): return
    txt = it["text"]; colr = it.get("color", "gold"); sz = 40; w = tw(cr, txt, sz) + 48
    lx, ly = clamp(x + it.get("dx", 0), w / 2 + 24, 1056 - w / 2), clamp(y + it.get("dy", -160), 250, 1250)
    u = ease_back(lin(t, a0, a0 + .35)); g = ease(lin(t, a0, a0 + .25))
    cr.set_source_rgba(1, 1, 1, .9 * a); cr.set_line_width(4); cr.move_to(x, y); cr.line_to(x + (lx - x) * g, y + (ly - y) * g); cr.stroke()
    cr.new_path(); cr.arc(x, y, 11 * u, 0, 2 * math.pi); cr.set_source_rgba(*hexc(colr)[:3], a); cr.fill()
    cr.new_path(); cr.arc(x, y, 11 * u, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, a); cr.set_line_width(3); cr.stroke()
    cr.save(); cr.translate(lx, ly); cr.scale(u, u)
    cr.set_source_rgba(.04, .05, .1, .82 * a); rrect(cr, -w / 2, -36, w, 72, 36); cr.fill()
    cr.set_source_rgba(*hexc(colr)[:3], a); cr.set_line_width(3); rrect(cr, -w / 2, -36, w, 72, 36); cr.stroke()
    text(cr, txt, 0, 14, size=sz, rgba=(1, 1, 1, a), align="center"); cr.restore()

def dim(cr, c, t, it):
    a0, a1 = c.ref(it["from"]), c.ref(it.get("to"), c.total); a = _alpha(t, a0, a1, .25)
    if a <= 0: return
    x1, y1, v1 = c.anc(t, it["a"]); x2, y2, v2 = c.anc(t, it["b"])
    if not (v1 and v2): return
    horiz = it.get("horizontal", False); g = ease(lin(t, a0, a0 + .6)); txt = it["text"]
    cr.set_source_rgba(1, 1, 1, a); cr.set_line_width(5)
    if not horiz:
        x = max(x1, x2) + it.get("side", 60); yb = y1 + (y2 - y1) * g
        cr.move_to(x - 18, y1); cr.line_to(x + 18, y1); cr.move_to(x, y1); cr.line_to(x, yb); cr.stroke()
        if g > .98: cr.move_to(x - 18, y2); cr.line_to(x + 18, y2); cr.stroke()
        px, py = x + 30, (y1 + y2) / 2
    else:
        y = max(y1, y2) + it.get("side", 60); xb = x1 + (x2 - x1) * g
        cr.move_to(x1, y - 18); cr.line_to(x1, y + 18); cr.move_to(x1, y); cr.line_to(xb, y); cr.stroke()
        if g > .98: cr.move_to(x2, y - 18); cr.line_to(x2, y + 18); cr.stroke()
        px, py = (x1 + x2) / 2, y + 70
    sz = 58; w = tw(cr, txt, sz) + 44; u = ease_back(lin(t, a0 + .4, a0 + .75))
    cx = clamp(px + (w / 2 if not horiz else 0), w / 2 + 20, 1060 - w / 2)
    cr.save(); cr.translate(cx, clamp(py, 260, 1250)); cr.scale(u, u)
    cr.set_source_rgba(*hexc(it.get("color", "gold"))[:3], a); rrect(cr, -w / 2, -42, w, 84, 20); cr.fill()
    text(cr, txt, 0, 20, size=sz, rgba=(.04, .05, .1, a), align="center"); cr.restore()

def trace(cr, c, t, it):
    a0, a1 = c.ref(it["from"]), c.ref(it.get("to"), c.total); a = _alpha(t, a0, a1)
    if a <= 0: return
    pts = [c.anc(t, n) for n in it["points"]]
    if not all(p[2] for p in pts): return
    g0, g1 = c.ref(it.get("grow_from"), a0), c.ref(it.get("grow_to"), a0 + .01); prog = ease(lin(t, g0, g1)) * (len(pts) - 1)
    colr = hexc(it.get("color", "gold")); width = it.get("width", 9)
    path = [pts[0][:2]]
    for i in range(1, len(pts)):
        if prog >= i: path.append(pts[i][:2])
        else:
            u = prog - (i - 1)
            if u > 0: path.append((pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * u, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * u))
            break
    if len(path) < 2: return
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    for lw, al in ((width * 3, .35), (width, 1)):
        cr.new_path(); cr.move_to(*path[0])
        for p in path[1:]: cr.line_to(*p)
        cr.set_source_rgba(*colr[:3], al * a); cr.set_line_width(lw); cr.stroke()
    xe, ye = path[-1]; glow(cr, xe, ye, 50, it.get("color", "gold"), .8 * a)
    cr.new_path(); cr.arc(xe, ye, 10, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, a); cr.fill()

def card(cr, c, t, it, lines=None, a0=None, a1=None):
    a0 = c.ref(it["from"]) if a0 is None else a0; a1 = c.ref(it.get("to"), c.total) if a1 is None else a1
    a = _alpha(t, a0, a1)
    if a <= 0: return
    lines = lines or it["lines"]; u = ease_back(lin(t, a0, a0 + .4))
    cr.save(); cr.translate(540, it.get("y", 350)); cr.scale(u, u); yy = 0
    for txt, sz, colr in lines:
        sz = fit_size(cr, txt, sz, 980); text(cr, txt, 0, yy, size=sz, rgba=(*hexc(colr)[:3], a), align="center", stroke=12); yy += sz * 1.15
    cr.restore()

def counter(cr, c, t, it):
    a0, a1 = c.ref(it["from"]), c.ref(it.get("to"), c.total)
    if not (a0 <= t <= a1): return
    dur = c.ref(it.get("count_to"), a0 + 1.2) - a0
    v = it.get("start", 0) + (it["end"] - it.get("start", 0)) * ease(lin(t, a0, a0 + max(.2, dur)))
    s = it.get("format", "{:,.0f}").format(v)
    lines = [(s, it.get("size", 130), it.get("color", "gold"))] + ([(it["sub"], 54, "white")] if it.get("sub") else [])
    card(cr, c, t, it, lines, a0, a1)

def pill(cr, c, t, it):
    a0, a1 = c.ref(it["from"]), c.ref(it.get("to"), c.total); a = _alpha(t, a0, a1)
    if a <= 0: return
    sz = it.get("size", 60); u = ease_back(lin(t, a0, a0 + .35)); w = tw(cr, it["text"], sz) + 60
    cr.save(); cr.translate(540, it.get("y", 340)); cr.scale(u, u); cr.rotate(it.get("tilt", -.03))
    cr.set_source_rgba(*hexc(it.get("color", "red"))[:3], a); rrect(cr, -w / 2, -sz * .85, w, sz * 1.7, sz * .85); cr.fill()
    text(cr, it["text"], 0, sz * .36, size=sz, rgba=(1, 1, 1, a), align="center"); cr.restore()

def _icon(cr, x, y, s, rgba):
    cr.new_path(); cr.set_source_rgba(*rgba); cr.arc(x, y - s * .55, s * .28, 0, 2 * math.pi); cr.fill()
    rrect(cr, x - s * .32, y - s * .22, s * .64, s * .78, s * .22); cr.fill()

def grid(cr, c, t, it):
    """Icon grid infographic: total people/items; steps recolour the first `count` icons (or last if from_end) and show a heading."""
    a0, a1 = c.ref(it["from"]), c.ref(it.get("to"), c.total); a = _alpha(t, a0, a1, .4)
    if a <= 0: return
    cr.set_source_rgba(.02, .03, .07, .72 * a); cr.paint()
    n = it["total"]; cols = it.get("cols", 10); s = min(72, 900 / cols); x0 = 540 - (cols - 1) * s / 2; y0 = it.get("y", 700)
    colors = [(1, 1, 1, a)] * n; head = it.get("title")
    for st in it.get("steps", []):
        if t >= c.ref(st["at"]):
            rng = range(n - st["count"], n) if st.get("from_end") else range(st.get("offset", 0), st.get("offset", 0) + st["count"])
            for i in rng: colors[i] = (*hexc(st["color"])[:3], a * st.get("alpha", 1))
            head = st.get("title", head); head_t = c.ref(st["at"])
    for i in range(n):
        r, k = divmod(i, cols); app = ease_back(lin(t, a0 + .2 + i * min(.012, 1.2 / n), a0 + .5 + i * min(.012, 1.2 / n)))
        _icon(cr, x0 + k * s, y0 + r * s * 1.05, s * .8 * app, colors[i])
    if head:
        cr.save(); cr.translate(540, it.get("title_y", 360)); yy = 0
        for txt, sz, colr in head:
            sz = fit_size(cr, txt, sz, 980); text(cr, txt, 0, yy, size=sz, rgba=(*hexc(colr)[:3], a), align="center", stroke=12); yy += sz * 1.15
        cr.restore()

def night(cr, c, t, it):
    a = ease(lin(t, c.ref(it["from"]), c.ref(it["from"]) + .8)) * (1 - ease(lin(t, c.ref(it.get("to"), 1e9), c.ref(it.get("to"), 1e9) + .5)))
    if a <= 0: return
    cr.set_operator(cairo.OPERATOR_MULTIPLY); cr.set_source_rgba(.32, .40, .62, a); cr.paint(); cr.set_operator(cairo.OPERATOR_OVER)
    g = cairo.LinearGradient(0, 0, 0, 900); g.add_color_stop_rgba(0, .02, .03, .1, .55 * a); g.add_color_stop_rgba(1, .02, .03, .1, 0)
    cr.set_source(g); cr.paint()

def tint(cr, c, t, it):
    a = _alpha(t, c.ref(it["from"]), c.ref(it.get("to"), c.total), .5) * it.get("strength", .35)
    if a <= 0: return
    cr.set_source_rgba(*hexc(it.get("color", "red"))[:3], a); cr.paint()

def spotlight(cr, c, t, it):
    a0, a1 = c.ref(it["from"]), c.ref(it.get("to"), c.total); a = _alpha(t, a0, a1, .5)
    if a <= 0: return
    x, y, vis = c.anc(t, it["anchor"])
    if not vis: return
    ang = math.pi / 2 + .55 * math.sin((t - a0) * 1.1); L = 1500; sp = .13
    p1 = (x + L * math.cos(ang - sp), y + L * math.sin(ang - sp)); p2 = (x + L * math.cos(ang + sp), y + L * math.sin(ang + sp))
    g = cairo.RadialGradient(x, y, 10, x, y, L); g.add_color_stop_rgba(0, 1, .97, .8, .55 * a); g.add_color_stop_rgba(1, 1, .97, .8, 0)
    cr.new_path(); cr.move_to(x, y); cr.line_to(*p1); cr.line_to(*p2); cr.close_path(); cr.set_source(g); cr.fill()
    glow(cr, x, y, 60, "#FFF6CC", .9 * a)

def question(cr, c, t, it):
    a0 = c.ref(it["from"])
    if t < a0: return
    a = ease(lin(t, a0, a0 + .4)); cr.set_source_rgba(.02, .03, .07, .6 * a); cr.paint()
    card(cr, c, t, it, it["lines"], a0, c.total + 5)
    b = c.ref(it.get("bubble"), a0 + 1.0); k = ease_back(lin(t, b - .1, b + .25))
    if k > .01:
        cr.save(); cr.translate(540, it.get("y", 640) + 380); cr.scale(k * 1.3, k * 1.3)
        cr.set_source_rgba(*hexc("gold")); rrect(cr, -70, -52, 140, 92, 26); cr.fill()
        cr.move_to(-20, 38); cr.line_to(-36, 66); cr.line_to(6, 38); cr.close_path(); cr.fill()
        for dx in (-34, 0, 34): cr.new_path(); cr.arc(dx, -6, 10, 0, 2 * math.pi); cr.set_source_rgba(.04, .05, .1, 1); cr.fill()
        cr.restore()

DRAW = {"label": label, "dim": dim, "trace": trace, "card": card, "title": card, "counter": counter, "pill": pill, "grid": grid,
        "night": night, "tint": tint, "spotlight": spotlight, "question": question}
BACK = ("night", "tint", "spotlight")

def chunks(c):
    out = []
    for s in c.S:
        cur = []
        for w in s:
            cur.append(w)
            if len(cur) == 3 or w["w"][-1] in ",.?!": out.append(cur); cur = []
        if cur: out.append(cur)
    res = []
    for i, ch in enumerate(out):
        cs = ch[0]["s"] - .05; ce = out[i + 1][0]["s"] - .05 if i + 1 < len(out) else c.total
        if ce - ch[-1]["e"] > .6: ce = ch[-1]["e"] + .45
        res.append((cs, ce, ch))
    return res

def captions(cr, c, t, CH, hot):
    for cs, ce, words in CH:
        if not (cs <= t < ce): continue
        disp = [w["w"].upper() for w in words]; size = 74; gap = 46
        total = lambda sz: sum(tw(cr, d, sz) for d in disp) + gap * (len(disp) - 1)
        while total(size) > 960: size -= 4
        x = 540 - total(size) / 2; y = 1400; pop = ease_back(lin(t, cs, cs + .18))
        for w, d in zip(words, disp):
            active = w["s"] - .03 <= t < w["e"] + .05; spoken = t >= w["s"] - .03
            key = w["w"].lower().strip(".,?!")
            colr = hexc(hot.get(key, "gold")) if active else ((1, 1, 1, 1) if spoken else (1, 1, 1, .55))
            wd = tw(cr, d, size); cr.save(); cr.translate(x + wd / 2, y); sc = pop * (1.04 if active else 1); cr.scale(sc, sc)
            text(cr, d, -wd / 2, 0, size=size, rgba=colr, stroke=12); cr.restore(); x += wd + gap
        break

def overlay(cr, c, t, CH, hot):
    for it in c.items:
        if it["type"] in BACK: DRAW[it["type"]](cr, c, t, it)
    g = cairo.RadialGradient(540, 900, 500, 540, 900, 1250); g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, .35)
    cr.set_source(g); cr.paint()
    for it in c.items:
        if it["type"] not in BACK: DRAW[it["type"]](cr, c, t, it)
    for cu in c.cuts:
        if cu <= t < cu + .12: cr.set_source_rgba(1, 1, 1, .22 * (1 - (t - cu) / .12)); cr.paint()
    cr.set_source_rgba(1, 1, 1, .15); rrect(cr, 60, 170, 960, 8, 4); cr.fill()
    cr.set_source_rgba(*hexc("gold")); rrect(cr, 60, 170, max(8, 960 * t / c.total), 8, 4); cr.fill()
    captions(cr, c, t, CH, hot)
    src = c.story.get("sources")
    if src: text(cr, "Sources: " + ", ".join(src)[:70], 540, 1530, fam="Inter", size=22, rgba=(1, 1, 1, .35), align="center")

def frame(c, i, surf, CH, hot):
    t = (i - 1) / FPS; cr = cairo.Context(surf); p = os.path.join(c.folder, "frames", f"{i:05d}.png")
    if os.path.exists(p):
        img = cairo.ImageSurface.create_from_png(p); cr.save(); cr.scale(W / img.get_width(), H / img.get_height())
        cr.set_source_surface(img, 0, 0); cr.get_source().set_filter(cairo.FILTER_BEST); cr.paint(); cr.restore()
    else:
        cr.set_source_rgb(.2, .2, .2); cr.paint()
    overlay(cr, c, t, CH, hot)

def events(c):
    ev = [("boom_soft", .05)] + [("whoosh", cu - .25) for cu in c.cuts]
    for it in c.items:
        tp = it["type"]; a0 = c.ref(it.get("from"), 0)
        if tp in ("label", "pill", "dim"): ev.append(("pop", a0))
        if tp == "counter": ev.append(("ding_hi", c.ref(it.get("count_to"), a0 + 1.2)))
        if tp == "pill" and it.get("impact", True): ev.append(("boom", a0))
        if tp == "grid":
            ev.append(("riser", a0 - 1.2))
            for st in it.get("steps", []): ev.append(("boom_mid", c.ref(st["at"])))
        if tp == "question": ev.append(("pop", c.ref(it.get("bubble"), a0 + 1)))
        if it.get("sound"): ev.append((it["sound"], c.ref(it.get("sound_at"), a0)))
        if it.get("silence"): ev.append(("gap", a0))
    return ev

def mix(c, out_wav):
    v = audio.load(os.path.join(c.folder, "voice.wav"))
    audio.mix([(0.0, v)], events(c), c.total, out_wav, music_start=(c.cuts[0] if c.cuts else 2), seed=hash(c.story["id"]) % 3, music_level=.26)

def _ctx(folder, story, tj, meta): return Ctx(folder, story, tj, meta)

def preview(folder, story, tj, meta, times):
    c = _ctx(folder, story, tj, meta); CH = chunks(c); hot = {k.lower(): v for k, v in story.get("hot", {}).items()}
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); paths = []
    for t in times:
        i = int(round(t * FPS)) + 1; frame(c, i, surf, CH, hot); p = os.path.join(folder, f"preview_{t:05.1f}.png"); surf.write_to_png(p); paths.append(p)
    from PIL import Image
    ims = [Image.open(p).convert("RGB").resize((270, 480)) for p in paths]
    sh = Image.new("RGB", (270 * min(6, len(ims)), 480 * ((len(ims) + 5) // 6)))
    for k, im in enumerate(ims): sh.paste(im, ((k % 6) * 270, (k // 6) * 480))
    sh.save(os.path.join(folder, "preview_sheet.png"))

def full(folder, story, tj, meta, out_mp4):
    c = _ctx(folder, story, tj, meta); CH = chunks(c); hot = {k.lower(): v for k, v in story.get("hot", {}).items()}
    wav = os.path.join(folder, "mix.wav"); mix(c, wav)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_mp4], stdin=subprocess.PIPE)
    for i in range(1, c.nf + 1):
        frame(c, i, surf, CH, hot); surf.flush(); ff.stdin.write(surf.get_data())
    ff.stdin.close(); ff.wait()

def sheet(mp4, out_jpg):
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4], capture_output=True, text=True).stdout)
    n = int(dur * FPS); sel = "+".join(f"eq(n\\,{int(n * k / 12)})" for k in range(12))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp4, "-vf", f"select='{sel}',scale=180:-1,tile=6x2", "-frames:v", "1", out_jpg], check=True)

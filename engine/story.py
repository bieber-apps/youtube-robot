"""Render a narrated data-story Short from a storyboard + word timings.

usage: python engine/story.py storyboard.json timings.json audio.wav out.mp4 [preview_times]
"""
import math, json, subprocess, sys
import numpy as np, cairo
from draw import *

FPS = 60

class Ctx:
    def __init__(self, sb, tj):
        self.sb = sb; self.S = tj["sents"]; self.dur = tj["dur"]; self.total = self.dur + 0.8
    def ws(self, si): return self.S[si][0]["s"]
    def we(self, si): return self.S[si][-1]["e"]
    def at(self, ref, default=None):
        """ref = 'sentence:wordprefix' or 'sentence' -> time the word starts."""
        if ref is None: return default
        if isinstance(ref, (int, float)): return self.ws(int(ref))
        si, _, w = str(ref).partition(":")
        si = int(si)
        if not w: return self.ws(si)
        key = w.lower().strip(",.?!")
        for x in self.S[si]:
            if x["w"].lower().strip(",.?!\"'").startswith(key): return x["s"]
        for x in self.S[si]:
            if key in x["w"].lower(): return x["s"]
        print(f"warning: word '{w}' not found in sentence {si}; using sentence start", file=sys.stderr)
        return self.ws(si)
    def end_of(self, ref):
        si, _, w = str(ref).partition(":"); si = int(si)
        if not w: return self.we(si)
        st = self.at(ref)
        for x in self.S[si]:
            if x["s"] == st: return x["e"]
        return self.we(si)

# ---------------- scenes ----------------
def sc_hook(cr, t, s, c, t0, t1):
    col = s.get("color", "red")
    pulse = .5 + .5 * math.sin(t * 5)
    glow(cr, 540, 560, 650, col, .18 + .06 * pulse)
    fa = ease(lin(t, t0, t0 + .35))
    flags = s.get("flags") or ([s["flag"]] if s.get("flag") else [])
    n = len(flags)
    for k, f in enumerate(flags):
        r = (150 if n == 1 else 115) * ease_back(lin(t, t0 + k * .1, t0 + .5 + k * .1))
        x = 540 if n == 1 else 540 + (k - (n - 1) / 2) * 260
        flag(cr, f, x, 520, r, fa, ring=hexc(col)[:3])
    if s.get("arrow") in ("down", "up") and t > t0 + .3 and n:
        ba = ease(lin(t, t0 + .3, t0 + .6)); cr.save(); cr.translate(540 + (120 if n == 1 else 0), 640); cr.scale(ba, ba)
        cr.arc(0, 0, 46, 0, 2 * math.pi); cr.set_source_rgba(*hexc(col)); cr.fill()
        cr.set_source_rgba(1, 1, 1, 1); cr.set_line_width(10); cr.set_line_cap(cairo.LINE_CAP_ROUND)
        d = 1 if s["arrow"] == "down" else -1
        cr.move_to(0, -20 * d); cr.line_to(0, 18 * d); cr.stroke(); cr.move_to(-16, 4 * d); cr.line_to(0, 20 * d); cr.line_to(16, 4 * d); cr.stroke(); cr.restore()
    a = c.at(s.get("count_at"), t0 + .2); b = c.end_of(s["count_end"]) if s.get("count_end") else a + 1.5
    v = s["value"] * ease(lin(t, a, b))
    shake = (math.sin(t * 90) * 6 * (1 - lin(t, b, b + .35))) if t > b else 0
    txt = fmt(v, s.get("prefix", ""), s.get("suffix", ""), s.get("decimals"))
    size = fit_size(cr, fmt(s["value"], s.get("prefix", ""), s.get("suffix", ""), s.get("decimals")), 170, 960)
    text(cr, txt, 540 + shake, 905, size=size, rgba=hexc(col), align="center")
    if s.get("label"): text(cr, s["label"], 540, 990, size=fit_size(cr, s["label"], 44, 940), rgba=(1, 1, 1, .8 * fa), align="center")
    if s.get("stamp"):
        st = c.at(s.get("stamp_at"), t0 + 1.0)
        if t > st:
            u = ease_back(lin(t, st, st + .35)); cr.save(); cr.translate(540, 1085); cr.scale(u, u); cr.rotate(-.05)
            sz = fit_size(cr, s["stamp"], 46, 860); wv = tw(cr, s["stamp"], sz) + 60
            cr.set_source_rgba(1, 1, 1, 1); rrect(cr, -wv / 2, -42, wv, 84, 16); cr.fill()
            text(cr, s["stamp"], 0, 16, size=sz, rgba=hexc("#0B1020"), align="center"); cr.restore()

def _bars(cr, rows, pre, suf, x0=210, top=520, slot=170, bh=104, maxv=700, maxw=620):
    for r in rows:
        a = r["a"]
        if a <= 0: continue
        y = top + r["pos"] * slot; w = max(10, r["v"] / maxv * maxw); col = hexc(r["color"])
        lg = cairo.LinearGradient(x0, 0, x0 + w, 0)
        lg.add_color_stop_rgba(0, col[0] * .7, col[1] * .7, col[2] * .7, a); lg.add_color_stop_rgba(1, *col[:3], a)
        cr.set_source(lg); rrect(cr, x0, y, w, bh, 20); cr.fill()
        cr.set_source_rgba(1, 1, 1, .1 * a); rrect(cr, x0, y, w, bh * .45, 20); cr.fill()
        if r.get("flag"): flag(cr, r["flag"], x0 - 75, y + bh / 2, min(52, bh * .5), a)
        nm = r.get("name", ""); ns = min(40, bh * .38)
        vt = fmt(r["v"], pre, suf, r.get("decimals"))
        if tw(cr, nm, ns) + 50 < w:
            text(cr, nm, x0 + 26, y + bh / 2 + ns * .35, size=ns, rgba=(.04, .05, .1, a))
            text(cr, vt, x0 + w + 20, y + bh / 2 + ns * .4, size=ns * 1.1, rgba=(1, 1, 1, a))
        else:
            nw = text(cr, nm, x0 + w + 20, y + bh / 2 + ns * .35, size=ns, rgba=(1, 1, 1, a))
            text(cr, vt, x0 + w + 20 + nw + 16, y + bh / 2 + ns * .35, size=ns * .9, fam="Inter", rgba=(1, 1, 1, .75 * a))

def sc_bars(cr, t, s, c, t0, t1):
    rows0 = s["rows"]; then = s.get("then"); n = len(rows0)
    accent = s.get("color", "gold")
    glow(cr, 540, 700, 600, rows0[0].get("color", accent), .10)
    fa = ease(lin(t, t0, t0 + .3))
    ft = c.at(then["at"]) if then else 1e9
    title = then.get("year", s.get("year", "")) if t > ft + .3 else s.get("year", "")
    tcol = then.get("year_color", "red") if (then and t > ft + .3) else accent
    if title: text(cr, str(title), 80, 400, size=fit_size(cr, str(title), 150, 920), rgba=(*hexc(tcol)[:3], fa))
    if s.get("subtitle"): text(cr, s["subtitle"], 84, 455, fam="Inter", size=36, rgba=(1, 1, 1, .7 * fa))
    slot = min(170, 700 / max(n, 1)); bh = slot * .62
    allv = [r["value"] for r in rows0] + ([r["value"] for r in then["rows"]] if then else [])
    maxv = max(allv) * 1.08
    for k, r in enumerate(rows0): r.setdefault("color", AUTO[k % len(AUTO)])
    code = lambda r: r.get("flag") or r["name"]
    pos0 = {code(r): k for k, r in enumerate(rows0)}; v0 = {code(r): r["value"] for r in rows0}
    if then:
        pos1 = {code(r): k for k, r in enumerate(then["rows"])}; v1 = {code(r): r["value"] for r in then["rows"]}
    u = ease(lin(t, ft, ft + 1.3)); um = ease(lin(t, ft + .1, ft + 1.0))
    rows = []
    for k, r in enumerate(rows0):
        cd = code(r); grow = ease(lin(t, t0 + .25 + k * .15, t0 + 1.2 + k * .15))
        v = v0[cd] * grow; p = pos0[cd]
        if then and cd in pos1:
            v = v0[cd] + (v1[cd] - v0[cd]) * um if grow >= 1 else v
            p = pos0[cd] + (pos1[cd] - pos0[cd]) * u
        rows.append(dict(r, v=v, pos=p, a=ease(lin(t, t0 + .25 + k * .15, t0 + .5 + k * .15))))
    top = 600 if n <= 3 else 540
    _bars(cr, rows, s.get("prefix", ""), s.get("suffix", ""), top=top, slot=slot, bh=bh, maxv=maxv)
    if then:
        for r in rows:
            text(cr, f"#{int(round(r['pos'])) + 1}", 1010, top + r["pos"] * slot + bh * .65, size=40, rgba=(1, 1, 1, .5 * r["a"]), align="right")
    if s.get("crown_at"):
        ct = c.at(s["crown_at"])
        if t > ct:
            u2 = ease_back(lin(t, ct, ct + .45)); cy = top + bh / 2 - 95 - (1 - u2) * 200
            crown(cr, 135, cy, 1.05, clamp(u2 * 1.5))
    if s.get("glow_at"):
        vt = c.at(s["glow_at"])
        if t > vt:
            ga = .5 + .5 * math.sin((t - vt) * 6); r0 = rows[0]
            cr.set_source_rgba(*hexc(r0["color"])[:3], .35 * ga * lin(t, vt, vt + .2)); cr.set_line_width(6)
            rrect(cr, 205, top - 5, r0["v"] / maxv * 620 + 10, bh + 10, 24); cr.stroke()
    if then and then.get("badge") and t > ft + 1.2:
        br = then.get("badge_row"); r = next((r for r in rows if code(r) == br), rows[-1])
        k = ease_back(lin(t, ft + 1.2, ft + 1.5)); cr.save(); cr.translate(800, top + r["pos"] * slot + bh / 2); cr.scale(k, k)
        bw_ = tw(cr, then["badge"], 38) + 50
        cr.set_source_rgba(*hexc(then.get("badge_color", "red"))); rrect(cr, -bw_ / 2, -40, bw_, 80, 40); cr.fill()
        text(cr, then["badge"], 0, 14, size=38, rgba=(1, 1, 1, 1), align="center"); cr.restore()

def sc_coin(cr, t, s, c, t0, t1):
    crash = c.at(s.get("crash_at")) if s.get("crash_at") else 1e9
    fa = ease(lin(t, t0, t0 + .3))
    text(cr, s.get("title", ""), 540, 380, size=fit_size(cr, s.get("title", ""), 78, 960), rgba=(1, 1, 1, fa), align="center")
    if s.get("subtitle"): text(cr, s["subtitle"], 540, 440, fam="Inter", size=34, rgba=(1, 1, 1, .6 * fa), align="center")
    fl = c.at(s.get("float_at"), t0 + .5)
    bob = math.sin((t - fl) * 3.2) * 22 * lin(t, fl, fl + .4) if t > fl else 0
    if t < crash:
        cy, rot = 760 - bob - 40 * ease(lin(t, fl, fl + 1)), math.sin(t * 1.5) * .05
    else:
        u = t - crash; cy = 720 + min(1, u / .45) ** 2 * 380; rot = min(.9, .05 + u * 1.6)
    if t > crash:
        flash = 1 - lin(t, crash, crash + .5); cr.set_source_rgba(*hexc("red")[:3], .45 * flash); cr.paint()
        glow(cr, 540, 1100, 700, "red", .25)
    else:
        glow(cr, 540, cy, 420, "gold", .16)
    sh = math.sin(t * 80) * 14 * (1 - lin(t, crash + .4, crash + .9)) if crash + .4 < t else 0
    cr.save(); cr.translate(540 + sh, cy); cr.rotate(rot)
    R = 230 * ease_back(lin(t, t0, t0 + .5))
    g = cairo.RadialGradient(-60, -70, 20, 0, 0, R); g.add_color_stop_rgb(0, 1, .9, .5); g.add_color_stop_rgb(1, .85, .55, .05)
    cr.arc(0, 0, max(R, 1), 0, 2 * math.pi); cr.set_source(g); cr.fill()
    cr.arc(0, 0, max(R * .86, 1), 0, 2 * math.pi); cr.set_source_rgba(.55, .32, 0, .5); cr.set_line_width(8); cr.stroke()
    sym = s.get("symbol", "$")
    if R > 50: text(cr, sym, 0, R * .41, size=R * (1.15 if len(sym) == 1 else .7), rgba=(.33, .2, .02, 1), align="center", fam="Inter")
    if t > crash + .42:
        ka = lin(t, crash + .42, crash + .55); cr.set_source_rgba(.08, .05, .02, ka); cr.set_line_width(9)
        cr.move_to(-30, -R); cr.line_to(10, -120); cr.line_to(-40, -40); cr.line_to(30, 30); cr.line_to(-10, 110); cr.line_to(40, R * .98); cr.stroke()
        cr.move_to(-40, -40); cr.line_to(-140, -10); cr.line_to(-R * .97, 40); cr.stroke()
    cr.restore()
    if t > crash and s.get("crash_text"):
        u = ease_back(lin(t, crash + .35, crash + .7))
        cr.save(); cr.translate(540, 640); cr.scale(u, u); cr.rotate(-.06)
        text(cr, s["crash_text"], 0, 0, size=fit_size(cr, s["crash_text"], 150, 980), rgba=hexc("red"), align="center", stroke=14); cr.restore()

def nice_step(m):
    raw = m / 3.5; e = 10 ** math.floor(math.log10(raw)); f = raw / e
    return (1 if f < 1.5 else 2 if f < 3.5 else 5 if f < 7.5 else 10) * e

def sc_line(cr, t, s, c, t0, t1):
    P = s["points"]; n = len(P); split = s.get("split_index", n - 1)
    sp_t = c.at(s.get("split_at"), t1 - 1.5) if split < n - 1 else t1
    c1, c2 = s.get("color", "green"), s.get("color2", "red")
    pre, suf = s.get("prefix", ""), s.get("suffix", "")
    fa = ease(lin(t, t0, t0 + .3))
    text(cr, s.get("title", ""), 80, 380, size=fit_size(cr, s.get("title", ""), 64, 920), rgba=(1, 1, 1, fa))
    if s.get("subtitle"): text(cr, s["subtitle"], 84, 435, fam="Inter", size=34, rgba=(1, 1, 1, .6 * fa))
    X0, X1, Y0, Y1 = 160, 900, 560, 1130
    vals = [p[1] for p in P]; lo = min(0, min(vals)); VM = max(vals) * 1.12
    X = lambda i: X0 + i / (n - 1) * (X1 - X0)
    Y = lambda v: Y1 - (v - lo) / (VM - lo) * (Y1 - Y0)
    st = nice_step(VM - lo); gv = math.ceil(lo / st) * st
    while gv < VM:
        if gv != lo or lo != 0:
            cr.set_source_rgba(1, 1, 1, .08 * fa); cr.rectangle(X0 - 20, Y(gv), X1 - X0 + 40, 2); cr.fill()
            text(cr, fmt(gv, pre, suf), X0 - 30, Y(gv) + 10, fam="Inter", size=24, rgba=(1, 1, 1, .4 * fa), align="right")
        gv += st
    every = max(1, math.ceil(n / 7))
    for i, p in enumerate(P):
        if i % every == 0 or i == n - 1:
            text(cr, str(p[0]), X(i), Y1 + 50, fam="Inter", size=28, rgba=(1, 1, 1, .55 * fa), align="center")
    p1 = split * ease(lin(t, t0 + .2, min(sp_t, t1 - .3) if split < n - 1 else t1 - .5))
    p2 = (n - 1 - split) * ease(lin(t, sp_t, sp_t + 1.1)) if split < n - 1 else 0
    prog = p1 + p2
    def pt(p):
        i = min(int(p), n - 2); u = p - i
        return X(i) + (X(i + 1) - X(i)) * u, Y(P[i][1]) + (Y(P[i + 1][1]) - Y(P[i][1])) * u
    if p2 > 0 and s.get("reference", True):
        cr.set_dash([14, 12]); cr.set_source_rgba(1, 1, 1, .35); cr.set_line_width(3)
        cr.move_to(X(split), Y(P[split][1])); cr.line_to(X(n - 1) + 20, Y(P[split][1])); cr.stroke(); cr.set_dash([])
    for a_, b_, col in ((0, min(prog, split), c1), (split, prog, c2)):
        if b_ <= a_: continue
        cr.set_line_width(12); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
        cr.move_to(*pt(a_)); q = a_
        while q < b_:
            q = min(b_, math.floor(q) + 1); cr.line_to(*pt(q))
        cr.set_source_rgba(*hexc(col)); cr.stroke()
    hx, hy = pt(min(prog, n - 1)); col = c1 if prog <= split else c2
    glow(cr, hx, hy, 70, col, .5); cr.arc(hx, hy, 14, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, fa); cr.fill()
    for i in s.get("label_points", [0, split, n - 1]):
        if prog >= i - .01 and 0 <= i < n:
            cl = (1, 1, 1, 1) if i == 0 else hexc(c1 if i <= split else c2)
            above = i <= split
            text(cr, fmt(P[i][1], pre, suf), X(i), Y(P[i][1]) + (-30 if above else 70), size=36, rgba=cl,
                 align="left" if i == 0 else "right" if i == n - 1 else "center")
    if s.get("badge") and prog >= n - 1.01:
        bt = sp_t + 1.1 if split < n - 1 else t1 - 1.2
        u = ease_back(lin(t, bt, bt + .35)); cr.save(); cr.translate((X(split) + X(n - 1)) / 2 + 20, (Y(P[split][1]) + Y(P[-1][1])) / 2 - 40); cr.scale(u, u)
        bw_ = tw(cr, s["badge"], 86) + 60
        cr.set_source_rgba(*hexc(s.get("badge_color", c2))); rrect(cr, -bw_ / 2, -62, bw_, 124, 26); cr.fill()
        text(cr, s["badge"], 0, 30, size=86, rgba=(1, 1, 1, 1), align="center"); cr.restore()

_maps = {}
def sc_map(cr, t, s, c, t0, t1):
    reg = s.get("region", "africa")
    if reg not in _maps: _maps[reg] = MapView(reg)
    mv = _maps[reg]; col = s.get("color", "gold")
    hl = s.get("highlight", []); hl = [hl] if isinstance(hl, str) else hl
    fa = ease(lin(t, t0, t0 + .4))
    zoom = 1 + .05 * lin(t, t0, t1)
    cr.save(); cr.translate(540, 900); cr.scale(zoom, zoom); cr.translate(-540, -900)
    cr.set_source_surface(mv.base); cr.paint_with_alpha(fa)
    hs = c.at(s.get("highlight_at"), t0 + .3)
    ha = ease(lin(t, hs, hs + .5)); pulse = .5 + .5 * math.sin(t * 4)
    for iso in hl:
        cx, cy = mv.center(iso)
        glow(cr, cx, cy, 300, col, (.25 + .15 * pulse) * ha / max(1, len(hl) ** .5))
        mv.path(cr, iso); cr.set_source_rgba(*hexc(col)[:3], ha); cr.fill_preserve()
        cr.set_source_rgba(1, .95, .7, ha); cr.set_line_width(3); cr.stroke()
    if s.get("crown_at") and hl:
        ct = c.at(s["crown_at"]); cx, cy = mv.center(hl[0])
        if t > ct - .2:
            u = lin(t, ct - .2, ct + .35); y = cy - 140 - (1 - ease_back(u)) * 500
            crown(cr, cx, y, 1.4, clamp(u * 3))
    cr.restore()
    pt_ = c.at(s.get("panel_at"), 1e9)
    if t > pt_:
        a = ease(lin(t, pt_, pt_ + .4)); px, py = s.get("panel_pos", [60, 715])
        cr.set_source_rgba(.03, .04, .09, .85 * a); rrect(cr, px, py, 470, 300, 30); cr.fill()
        cr.set_source_rgba(*hexc(col)[:3], .8 * a); cr.set_line_width(3); rrect(cr, px, py, 470, 300, 30); cr.stroke()
        text(cr, s.get("panel_title", ""), px + 30, py + 85, size=fit_size(cr, s.get("panel_title", ""), 62, 420), rgba=(*hexc(col)[:3], a))
        if "panel_value" in s:
            ct_ = c.at(s.get("panel_count_at"), pt_)
            v = s["panel_value"] * ease(lin(t, ct_, ct_ + 1.2))
            vs = fmt(v, s.get("panel_prefix", ""), s.get("panel_suffix", ""), s.get("decimals"))
            text(cr, vs, px + 30, py + 200, size=fit_size(cr, fmt(s["panel_value"], s.get("panel_prefix", ""), s.get("panel_suffix", "")), 100, 420), rgba=(1, 1, 1, a))
        if s.get("panel_sub"): text(cr, s["panel_sub"], px + 34, py + 260, fam="Inter", size=36, rgba=(1, 1, 1, .7 * a))
    elif s.get("label"):
        text(cr, s["label"], 540, 330, size=fit_size(cr, s["label"], 64, 960), rgba=(*hexc(col)[:3], ha), align="center")

def sc_question(cr, t, s, c, t0, t1):
    fa = ease(lin(t, t0, t0 + .3))
    u = ease_back(lin(t, t0, t0 + .45)); cr.save(); cr.translate(540, 430); cr.scale(u, u)
    ttl = s.get("title", ""); sz = fit_size(cr, ttl + " ?", 110, 900); w_ = tw(cr, ttl, sz)
    text(cr, ttl, -40, 0, size=sz, rgba=(1, 1, 1, fa), align="center")
    text(cr, "?", w_ / 2 - 40 + 50, 0, size=sz * 1.35, rgba=hexc("gold"), align="center"); cr.restore()
    fl = s.get("flags", [])[:4]
    pos = [(320, 700), (760, 700), (320, 1010), (760, 1010)] if len(fl) > 2 else [(320, 820), (760, 820)]
    for k, (f, (x, y)) in enumerate(zip(fl, pos)):
        a = ease_back(lin(t, t0 + .2 + k * .12, t0 + .55 + k * .12))
        r = 110 * a * (1 + .04 * math.sin(t * 4 + k * 1.6))
        flag(cr, f["flag"], x, y, r, clamp(a))
        text(cr, f.get("name", ""), x, y + 165, size=fit_size(cr, f.get("name", ""), 38, 400), rgba=(1, 1, 1, clamp(a)), align="center")
    if s.get("bubble_at"):
        cm = c.at(s["bubble_at"])
        if t > cm:
            k = ease_back(lin(t, cm, cm + .35)); cr.save(); cr.translate(540, 855 if len(fl) > 2 else 1100); cr.scale(k, k)
            cr.set_source_rgba(*hexc("gold")); rrect(cr, -70, -52, 140, 92, 26); cr.fill()
            cr.move_to(-20, 38); cr.line_to(-36, 66); cr.line_to(6, 38); cr.close_path(); cr.fill()
            for dx in (-34, 0, 34): cr.arc(dx, -6, 10, 0, 2 * math.pi); cr.set_source_rgba(.04, .05, .1, 1); cr.fill()
            cr.restore()

def sc_bigtext(cr, t, s, c, t0, t1):
    """Big statement: lines of text that pop in, optional flag."""
    col = s.get("color", "gold"); glow(cr, 540, 700, 600, col, .12)
    y = 520
    if s.get("flag"):
        flag(cr, s["flag"], 540, 470, 130 * ease_back(lin(t, t0, t0 + .45)), 1); y = 760
    for k, line in enumerate(s.get("lines", [])):
        at = c.at(line.get("at"), t0 + .15 + k * .35)
        if t < at: continue
        u = ease_back(lin(t, at, at + .35)); sz = fit_size(cr, line["text"], line.get("size", 96), 960)
        cr.save(); cr.translate(540, y); cr.scale(u, u)
        text(cr, line["text"], 0, 0, size=sz, rgba=hexc(line.get("color", "white")), align="center", stroke=10); cr.restore()
        y += sz * 1.25

SCENES = {"hook": sc_hook, "bars": sc_bars, "coin": sc_coin, "line": sc_line, "map": sc_map, "question": sc_question, "bigtext": sc_bigtext}

# ---------------- captions ----------------
def build_chunks(c):
    chunks = []
    for s in c.S:
        cur = []
        for w in s:
            cur.append(w)
            if len(cur) == 3 or w["w"][-1] in ",.?!": chunks.append(cur); cur = []
        if cur: chunks.append(cur)
    out = []
    for i, ch in enumerate(chunks):
        cs = ch[0]["s"] - .05
        ce = chunks[i + 1][0]["s"] - .05 if i + 1 < len(chunks) else c.total
        if ce - ch[-1]["e"] > .6: ce = ch[-1]["e"] + .45
        out.append((cs, ce, ch))
    return out

def captions(cr, t, chunks, hot):
    for cs, ce, words in chunks:
        if not (cs <= t < ce): continue
        size = 78; disp = [w["w"].upper() for w in words]; gap = 40
        total = lambda sz: sum(tw(cr, d, sz) for d in disp) + gap * (len(disp) - 1)
        while total(size) > 960: size -= 4
        x = 540 - total(size) / 2; y = 1390
        pop = ease_back(lin(t, cs, cs + .18))
        for w, d in zip(words, disp):
            active = w["s"] - .03 <= t < (w["e"] + .05); spoken = t >= w["s"] - .03
            key = w["w"].lower().strip(",.?!")
            hc = hot.get(key) or ("gold" if any(ch.isdigit() for ch in key) else "gold")
            colr = hexc(hc) if active else ((1, 1, 1, 1) if spoken else (1, 1, 1, .55))
            wd = tw(cr, d, size)
            cr.save(); cr.translate(x + wd / 2, y); sc = pop * (1.07 if active else 1.0); cr.scale(sc, sc)
            text(cr, d, -wd / 2, 0, size=size, rgba=colr, stroke=12); cr.restore()
            x += wd + gap
        break

def scene_bounds(c):
    sb = c.sb["scenes"]; B = []
    for k, s in enumerate(sb):
        st = c.ws(int(s["from"])) - .12 if k > 0 else 0.0
        B.append(st)
    B.append(c.total)
    return B

def render(sb, tj, audio, out, preview=None):
    c = Ctx(sb, tj); B = scene_bounds(c); bg = background()
    chunks = build_chunks(c); hot = {k.lower(): v for k, v in sb.get("hot", {}).items()}
    src = sb.get("source", "")
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    def frame(i):
        t = i / FPS
        cr = cairo.Context(surf); cr.set_source_surface(bg); cr.paint()
        k = max(j for j in range(len(sb["scenes"])) if B[j] <= t)
        a = ease(lin(t, B[k], B[k] + .15)) if k > 0 else 1
        scl = 1 + .06 * (1 - ease(lin(t, B[k], B[k] + .35))) if k > 0 else 1
        drift = 1 + .025 * lin(t, B[k], B[k + 1])
        cr.push_group()
        cr.translate(540, 820); cr.scale(scl * drift, scl * drift); cr.translate(-540, -820)
        s = sb["scenes"][k]; SCENES[s["type"]](cr, t, s, c, B[k], B[k + 1])
        cr.pop_group_to_source(); cr.paint_with_alpha(a)
        if k > 0 and t < B[k] + .12:
            cr.set_source_rgba(1, 1, 1, .18 * (1 - lin(t, B[k], B[k] + .12))); cr.paint()
        cr.set_source_rgba(1, 1, 1, .12); rrect(cr, 60, 170, 960, 8, 4); cr.fill()
        cr.set_source_rgba(*hexc("gold")); rrect(cr, 60, 170, max(8, 960 * t / c.total), 8, 4); cr.fill()
        captions(cr, t, chunks, hot)
        if src: text(cr, "Source: " + src, 540, 1520, fam="Inter", size=22, rgba=(1, 1, 1, .3), align="center")
    if preview:
        for x in preview:
            frame(int(x * FPS)); surf.write_to_png(f"{out}_{x:05.1f}.png")
        return
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(int(c.total * FPS)):
        frame(i); surf.flush(); ff.stdin.write(surf.get_data())
    ff.stdin.close(); ff.wait()
    if ff.returncode: raise SystemExit("ffmpeg failed")

def events(sb, tj):
    """Sound-effect cue times derived from the storyboard."""
    c = Ctx(sb, tj); B = scene_bounds(c); ev = [("boom_soft", 0.0)]
    for b in B[1:-1]: ev.append(("whoosh", b - .25))
    for s in sb["scenes"]:
        if s.get("stamp_at"): ev.append(("pop", c.at(s["stamp_at"])))
        if s.get("crash_at"): ev.append(("boom", c.at(s["crash_at"]))); ev.append(("gap", c.at(s["crash_at"])))
        if s.get("split_at"): ev.append(("boom_mid", c.at(s["split_at"])))
        if s.get("then"): ev.append(("boom_mid", c.at(s["then"]["at"]) + .05))
        if s.get("crown_at"): ev.append(("ding", c.at(s["crown_at"]) + (.3 if s["type"] == "map" else .0)))
        if s.get("panel_count_at"): ev.append(("ding_hi", c.at(s["panel_count_at"])))
        if s.get("bubble_at"): ev.append(("pop", c.at(s["bubble_at"])))
    if len(B) > 2: ev.append(("riser", B[-2] - 1.2))
    return ev, c.total

if __name__ == "__main__":
    sb = json.load(open(sys.argv[1])); tj = json.load(open(sys.argv[2]))
    prev = [float(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else None
    render(sb, tj, sys.argv[3], sys.argv[4], prev)

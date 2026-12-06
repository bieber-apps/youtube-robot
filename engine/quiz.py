"""'Guess the flag' quiz Short: 5 flags, 3-second countdown each, voice reveals the answer."""
import math, json, os, random, subprocess
import cairo
from draw import *

FPS = 60
TIERS = {
    "EASY": {"us": "USA", "jp": "Japan", "br": "Brazil", "ca": "Canada", "gb": "United Kingdom", "fr": "France", "de": "Germany",
             "it": "Italy", "cn": "China", "in": "India", "za": "South Africa", "mx": "Mexico", "es": "Spain", "au": "Australia",
             "kr": "South Korea", "ar": "Argentina", "ng": "Nigeria", "tr": "Turkey", "pt": "Portugal", "ru": "Russia",
             "eg": "Egypt", "gr": "Greece", "se": "Sweden", "ch": "Switzerland", "jm": "Jamaica", "il": "Israel", "sa": "Saudi Arabia"},
    "MEDIUM": {"ke": "Kenya", "gh": "Ghana", "nl": "Netherlands", "be": "Belgium", "ie": "Ireland", "no": "Norway", "dk": "Denmark",
               "fi": "Finland", "pl": "Poland", "nz": "New Zealand", "co": "Colombia", "cl": "Chile", "pe": "Peru", "th": "Thailand",
               "vn": "Vietnam", "id": "Indonesia", "ph": "Philippines", "pk": "Pakistan", "ma": "Morocco", "et": "Ethiopia",
               "ua": "Ukraine", "at": "Austria", "cu": "Cuba", "ae": "UAE", "my": "Malaysia", "sg": "Singapore", "zw": "Zimbabwe"},
    "HARD": {"bw": "Botswana", "na": "Namibia", "tz": "Tanzania", "ug": "Uganda", "rw": "Rwanda", "sn": "Senegal", "cm": "Cameroon",
             "ci": "Ivory Coast", "dz": "Algeria", "tn": "Tunisia", "ao": "Angola", "mz": "Mozambique", "zm": "Zambia", "hr": "Croatia",
             "cz": "Czechia", "hu": "Hungary", "ro": "Romania", "bg": "Bulgaria", "rs": "Serbia", "ec": "Ecuador", "uy": "Uruguay",
             "ve": "Venezuela", "bd": "Bangladesh", "lk": "Sri Lanka", "np": "Nepal", "ir": "Iran", "iq": "Iraq", "kz": "Kazakhstan"},
    "EXPERT": {"ls": "Lesotho", "sz": "Eswatini", "mw": "Malawi", "bi": "Burundi", "dj": "Djibouti", "er": "Eritrea", "gm": "Gambia",
               "gn": "Guinea", "ml": "Mali", "ne": "Niger", "td": "Chad", "bj": "Benin", "tg": "Togo", "mr": "Mauritania",
               "kg": "Kyrgyzstan", "tj": "Tajikistan", "tm": "Turkmenistan", "mn": "Mongolia", "bt": "Bhutan", "la": "Laos",
               "md": "Moldova", "ee": "Estonia", "lv": "Latvia", "lt": "Lithuania", "si": "Slovenia", "sk": "Slovakia", "py": "Paraguay", "bo": "Bolivia"},
    "IMPOSSIBLE": {"km": "Comoros", "st": "São Tomé and Príncipe", "cv": "Cape Verde", "gw": "Guinea-Bissau", "gq": "Equatorial Guinea",
                   "sc": "Seychelles", "mu": "Mauritius", "ki": "Kiribati", "tv": "Tuvalu", "nr": "Nauru", "vu": "Vanuatu", "fm": "Micronesia",
                   "mh": "Marshall Islands", "pw": "Palau", "to": "Tonga", "ws": "Samoa", "sb": "Solomon Islands", "bn": "Brunei",
                   "tl": "Timor-Leste", "sr": "Suriname", "gy": "Guyana", "bz": "Belize", "dm": "Dominica", "lc": "Saint Lucia", "kn": "Saint Kitts and Nevis", "ad": "Andorra", "li": "Liechtenstein", "sm": "San Marino"},
}
LEVELS = list(TIERS)
LCOL = {"EASY": "green", "MEDIUM": "blue", "HARD": "orange", "EXPERT": "red", "IMPOSSIBLE": "purple"}

def pick(used_path, seed=None):
    used = json.load(open(used_path)) if os.path.exists(used_path) else {}
    rnd = random.Random(seed); out = []
    for lv in LEVELS:
        pool = [c for c in TIERS[lv] if c not in used.get(lv, [])]
        if not pool: used[lv] = []; pool = list(TIERS[lv])
        c = rnd.choice(pool); used.setdefault(lv, []).append(c); out.append((lv, c, TIERS[lv][c]))
    json.dump(used, open(used_path, "w"), indent=1)
    return out

INTRO_LINE = "Can you name all five flags? You've got three seconds each."
OUTRO_LINE = "How many did you get? Comment your score!"

def plan(rounds, durs):
    """durs: dict phrase-key -> seconds. returns timeline."""
    t = durs["intro"] + .35; R = []
    for k, (lv, code, name) in enumerate(rounds):
        r0 = t; reveal = r0 + 3.15; end = reveal + max(1.5, durs[f"n{k}"] + .55)
        R.append(dict(level=lv, code=code, name=name, r0=r0, reveal=reveal, end=end)); t = end
    outro = t; total = outro + max(2.6, durs["outro"] + .9)
    return dict(rounds=R, outro=outro, total=total)

def render(rounds_plan, audio, out, preview=None):
    P = rounds_plan; bg = background(); surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    def frame(i):
        t = i / FPS; cr = cairo.Context(surf); cr.set_source_surface(bg); cr.paint()
        R = P["rounds"]
        # header
        text(cr, "GUESS THE FLAG", 540, 300, size=84, rgba=hexc("gold"), align="center")
        # level ladder
        cur = next((k for k, r in enumerate(R) if r["r0"] <= t < r["end"]), -1 if t < R[0]["r0"] else len(R))
        for k, r in enumerate(R):
            x = 160 + k * 190; done = k < cur; active = k == cur
            col = hexc(LCOL[r["level"]]) if (active or done) else (1, 1, 1, .15)
            rrect(cr, x - 80, 360, 160, 16, 8); cr.set_source_rgba(*col[:3], col[3] if not active else 1); cr.fill()
            text(cr, r["level"], x, 410, fam="Inter", size=22, rgba=(1, 1, 1, .9 if active else .35), align="center")
        if t < R[0]["r0"]:
            u = ease_back(lin(t, 0, .5)); cr.save(); cr.translate(540, 820); cr.scale(u, u)
            text(cr, "5 FLAGS", 0, -60, size=150, rgba=(1, 1, 1, 1), align="center", stroke=12)
            text(cr, "3 SECONDS EACH", 0, 60, size=72, rgba=hexc("gold"), align="center", stroke=10)
            text(cr, "Only 1% get all 5", 0, 160, fam="Inter", size=40, rgba=(1, 1, 1, .7), align="center")
            cr.restore()
        elif cur < len(R):
            r = R[cur]; lc = LCOL[r["level"]]
            glow(cr, 540, 860, 650, lc, .14)
            pa = ease_back(lin(t, r["r0"], r["r0"] + .35)); cr.save(); cr.translate(540, 860); cr.scale(pa, pa)
            flag_rect(cr, r["code"], 0, 0, 520); cr.restore()
            text(cr, f"#{cur + 1}  ·  {r['level']}", 540, 525, size=46, rgba=hexc(lc), align="center")
            if t < r["reveal"]:
                rem = r["reveal"] - .15 - t; frac = clamp(rem / 3.0)
                cx, cy, rad = 540, 1270, 74
                cr.new_path(); cr.set_source_rgba(1, 1, 1, .12); cr.set_line_width(14); cr.arc(cx, cy, rad, 0, 2 * math.pi); cr.stroke()
                cr.set_source_rgba(*hexc(lc)); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.new_path()
                cr.arc(cx, cy, rad, -math.pi / 2, -math.pi / 2 + 2 * math.pi * frac); cr.stroke()
                n = max(1, math.ceil(rem)); pulse = 1 + .15 * (1 - (rem - math.floor(rem)))
                cr.save(); cr.translate(cx, cy); cr.scale(pulse, pulse); text(cr, str(min(3, n)), 0, 30, size=86, rgba=(1, 1, 1, 1), align="center"); cr.restore()
            else:
                u = ease_back(lin(t, r["reveal"], r["reveal"] + .3)); sz = fit_size(cr, r["name"].upper(), 92, 960)
                cr.save(); cr.translate(540, 1290); cr.scale(u, u)
                text(cr, r["name"].upper(), 0, 0, size=sz, rgba=hexc("green"), align="center", stroke=12); cr.restore()
                ca = ease_back(lin(t, r["reveal"], r["reveal"] + .25)); cr.save(); cr.translate(820, 630); cr.scale(ca, ca)
                cr.arc(0, 0, 56, 0, 2 * math.pi); cr.set_source_rgba(*hexc("green")); cr.fill()
                cr.set_source_rgba(1, 1, 1, 1); cr.set_line_width(13); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
                cr.move_to(-24, 2); cr.line_to(-6, 20); cr.line_to(26, -18); cr.stroke(); cr.restore()
        else:
            u = ease_back(lin(t, P["outro"], P["outro"] + .45)); cr.save(); cr.translate(540, 760); cr.scale(u, u)
            text(cr, "HOW MANY", 0, -40, size=120, rgba=(1, 1, 1, 1), align="center", stroke=12)
            text(cr, "DID YOU GET?", 0, 90, size=110, rgba=hexc("gold"), align="center", stroke=12)
            cr.restore()
            k = ease_back(lin(t, P["outro"] + .8, P["outro"] + 1.15)); cr.save(); cr.translate(540, 1080); cr.scale(k, k)
            cr.set_source_rgba(1, 1, 1, 1); rrect(cr, -330, -55, 660, 110, 55); cr.fill()
            text(cr, "Comment your score", 0, 18, size=50, rgba=hexc("#0B1020"), align="center"); cr.restore()
            for j, r in enumerate(R):
                x = 140 + j * 200; a = ease(lin(t, P["outro"] + .3 + j * .08, P["outro"] + .6 + j * .08))
                flag(cr, r["code"], x, 1330, 62, a)
    if preview:
        for x in preview: frame(int(x * FPS)); surf.write_to_png(f"{out}_{x:05.1f}.png")
        return
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(int(P["total"] * FPS)):
        frame(i); surf.flush(); ff.stdin.write(surf.get_data())
    ff.stdin.close(); ff.wait()

def quiz_events(P):
    ev = [("boom_soft", 0.0)]
    for r in P["rounds"]:
        ev.append(("whoosh", r["r0"] - .2))
        for k in range(3): ev.append(("tick", r["r0"] + .15 + k * 1.0))
        ev.append(("correct", r["reveal"]))
    ev.append(("whoosh", P["outro"] - .2)); ev.append(("pop", P["outro"] + .8))
    return ev

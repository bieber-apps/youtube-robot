"""Geography quiz Short: 5 mixed rounds (country shape, flag, capital, which is bigger), Easy -> Impossible."""
import math, json, os, random, subprocess
import cairo
from draw import *

FPS = 60
LEVELS = ["EASY", "MEDIUM", "HARD", "EXPERT", "IMPOSSIBLE"]
LCOL = {"EASY": "green", "MEDIUM": "blue", "HARD": "orange", "EXPERT": "red", "IMPOSSIBLE": "purple"}

NAMES = {"it": "Italy", "au": "Australia", "br": "Brazil", "in": "India", "jp": "Japan", "gb": "United Kingdom", "cl": "Chile",
         "za": "South Africa", "eg": "Egypt", "us": "USA", "mg": "Madagascar", "no": "Norway", "mx": "Mexico", "ar": "Argentina",
         "es": "Spain", "gr": "Greece", "tr": "Turkey", "sa": "Saudi Arabia", "ke": "Kenya", "ng": "Nigeria", "vn": "Vietnam",
         "so": "Somalia", "na": "Namibia", "bw": "Botswana", "zm": "Zambia", "ml": "Mali", "ua": "Ukraine", "pl": "Poland",
         "pe": "Peru", "th": "Thailand", "kz": "Kazakhstan", "mn": "Mongolia", "mw": "Malawi", "la": "Laos", "tz": "Tanzania",
         "fr": "France", "de": "Germany", "cn": "China", "ru": "Russia", "ca": "Canada", "gh": "Ghana", "ma": "Morocco",
         "pt": "Portugal", "kr": "South Korea", "et": "Ethiopia", "ch": "Switzerland", "nz": "New Zealand", "pk": "Pakistan",
         "co": "Colombia", "ug": "Uganda", "zw": "Zimbabwe", "sn": "Senegal", "hu": "Hungary", "ph": "Philippines",
         "bf": "Burkina Faso", "bt": "Bhutan", "ls": "Lesotho", "rw": "Rwanda", "mz": "Mozambique", "ao": "Angola",
         "kg": "Kyrgyzstan", "tj": "Tajikistan", "mr": "Mauritania", "km": "Comoros", "vu": "Vanuatu", "tv": "Tuvalu",
         "fm": "Micronesia", "sr": "Suriname", "gy": "Guyana", "sc": "Seychelles", "cv": "Cape Verde", "er": "Eritrea",
         "bi": "Burundi", "bn": "Brunei", "tl": "Timor-Leste", "cu": "Cuba", "ie": "Ireland", "is": "Iceland", "se": "Sweden",
         "fi": "Finland", "dz": "Algeria", "ly": "Libya", "sd": "Sudan", "ir": "Iran", "iq": "Iraq", "af": "Afghanistan",
         "ve": "Venezuela", "bo": "Bolivia", "py": "Paraguay", "uy": "Uruguay", "ec": "Ecuador", "cm": "Cameroon",
         "ci": "Ivory Coast", "td": "Chad", "ne": "Niger", "cd": "DR Congo", "ga": "Gabon", "sz": "Eswatini", "lk": "Sri Lanka",
         "np": "Nepal", "bd": "Bangladesh", "mm": "Myanmar", "my": "Malaysia", "id": "Indonesia", "pg": "Papua New Guinea",
         "dk": "Denmark", "at": "Austria", "cz": "Czechia", "ro": "Romania", "bg": "Bulgaria", "rs": "Serbia", "hr": "Croatia",
         "by": "Belarus", "uz": "Uzbekistan", "tm": "Turkmenistan", "ye": "Yemen", "om": "Oman", "jo": "Jordan", "sy": "Syria",
         "tn": "Tunisia", "gn": "Guinea", "lr": "Liberia", "sl": "Sierra Leone", "tg": "Togo", "bj": "Benin", "cf": "Central African Republic",
         "ss": "South Sudan", "dj": "Djibouti", "gm": "Gambia", "gw": "Guinea-Bissau", "jm": "Jamaica", "ht": "Haiti"}

# country-shape rounds: recognisable outlines by difficulty
MAP = {"EASY": ["it", "au", "br", "in", "jp", "gb", "cl", "za", "eg", "us"],
       "MEDIUM": ["mg", "no", "mx", "ar", "es", "gr", "tr", "sa", "ke", "ng", "vn", "is", "ie"],
       "HARD": ["so", "na", "bw", "zm", "ml", "ua", "pl", "pe", "th", "ly", "sd", "ir", "ve", "cm", "zw"],
       "EXPERT": ["kz", "mn", "mw", "la", "tz", "bo", "py", "td", "ne", "uz", "om", "ye", "ga", "mz"],
       "IMPOSSIBLE": ["tm", "tj", "kg", "bj", "tg", "lr", "sl", "gn", "cf", "ss", "gw", "by"]}
FLAG = {"EASY": ["us", "jp", "br", "ca", "gb", "fr", "de", "it", "cn", "in", "za", "mx"],
        "MEDIUM": ["ke", "gh", "no", "se", "pt", "kr", "ar", "tr", "gr", "ng", "ma", "ie"],
        "HARD": ["bw", "na", "tz", "ug", "rw", "sn", "cm", "ci", "dz", "tn", "ao", "mz", "zm", "hr", "hu"],
        "EXPERT": ["ls", "sz", "mw", "bi", "dj", "er", "gm", "ml", "ne", "td", "bj", "tg", "mr", "kg", "bt"],
        "IMPOSSIBLE": ["km", "cv", "gw", "sc", "tv", "fm", "vu", "sr", "gy", "bn", "tl"]}
CAPITAL = {"EASY": {"fr": "Paris", "jp": "Tokyo", "it": "Rome", "es": "Madrid", "de": "Berlin", "gb": "London", "eg": "Cairo", "ru": "Moscow", "cn": "Beijing"},
           "MEDIUM": {"ke": "Nairobi", "ca": "Ottawa", "au": "Canberra", "br": "Brasília", "tr": "Ankara", "ng": "Abuja", "ma": "Rabat",
                      "gh": "Accra", "th": "Bangkok", "no": "Oslo", "pt": "Lisbon", "gr": "Athens", "kr": "Seoul", "et": "Addis Ababa", "pe": "Lima"},
           "HARD": {"tz": "Dodoma", "ch": "Bern", "nz": "Wellington", "vn": "Hanoi", "pk": "Islamabad", "co": "Bogotá", "bw": "Gaborone",
                    "na": "Windhoek", "ug": "Kampala", "zm": "Lusaka", "zw": "Harare", "sn": "Dakar", "hu": "Budapest", "ph": "Manila", "sa": "Riyadh"},
           "EXPERT": {"kz": "Astana", "mn": "Ulaanbaatar", "mw": "Lilongwe", "bf": "Ouagadougou", "bt": "Thimphu", "ls": "Maseru",
                      "rw": "Kigali", "mz": "Maputo", "ao": "Luanda", "mg": "Antananarivo", "kg": "Bishkek", "tj": "Dushanbe", "la": "Vientiane", "mr": "Nouakchott"},
           "IMPOSSIBLE": {"km": "Moroni", "vu": "Port Vila", "tv": "Funafuti", "fm": "Palikir", "sr": "Paramaribo", "gy": "Georgetown",
                          "sc": "Victoria", "cv": "Praia", "er": "Asmara", "bi": "Gitega", "bn": "Bandar Seri Begawan", "tl": "Dili"}}
BIG_POOL = ["dz", "cd", "sa", "mx", "id", "sd", "ly", "ir", "mn", "pe", "td", "ne", "ao", "ml", "za", "co", "et", "bo", "mr", "eg",
            "tz", "ng", "ve", "na", "mz", "pk", "tr", "cl", "zm", "mm", "af", "so", "cf", "ss", "ua", "mg", "bw", "ke", "fr", "ye",
            "th", "es", "tm", "cm", "pg", "se", "uz", "ma", "iq", "py", "zw", "no", "jp", "de", "fi", "vn", "my", "pl", "om", "it",
            "ph", "ec", "nz", "gb", "gh", "ro", "la", "gy", "by", "kg", "sn", "sy", "uy", "tn", "bd", "np", "gr"]

_world = None
def world():
    global _world
    if _world is None:
        _world = {c["iso2"].lower(): c for c in json.load(open(os.path.join(ROOT, "assets", "world.json")))}
    return _world

def main_rings(code):
    """The country's main landmass plus nearby islands (drops far-away territories)."""
    rings = world()[code]["rings"]
    big = max(rings, key=len); cx = sum(p[0] for p in big) / len(big); cy = sum(p[1] for p in big) / len(big)
    keep = []
    for r in rings:
        rx = sum(p[0] for p in r) / len(r); ry = sum(p[1] for p in r) / len(r)
        if abs(rx - cx) < 14 and abs(ry - cy) < 12: keep.append(r)
    return keep

def area(code):
    a = 0.0
    for r in main_rings(code):
        lat0 = sum(p[1] for p in r) / len(r); k = math.cos(math.radians(lat0))
        s = 0.0
        for (x1, y1), (x2, y2) in zip(r, r[1:] + r[:1]): s += (x1 * k) * y2 - (x2 * k) * y1
        a += abs(s) / 2
    return a

def draw_shape(cr, code, cx, cy, size, col="gold", a=1.0, outline=True):
    rings = main_rings(code)
    xs = [p[0] for r in rings for p in r]; ys = [p[1] for r in rings for p in r]
    k = math.cos(math.radians((min(ys) + max(ys)) / 2))
    w = (max(xs) - min(xs)) * k; h = max(ys) - min(ys); s = size / max(w, h)
    ox = cx - w * s / 2; oy = cy - h * s / 2
    cr.new_path()
    for r in rings:
        cr.move_to(ox + (r[0][0] - min(xs)) * k * s, oy + (max(ys) - r[0][1]) * s)
        for x, y in r[1:]: cr.line_to(ox + (x - min(xs)) * k * s, oy + (max(ys) - y) * s)
        cr.close_path()
    cr.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    g = cairo.LinearGradient(0, cy - size / 2, 0, cy + size / 2)
    c = hexc(col); g.add_color_stop_rgba(0, min(1, c[0] * 1.15), min(1, c[1] * 1.15), min(1, c[2] * 1.15), a); g.add_color_stop_rgba(1, c[0] * .8, c[1] * .8, c[2] * .8, a)
    cr.set_source(g); cr.fill_preserve()
    if outline: cr.set_source_rgba(1, 1, 1, .9 * a); cr.set_line_width(4); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke()
    else: cr.new_path()

def pick(used_path, seed=None):
    used = json.load(open(used_path)) if os.path.exists(used_path) else {}
    rnd = random.Random(seed); rounds = []
    def take(kind, lv, pool):
        key = f"{kind}:{lv}"; avail = [c for c in pool if c not in used.get(key, [])]
        if not avail: used[key] = []; avail = list(pool)
        c = rnd.choice(avail); used.setdefault(key, []).append(c); return c
    kinds_by_level = {"EASY": ["map", "flag", "capital", "bigger"], "MEDIUM": ["map", "flag", "capital", "bigger"],
                      "HARD": ["map", "flag", "capital", "bigger"], "EXPERT": ["map", "flag", "capital"], "IMPOSSIBLE": ["flag", "capital", "map"]}
    last = None
    for lv in LEVELS:
        kinds = [k for k in kinds_by_level[lv] if k != last]; kind = rnd.choice(kinds); last = kind
        if kind == "map":
            c = take("map", lv, MAP[lv]); rounds.append(dict(level=lv, kind=kind, code=c, q="Which country is this?", answer=NAMES[c]))
        elif kind == "flag":
            c = take("flag", lv, FLAG[lv]); rounds.append(dict(level=lv, kind=kind, code=c, q="Whose flag is this?", answer=NAMES.get(c, c.upper())))
        elif kind == "capital":
            c = take("cap", lv, list(CAPITAL[lv])); rounds.append(dict(level=lv, kind=kind, code=c, q=f"What's the capital of {NAMES[c]}?", answer=CAPITAL[lv][c]))
        else:
            for _ in range(200):
                a_, b_ = rnd.sample(BIG_POOL, 2); ra = area(a_) / area(b_)
                lo, hi = {"EASY": (2.0, 4.0), "MEDIUM": (1.4, 2.0), "HARD": (1.12, 1.4)}[lv]
                if lo <= max(ra, 1 / ra) <= hi: break
            big = a_ if area(a_) > area(b_) else b_
            rounds.append(dict(level=lv, kind=kind, code=a_, code2=b_, q=f"Which is bigger: {NAMES[a_]} or {NAMES[b_]}?", answer=NAMES[big], big=big))
    json.dump(used, open(used_path, "w"), indent=1)
    return rounds

INTRO_LINE = "Five geography questions. Three seconds each. Let's go!"
OUTRO_LINE = "How many did you get? Comment your score!"

def plan(rounds, durs):
    t = durs["intro"] + .35; R = []
    for k, r in enumerate(rounds):
        r0 = t; qend = r0 + durs[f"q{k}"] + .15; reveal = qend + 3.0; end = reveal + max(1.6, durs[f"a{k}"] + .6)
        R.append(dict(r, r0=r0, qend=qend, reveal=reveal, end=end)); t = end
    outro = t; total = outro + max(2.6, durs["outro"] + .9)
    return dict(rounds=R, outro=outro, total=total)

def render(P, audio, out, preview=None):
    bg = background(); surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    R = P["rounds"]
    def frame(i):
        t = i / FPS; cr = cairo.Context(surf); cr.set_source_surface(bg); cr.paint()
        text(cr, "GEOGRAPHY QUIZ", 540, 300, size=80, rgba=hexc("gold"), align="center")
        cur = next((k for k, r in enumerate(R) if r["r0"] <= t < r["end"]), -1 if t < R[0]["r0"] else len(R))
        for k, r in enumerate(R):
            x = 160 + k * 190; done = k < cur; active = k == cur
            col = hexc(LCOL[r["level"]]) if (active or done) else (1, 1, 1, .15)
            rrect(cr, x - 80, 360, 160, 16, 8); cr.set_source_rgba(*col[:3], 1 if active else col[3]); cr.fill()
            text(cr, r["level"], x, 410, fam="Inter", size=22, rgba=(1, 1, 1, .9 if active else .35), align="center")
        if t < R[0]["r0"]:
            u = ease_back(lin(t, 0, .5)); cr.save(); cr.translate(540, 820); cr.scale(u, u)
            text(cr, "5 QUESTIONS", 0, -60, size=120, rgba=(1, 1, 1, 1), align="center", stroke=12)
            text(cr, "3 SECONDS EACH", 0, 50, size=72, rgba=hexc("gold"), align="center", stroke=10)
            text(cr, "Maps · Flags · Capitals · Sizes", 0, 150, fam="Inter", size=40, rgba=(1, 1, 1, .7), align="center")
            cr.restore(); return
        if cur >= len(R):
            u = ease_back(lin(t, P["outro"], P["outro"] + .45)); cr.save(); cr.translate(540, 760); cr.scale(u, u)
            text(cr, "HOW MANY", 0, -40, size=120, rgba=(1, 1, 1, 1), align="center", stroke=12)
            text(cr, "DID YOU GET?", 0, 90, size=110, rgba=hexc("gold"), align="center", stroke=12); cr.restore()
            k = ease_back(lin(t, P["outro"] + .8, P["outro"] + 1.15)); cr.save(); cr.translate(540, 1080); cr.scale(k, k)
            cr.set_source_rgba(1, 1, 1, 1); rrect(cr, -330, -55, 660, 110, 55); cr.fill()
            text(cr, "Comment your score", 0, 18, size=50, rgba=hexc("#0B1020"), align="center"); cr.restore()
            return
        r = R[cur]; lc = LCOL[r["level"]]; revealed = t >= r["reveal"]
        glow(cr, 540, 860, 650, lc, .14)
        text(cr, f"#{cur + 1}  ·  {r['level']}", 540, 485, size=40, rgba=hexc(lc), align="center")
        qa = ease(lin(t, r["r0"], r["r0"] + .3)); qs = fit_size(cr, r["q"], 52, 960)
        text(cr, r["q"], 540, 560, size=qs, rgba=(1, 1, 1, qa), align="center", stroke=8)
        pa = ease_back(lin(t, r["r0"] + .1, r["r0"] + .45))
        cr.save(); cr.translate(540, 870); cr.scale(pa, pa)
        if r["kind"] == "map":
            for gx in range(-400, 401, 100):
                cr.set_source_rgba(1, 1, 1, .05); cr.rectangle(gx, -330, 2, 660); cr.fill(); cr.rectangle(-400, gx * .82, 800, 2); cr.fill()
            draw_shape(cr, r["code"], 0, 0, 560, "green" if revealed else "gold")
        elif r["kind"] == "flag":
            flag_rect(cr, r["code"], 0, 0, 500)
        elif r["kind"] == "capital":
            flag(cr, r["code"], 0, -40, 190)
            text(cr, NAMES[r["code"]].upper(), 0, 230, size=fit_size(cr, NAMES[r["code"]].upper(), 64, 900), rgba=(1, 1, 1, 1), align="center", stroke=10)
        else:
            for sx, c in ((-230, r["code"]), (230, r["code2"])):
                win = revealed and c == r["big"]
                draw_shape(cr, c, sx, -40, 360, ("green" if win else "#55607A") if revealed else "gold")
                text(cr, NAMES[c].upper(), sx, 230, size=fit_size(cr, NAMES[c].upper(), 44, 420), rgba=(1, 1, 1, 1), align="center", stroke=8)
            text(cr, "VS", 0, -20, size=60, rgba=(1, 1, 1, .8), align="center", stroke=8)
            text(cr, "(not to scale)", 0, 300, fam="Inter", size=26, rgba=(1, 1, 1, .45), align="center")
        cr.restore()
        if not revealed:
            if t >= r["qend"]:
                rem = r["reveal"] - t; frac = clamp(rem / 3.0); cx, cy, rad = 540, 1290, 70
                cr.new_path(); cr.set_source_rgba(1, 1, 1, .12); cr.set_line_width(14); cr.arc(cx, cy, rad, 0, 2 * math.pi); cr.stroke()
                cr.new_path(); cr.set_source_rgba(*hexc(lc)); cr.set_line_cap(cairo.LINE_CAP_ROUND)
                cr.arc(cx, cy, rad, -math.pi / 2, -math.pi / 2 + 2 * math.pi * frac); cr.stroke()
                n = max(1, math.ceil(rem)); pulse = 1 + .15 * (1 - (rem - math.floor(rem)))
                cr.save(); cr.translate(cx, cy); cr.scale(pulse, pulse); text(cr, str(min(3, n)), 0, 30, size=80, rgba=(1, 1, 1, 1), align="center"); cr.restore()
        else:
            u = ease_back(lin(t, r["reveal"], r["reveal"] + .3)); ans = r["answer"].upper(); sz = fit_size(cr, ans, 92, 960)
            cr.save(); cr.translate(540, 1300); cr.scale(u, u); text(cr, ans, 0, 0, size=sz, rgba=hexc("green"), align="center", stroke=12); cr.restore()
            ca = ease_back(lin(t, r["reveal"], r["reveal"] + .25)); cr.save(); cr.translate(880, 640); cr.scale(ca, ca)
            cr.new_path(); cr.arc(0, 0, 52, 0, 2 * math.pi); cr.set_source_rgba(*hexc("green")); cr.fill()
            cr.set_source_rgba(1, 1, 1, 1); cr.set_line_width(12); cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
            cr.move_to(-22, 2); cr.line_to(-6, 18); cr.line_to(24, -16); cr.stroke(); cr.restore()
    if preview:
        for x in preview: frame(int(x * FPS)); surf.write_to_png(f"{out}_{x:05.1f}.png")
        return
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(int(P["total"] * FPS)):
        frame(i); surf.flush(); ff.stdin.write(surf.get_data())
    ff.stdin.close(); ff.wait()

def events(P):
    ev = [("boom_soft", 0.0)]
    for r in P["rounds"]:
        ev.append(("whoosh", r["r0"] - .2))
        for k in range(3): ev.append(("tick", r["qend"] + k * 1.0))
        ev.append(("correct", r["reveal"]))
    ev.append(("whoosh", P["outro"] - .2)); ev.append(("pop", P["outro"] + .8))
    return ev

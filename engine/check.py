"""Check storyboards before they go in the queue: python3 engine/check.py storyboards/queue/*.json"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import ROOT
from story import SCENES
ok = True
def err(f, m):
    global ok; ok = False; print(f"✗ {os.path.basename(f)}: {m}")
for f in sys.argv[1:]:
    try: sb = json.load(open(f))
    except Exception as e: err(f, f"not valid JSON: {e}"); continue
    for k in ("id", "title", "description", "sentences", "scenes", "source"):
        if k not in sb: err(f, f"missing '{k}'")
    S = sb.get("sentences", []); words = [[w.lower().strip(",.?!\"'") for w in s.split()] for s in S]
    n = sum(len(s.split()) for s in S)
    if not 80 <= n <= 160: err(f, f"{n} words (aim for 110-140)")
    if len(sb.get("title", "")) > 100: err(f, "title longer than 100 characters")
    sc = sb.get("scenes", [])
    if not sc or sc[0].get("from") != 0: err(f, "first scene must have from: 0")
    froms = [s.get("from", -1) for s in sc]
    if froms != sorted(froms) or len(set(froms)) != len(froms): err(f, "scene 'from' values must increase")
    def ref(r, where):
        if r is None: return
        si, _, w = str(r).partition(":")
        if not si.isdigit() or int(si) >= len(S): err(f, f"{where}: bad sentence index in {r!r}"); return
        if w and not any(x.startswith(w.lower().strip(",.?!")) or w.lower() in x for x in words[int(si)]):
            err(f, f"{where}: word {w!r} not in sentence {si}")
    def flagok(c, where):
        if c and not os.path.exists(os.path.join(ROOT, "assets", "flags", c.lower() + ".png")): err(f, f"{where}: unknown flag {c}")
    for i, s in enumerate(sc):
        t = s.get("type")
        if t not in SCENES: err(f, f"scene {i}: unknown type {t}"); continue
        if s.get("from", 0) >= len(S): err(f, f"scene {i}: 'from' past last sentence")
        for key, v in s.items():
            if key.endswith("_at") or key in ("count_end",): ref(v, f"scene {i}.{key}")
        if s.get("then"): ref(s["then"].get("at"), f"scene {i}.then.at")
        for r in s.get("rows", []) + (s.get("then") or {}).get("rows", []) + s.get("flags", []):
            if isinstance(r, dict): flagok(r.get("flag"), f"scene {i}")
            else: flagok(r, f"scene {i}")
        flagok(s.get("flag"), f"scene {i}")
        for h in ([s["highlight"]] if isinstance(s.get("highlight"), str) else s.get("highlight", [])): flagok(h, f"scene {i}")
    if ok: print(f"✓ {os.path.basename(f)} ({n} words, {len(sc)} scenes)")
sys.exit(0 if ok else 1)

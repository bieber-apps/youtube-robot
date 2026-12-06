"""Build a History Cutaway 3D video from a story folder.

usage:
  python3 long/make_long.py <story_folder> [--preview 3,20,45] [--workers 2] [--out outbox]

story folder:
  story.json     id, kind ("history"/"build"), title, description, tags, sources, sentences (spoken text, numbers as words),
                 display {spoken phrase: shown text}, hot {shown word: colour}
  scene.py       builds the 3D world with kit3d (see LONG_GUIDE.md)
  overlays.json  labels / counters / cards drawn on top (see LONG_GUIDE.md)
"""
import json, math, os, re, subprocess, sys, glob, shutil, time
import numpy as np

ROBOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LONG = os.path.join(ROBOT, "long")
sys.path.insert(0, os.path.join(ROBOT, "engine"))
FPS = 30

def run_py(code_or_file, cwd, args=(), log=None):
    env = dict(os.environ, PYTHONPATH=LONG + os.pathsep + os.path.join(ROBOT, "engine"))
    cmd = [sys.executable, code_or_file, *args]
    r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)
    out = (r.stdout or "") + (r.stderr or "")
    lines = [l for l in out.splitlines() if "EGL" not in l and "DeprecationWarning" not in l and "use_nodes" not in l]
    if r.returncode: print("\n".join(lines[-40:])); raise SystemExit(f"{os.path.basename(code_or_file)} failed")
    if log: print("\n".join(l for l in lines if "WARNING" in l or "saved" in l or "anchors" in l)[-2000:])
    return out

# ---------------- voice + timings ----------------
def tokens(sentence, display):
    norm = lambda x: re.sub(r"[^a-z0-9' ]", "", x.lower())
    D = {norm(k): v for k, v in display.items()}
    words = sentence.split(); out = []; i = 0
    while i < len(words):
        for n in (6, 5, 4, 3, 2, 1):
            if i + n > len(words): continue
            ph = norm(" ".join(words[i:i + n]))
            if n and ph in D:
                tail = re.sub(r"^.*?([,.?!:;]*)$", r"\1", words[i + n - 1]); out.append((D[ph] + tail, words[i:i + n])); i += n; break
        else:
            out.append((words[i], [words[i]])); i += 1
    return out

def spoken_words(ws):
    res = []
    for w in ws:
        core = re.sub(r"[^A-Za-z0-9']", "", w)
        if any(c.isdigit() for c in core):
            try:
                from num2words import num2words
                n = int(re.sub(r"\D", "", core)); txt = num2words(n, to="year") if 1100 <= n <= 2099 else num2words(n)
                res += re.sub(r"[^a-z ]", " ", txt.lower()).split()
            except Exception: res.append(core.lower())
        elif core: res.append(core.lower())
    return res

def make_voice(story, folder, cfg):
    import soundfile as sf
    from kokoro_onnx import Kokoro
    md = os.environ.get("KOKORO_DIR", os.path.join(ROBOT, "models"))
    k = Kokoro(os.path.join(md, "kokoro-v1.0.onnx"), os.path.join(md, "voices-v1.0.bin"))
    parts, marks, t, sr = [], [], 0.0, 24000
    for i, s in enumerate(story["sentences"]):
        a, sr = k.create(s, voice=cfg.get("kokoro_voice", "am_fenrir"), speed=story.get("speed", cfg.get("speed", 1.0)), lang="en-us")
        idx = np.where(np.abs(a) > .01)[0]; a = a[max(0, idx[0] - 240): idx[-1] + 240]
        gap = .55 if (len(s) > 60 or i == 0) else .32
        marks.append((t, t + len(a) / sr)); parts += [a, np.zeros(int(sr * gap))]; t += len(a) / sr + gap
    sf.write(os.path.join(folder, "voice.wav"), np.concatenate(parts), sr)
    return marks

def align(story, folder, marks):
    import wave
    from pocketsphinx import Decoder
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(folder, "voice.wav"), "-ar", "16000", "-ac", "1", "-sample_fmt", "s16",
                    os.path.join(folder, "v16.wav")], check=True)
    w = wave.open(os.path.join(folder, "v16.wav"), "rb"); raw = np.frombuffer(w.readframes(w.getnframes()), np.int16)
    res = []
    for si, (s, (a, b)) in enumerate(zip(story["sentences"], marks)):
        toks = tokens(s, story.get("display", {}))
        groups = [spoken_words(ws) for _, ws in toks]; flat = [x for g in groups for x in g]
        segs = None
        try:
            d = Decoder(samprate=16000, bestpath=False)
            if all(d.lookup_word(x) is not None for x in flat) and flat:
                seg = raw[int(max(0, a - .05) * 16000): int((b + .05) * 16000)].tobytes()
                d.set_align_text(" ".join(flat)); d.start_utt(); d.process_raw(seg, full_utt=True); d.end_utt()
                ss = [(x.start_frame / 100 + max(0, a - .05), (x.end_frame + 1) / 100 + max(0, a - .05)) for x in d.seg()
                      if x.word not in ("<sil>", "<s>", "</s>", "[NOISE]")]
                if len(ss) == len(flat): segs = ss
        except Exception as e:
            print("align fallback", si, e)
        if segs is None:  # spread by length
            L = sum(len(x) + 1 for x in flat) or 1; t = a; segs = []
            for x in flat: dt = (b - a) * (len(x) + 1) / L; segs.append((t, t + dt * .92)); t += dt
        i = 0; row = []
        for (disp, _ws), g in zip(toks, groups):
            n = max(1, len(g)); st = segs[min(i, len(segs) - 1)][0]; en = segs[min(i + n - 1, len(segs) - 1)][1]; i += len(g)
            row.append({"w": disp, "sp": " ".join(_ws).lower(), "s": st, "e": en})
        res.append(row)
    tj = {"dur": marks[-1][1] + .6, "sents": res}
    json.dump(tj, open(os.path.join(folder, "timings.json"), "w"), indent=0)
    return tj

# ---------------- render ----------------
ANCHOR_CODE = r'''
import bpy, json, sys
from bpy_extras.object_utils import world_to_camera_view
bpy.ops.wm.open_mainfile(filepath="scene.blend"); sc = bpy.context.scene; cam = sc.camera
A = [o for o in bpy.data.objects if o.name.startswith("A_")]; out = {}
for fr in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(fr); d = {}
    for o in A:
        v = world_to_camera_view(sc, cam, o.matrix_world.translation); d[o.name[2:]] = [round(v.x * 1080, 1), round((1 - v.y) * 1920, 1), round(v.z, 2)]
    out[fr] = d
json.dump(out, open("anchors.json", "w")); print("anchors", len(out))
'''
RENDER_CODE = r'''
import bpy, sys, os
a = sys.argv[1:]; start, end, step, pct = int(a[0]), int(a[1]), int(a[2]), int(a[3]); only = a[4] if len(a) > 4 else ""
bpy.ops.wm.open_mainfile(filepath="scene.blend"); sc = bpy.context.scene
sc.render.resolution_percentage = pct; sc.display.render_aa = "FXAA"; os.makedirs("frames", exist_ok=True)
frames = [int(x) for x in only.split(",")] if only else range(start, end + 1, step)
for fr in frames:
    out = f"frames/{fr:05d}.png"
    if os.path.exists(out): continue
    sc.frame_set(fr); sc.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)
'''

def render_frames(folder, nf, workers=2, pct=150, only=None):
    open(os.path.join(folder, "_anchors.py"), "w").write(ANCHOR_CODE); open(os.path.join(folder, "_render.py"), "w").write(RENDER_CODE)
    if only:
        run_py("_render.py", folder, ["1", "1", "1", str(pct), ",".join(str(x) for x in only)]); return
    env = dict(os.environ)
    procs = [subprocess.Popen([sys.executable, "_render.py", str(1 + k), str(nf), str(workers), str(pct)], cwd=folder,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env) for k in range(workers)]
    t0 = time.time()
    while any(p.poll() is None for p in procs):
        time.sleep(30); n = len(glob.glob(os.path.join(folder, "frames", "*.png")))
        print(f"  rendered {n}/{nf} frames ({(time.time() - t0) / 60:.0f} min)", flush=True)
    if any(p.returncode for p in procs): raise SystemExit("render failed")

# ---------------- overlays ----------------
def main():
    args = sys.argv[1:]; folder = os.path.abspath(args[0])
    preview = [float(x) for x in args[args.index("--preview") + 1].split(",")] if "--preview" in args else None
    workers = int(args[args.index("--workers") + 1]) if "--workers" in args else 2
    outdir = os.path.abspath(args[args.index("--out") + 1]) if "--out" in args else os.path.join(ROBOT, "outbox")
    cfg = json.load(open(os.path.join(ROBOT, "config.json")))["voice"]
    story = json.load(open(os.path.join(folder, "story.json")))
    t0 = time.time()
    if not os.path.exists(os.path.join(folder, "timings.json")) or "--revoice" in args:
        print("1/6 voice"); marks = make_voice(story, folder, cfg); print("2/6 word timings"); align(story, folder, marks)
    tj = json.load(open(os.path.join(folder, "timings.json")))
    print("3/6 building 3D scene"); run_py("scene.py", folder, log=True)
    meta = json.load(open(os.path.join(folder, "scene_meta.json"))); nf = int(meta["total"] * FPS) + 1
    print("4/6 screen positions"); run_py("_anchors.py" if os.path.exists(os.path.join(folder, "_anchors.py")) else _write(folder), folder, log=True)
    import compose
    if preview:
        frs = [int(round(t * FPS)) + 1 for t in preview]
        render_frames(folder, nf, pct=50, only=frs)
        compose.preview(folder, story, tj, meta, preview); print("preview images written:", folder); return
    print(f"5/6 rendering {nf} frames with {workers} workers"); render_frames(folder, nf, workers)
    print("6/6 sound + labels + captions")
    os.makedirs(outdir, exist_ok=True)
    vid = f"{time.strftime('%Y%m%d-%H%M%S')}-long-{story['id']}"[:90]
    mp4 = os.path.join(outdir, vid + ".mp4")
    compose.full(folder, story, tj, meta, mp4)
    sheet = os.path.join(outdir, vid + "_sheet.jpg"); compose.sheet(mp4, sheet)
    import build
    build.small_copy(mp4)
    json.dump({"channel": "long", "title": story["title"][:100], "description": story["description"], "tags": story.get("tags", []),
               "kind": story.get("kind"), "made": time.strftime("%Y-%m-%dT%H:%M:%S")}, open(os.path.join(outdir, vid + ".json"), "w"),
              indent=1, ensure_ascii=False)
    print(f"done: {vid} in {(time.time() - t0) / 60:.0f} min")

def _write(folder):
    open(os.path.join(folder, "_anchors.py"), "w").write(ANCHOR_CODE); open(os.path.join(folder, "_render.py"), "w").write(RENDER_CODE)
    return "_anchors.py"

if __name__ == "__main__":
    main()

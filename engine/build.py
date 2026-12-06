"""Build videos into the outbox.

usage:
  python engine/build.py story            # next storyboard in storyboards/queue -> outbox
  python engine/build.py quiz [count]     # new flag quiz(es) -> outbox
"""
import json, os, sys, glob, shutil, datetime, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import ROOT
import voice, audio, story, quiz, geoquiz

CFG = json.load(open(os.path.join(ROOT, "config.json")))
OUTBOX = os.path.join(ROOT, "outbox"); os.makedirs(OUTBOX, exist_ok=True)
WORK = os.path.join(ROOT, "work"); os.makedirs(WORK, exist_ok=True)
stamp = lambda: datetime.datetime.utcnow().strftime("%Y%m%d-%H%M%S")

def small_copy(mp4):
    """A copy under 3.7 MB for browsers that limit upload size."""
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                               capture_output=True, text=True).stdout)
    if os.path.getsize(mp4) < 3.6e6: return
    vb = int((3.5e6 * 8 / dur - 96e3) / 1000)
    out = mp4[:-4] + "_small.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp4, "-vf", "scale=720:1280,fps=30", "-c:v", "libx264", "-b:v", f"{vb}k",
                    "-maxrate", f"{vb}k", "-bufsize", f"{vb*2}k", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", out], check=True)

def write_meta(vid, meta):
    json.dump(meta, open(os.path.join(OUTBOX, vid + ".json"), "w"), indent=1, ensure_ascii=False)

def build_story():
    q = sorted(glob.glob(os.path.join(ROOT, "storyboards", "queue", "*.json")))
    if not q: print("story queue empty"); return False
    path = q[0]; sb = json.load(open(path)); vid = f"{stamp()}-data-{sb['id']}"[:90]
    print("building", path)
    mp3 = os.path.join(WORK, vid + ".mp3")
    tj = voice.speak_story(sb["sentences"], mp3, CFG["voice"])
    ev, total = story.events(sb, tj)
    wav = os.path.join(WORK, vid + ".wav")
    audio.mix([(0.0, audio.load(mp3))], ev, total, wav, music_start=story.scene_bounds(story.Ctx(sb, tj))[1], seed=hash(sb["id"]) % 3)
    story.render(sb, tj, wav, os.path.join(OUTBOX, vid + ".mp4")); small_copy(os.path.join(OUTBOX, vid + ".mp4"))
    write_meta(vid, {"channel": "data", "title": sb["title"][:100], "description": sb["description"], "tags": sb.get("tags", []),
                     "made": datetime.datetime.utcnow().isoformat()})
    os.makedirs(os.path.join(ROOT, "storyboards", "done"), exist_ok=True)
    shutil.move(path, os.path.join(ROOT, "storyboards", "done", os.path.basename(path)))
    return True

def build_quiz():
    rounds = geoquiz.pick(os.path.join(ROOT, "state", "quiz_used.json"))
    vid = f"{stamp()}-quiz-geo"
    phrases = {"intro": geoquiz.INTRO_LINE, "outro": geoquiz.OUTRO_LINE}
    for k, r in enumerate(rounds): phrases[f"q{k}"] = r["q"]; phrases[f"a{k}"] = r["answer"] + "!"
    clips, durs = {}, {}
    for key, txt in phrases.items():
        mp3 = os.path.join(WORK, f"{vid}-{key}.mp3"); voice.tts(txt, mp3, CFG["voice"])
        clips[key] = audio.load(mp3); durs[key] = len(clips[key]) / audio.SR
    P = geoquiz.plan(rounds, durs)
    parts = [(0.15, clips["intro"]), (P["outro"] + .1, clips["outro"])]
    for k, r in enumerate(P["rounds"]):
        parts.append((r["r0"] + .05, clips[f"q{k}"])); parts.append((r["reveal"] + .05, clips[f"a{k}"]))
    wav = os.path.join(WORK, vid + ".wav")
    audio.mix(parts, geoquiz.events(P), P["total"], wav, music_start=P["rounds"][0]["r0"], seed=len(vid) % 3, music_level=.24)
    geoquiz.render(P, wav, os.path.join(OUTBOX, vid + ".mp4")); small_copy(os.path.join(OUTBOX, vid + ".mp4"))
    kinds = {r["kind"] for r in P["rounds"]}
    title = "Only 1% get all 5 geography questions right 🌍" if len(kinds) > 2 else "Can you name these 5 countries? 🌍"
    write_meta(vid, {"channel": "quiz", "title": title[:100],
                     "description": "Maps, flags, capitals and sizes — Easy to Impossible. 3 seconds each!\nComment your score 👇\n\n#geography #quiz #geographyquiz #trivia #shorts",
                     "tags": ["geography quiz", "guess the country", "map quiz", "capital cities", "flag quiz", "trivia"],
                     "answers": [r["answer"] for r in P["rounds"]], "made": datetime.datetime.utcnow().isoformat()})
    return True

if __name__ == "__main__":
    if CFG["voice"].get("provider", "kokoro") == "elevenlabs" and not os.environ.get("ELEVENLABS_API_KEY"):
        print("ELEVENLABS_API_KEY is not set - skipping"); sys.exit(0)
    kind = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    for _ in range(n):
        ok = build_story() if kind == "story" else build_quiz()
        if not ok: break

"""Text-to-speech with word timings.
provider "kokoro" (free, runs locally, default) or "elevenlabs" (paid, needs ELEVENLABS_API_KEY)."""
import base64, json, os, re, time, urllib.request

API = "https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps"

_kokoro = None
def _kk():
    global _kokoro
    if _kokoro is None:
        from kokoro_onnx import Kokoro
        d = os.environ.get("KOKORO_DIR", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models"))
        _kokoro = Kokoro(os.path.join(d, "kokoro-v1.0.onnx"), os.path.join(d, "voices-v1.0.bin"))
    return _kokoro

def _kokoro_wav(text, cfg):
    import numpy as np
    a, sr = _kk().create(text, voice=cfg.get("kokoro_voice", "am_fenrir"), speed=cfg.get("speed", 1.0), lang="en-us")
    idx = np.where(np.abs(a) > .01)[0]
    if len(idx): a = a[max(0, idx[0] - 240): idx[-1] + 240]
    return a, sr

def _write_mp3(a, sr, out_mp3):
    import soundfile as sf, subprocess
    sf.write(out_mp3 + ".wav", a, sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out_mp3 + ".wav", "-b:a", "192k", out_mp3], check=True)

def tts(text, out_mp3, cfg):
    if cfg.get("provider", "kokoro") == "kokoro":
        a, sr = _kokoro_wav(text, cfg); _write_mp3(a, sr, out_mp3); return None
    return tts_elevenlabs(text, out_mp3, cfg)

def tts_elevenlabs(text, out_mp3, cfg):
    key = os.environ["ELEVENLABS_API_KEY"]
    body = {"text": text, "model_id": cfg.get("model_id", "eleven_multilingual_v2"),
            "voice_settings": {"stability": cfg.get("stability", .5), "similarity_boost": cfg.get("similarity", .75),
                               "style": cfg.get("style", 0.0), "use_speaker_boost": True, "speed": cfg.get("speed", 1.0)}}
    req = urllib.request.Request(API.format(voice=cfg["voice_id"]), data=json.dumps(body).encode(),
                                 headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=180) as r: res = json.loads(r.read())
            break
        except Exception as e:
            if attempt == 3: raise
            print("ElevenLabs retry:", e); time.sleep(5 * (attempt + 1))
    open(out_mp3, "wb").write(base64.b64decode(res["audio_base64"]))
    return res.get("alignment") or res.get("normalized_alignment")

def word_timings(sentences, alignment):
    """Map character timings back to the words of each sentence."""
    chars = alignment["characters"]; st = alignment["character_start_times_seconds"]; en = alignment["character_end_times_seconds"]
    full = "".join(chars)
    out = []; pos = 0
    for s in sentences:
        words = []
        for m in re.finditer(r"\S+", s):
            w = m.group(0)
            idx = full.find(w, pos)
            if idx < 0:  # fall back: search for the word without punctuation
                core = w.strip(",.?!\"'")
                idx = full.find(core, pos); w_len = len(core)
            else:
                w_len = len(w)
            if idx < 0: raise ValueError(f"could not align word {w!r}")
            core_end = idx + w_len - 1
            while core_end > idx and chars[core_end] in ",.?!\"'": core_end -= 1
            words.append({"w": w, "s": st[idx], "e": en[core_end]})
            pos = idx + w_len
        out.append(words)
    return out

def _weight(w):
    core = re.sub(r"[^0-9A-Za-z.,$%]", "", w)
    if any(ch.isdigit() for ch in core):
        try:
            from num2words import num2words
            n = re.sub(r"[^0-9.]", "", core).strip(".")
            spoken = num2words(int(n)) if n.isdigit() else num2words(float(n))
            if 1900 <= float(n) <= 2099 and n.isdigit(): spoken = num2words(int(n), to="year")
            return len(spoken) + (8 if "$" in core else 0) + (7 if "%" in core else 0)
        except Exception:
            return len(core) * 3
    return max(2, len(core))

def speak_story_kokoro(sentences, out_mp3, cfg):
    """One clip per sentence (exact sentence timing); words spread inside each sentence by spoken length."""
    import numpy as np
    parts, sents, t = [], [], 0.0
    for i, s in enumerate(sentences):
        a, sr = _kokoro_wav(s, cfg); d = len(a) / sr
        words = s.split(); ws = [_weight(w) for w in words]; tot = sum(ws) or 1
        lead, tail = .06, .1; span = max(.1, d - lead - tail); cur = t + lead; row = []
        for w, k in zip(words, ws):
            dd = span * k / tot; row.append({"w": w, "s": cur, "e": cur + dd * .92}); cur += dd
        sents.append(row)
        gap = .45 if s.rstrip().endswith((".", "?", "!")) else .25
        parts += [a, np.zeros(int(sr * gap))]; t += d + gap
    _write_mp3(np.concatenate(parts), sr, out_mp3)
    return {"dur": t, "sents": sents}

def speak_story(sentences, out_mp3, cfg):
    if cfg.get("provider", "kokoro") == "kokoro": return speak_story_kokoro(sentences, out_mp3, cfg)
    text = " ".join(sentences)
    al = tts(text, out_mp3, cfg)
    sents = word_timings(sentences, al)
    dur = max(al["character_end_times_seconds"])
    return {"dur": dur + .3, "sents": sents}

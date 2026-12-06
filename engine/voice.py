"""ElevenLabs text-to-speech with word timings."""
import base64, json, os, re, time, urllib.request

API = "https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps"

def tts(text, out_mp3, cfg):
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

def speak_story(sentences, out_mp3, cfg):
    text = " ".join(sentences)
    al = tts(text, out_mp3, cfg)
    sents = word_timings(sentences, al)
    dur = max(al["character_end_times_seconds"])
    return {"dur": dur + .3, "sents": sents}

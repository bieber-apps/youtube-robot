"""Music bed, sound effects and final mix."""
import subprocess, wave
import numpy as np

SR = 48000

def load(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)

def _lp(x, a):
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)): acc += a * (x[i] - acc); y[i] = acc
    return y
def note(m): return 440 * 2 ** ((m - 69) / 12)

PROGS = [
    [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [48, 52, 55]), (55, [55, 59, 62])],   # Am F C G
    [(50, [50, 53, 57]), (46, [46, 50, 53]), (48, [48, 52, 55]), (45, [45, 49, 52])],   # Dm Bb C A
    [(52, [52, 55, 59]), (48, [48, 52, 55]), (55, [55, 59, 62]), (50, [50, 54, 57])],   # Em C G D
]

def music(N, start_beat_at=0.0, seed=0, bpm=100, gaps=()):
    rng = np.random.default_rng(seed); prog = PROGS[seed % len(PROGS)]
    BEAT = 60 / bpm; BAR = 4 * BEAT; T = N / SR; mus = np.zeros(N)
    for b in range(int(T / BAR) + 1):
        root, ch = prog[b % 4]; s = int(b * BAR * SR); e = min(N, int((b + 1) * BAR * SR))
        if e <= s: break
        tt = np.arange(e - s) / SR; seg = np.zeros(e - s)
        for m in ch:
            for det in (-.1, 0, .1):
                f = note(m + 12) * 2 ** (det / 12); seg += np.sin(2 * np.pi * f * tt) + .3 * np.sin(4 * np.pi * f * tt)
        env = np.minimum(1, np.minimum(tt / .3, (tt[-1] - tt + 1e-3) / .3))
        mus[s:e] += seg * env * .02
        for k in range(8):
            st = b * BAR + k * BEAT / 2
            if st < start_beat_at: continue
            i = int(st * SR); n = min(int(BEAT / 2 * SR), N - i)
            if n <= 0: continue
            tb = np.arange(n) / SR
            mus[i:i + n] += np.sin(2 * np.pi * note(root - 24) * tb) * np.exp(-tb / .18) * .22
    for k in range(int(T / BEAT)):
        kt = k * BEAT
        if kt < start_beat_at or kt > T - 1.5 or any(g - .1 < kt < g + 1.0 for g in gaps): continue
        i = int(kt * SR); n = min(int(.3 * SR), N - i); tb = np.arange(n) / SR
        mus[i:i + n] += np.sin(2 * np.pi * np.cumsum(50 + 110 * np.exp(-tb / .03)) / SR) * np.exp(-tb / .1) * .5
    for k in range(int(T / (BEAT / 2))):
        st = k * BEAT / 2
        if st < start_beat_at + 2 * BEAT or k % 2 == 0 or st > T - 1.5: continue
        i = int(st * SR); n = min(int(.04 * SR), N - i); nz = rng.standard_normal(n); nz -= _lp(nz, .6)
        mus[i:i + n] += nz * np.exp(-np.arange(n) / SR / .01) * .06
    for g in gaps:
        i0 = int(max(0, g - .05) * SR); i1 = min(N, int((g + .9) * SR))
        if i1 > i0: mus[i0:i1] *= np.linspace(0, 1, i1 - i0) ** 2
    return mus

_rng = np.random.default_rng(7)
def whoosh(d=.45, g=.22):
    n = int(d * SR); nz = _rng.standard_normal(n); tt = np.linspace(0, 1, n)
    out = np.zeros(n); acc = 0.0; a = .02 + .25 * np.sin(np.pi * tt) ** 2
    for i in range(n): acc += a[i] * (nz[i] - acc); out[i] = acc
    return out / np.abs(out).max() * np.sin(np.pi * tt) ** 1.5 * g
def boom(g=.7, d=1.4):
    n = int(d * SR); tb = np.arange(n) / SR
    x = np.sin(2 * np.pi * np.cumsum(38 + 90 * np.exp(-tb / .06)) / SR) * np.exp(-tb / .45)
    nz = _rng.standard_normal(n); nz -= _lp(nz, .4)
    return (x + nz * np.exp(-tb / .12) * .25) * g
def ding(f=1318, g=.18, d=1.2):
    tb = np.arange(int(d * SR)) / SR
    return (np.sin(2 * np.pi * f * tb) + .5 * np.sin(2 * np.pi * f * 2.01 * tb) + .25 * np.sin(2 * np.pi * f * 3.02 * tb)) * np.exp(-tb / .35) * g
def pop(g=.25):
    tb = np.arange(int(.12 * SR)) / SR
    return np.sin(2 * np.pi * np.cumsum(900 - 600 * tb / .12) / SR) * np.exp(-tb / .03) * g
def tick(g=.12):
    tb = np.arange(int(.05 * SR)) / SR
    return np.sin(2 * np.pi * 2200 * tb) * np.exp(-tb / .008) * g
def riser(d=1.2, g=.08):
    n = int(d * SR); nz = _rng.standard_normal(n); nz -= _lp(nz, .2); return nz * np.linspace(0, 1, n) ** 2 * g
def correct(g=.16):
    return np.concatenate([ding(1047, g, .12)[: int(.1 * SR)], ding(1568, g, 1.0)])

SFX = {"whoosh": lambda: whoosh(), "boom": lambda: boom(.9), "boom_mid": lambda: boom(.5), "boom_soft": lambda: boom(.45),
       "ding": lambda: ding() + np.pad(boom(.25, .8), (0, int(1.2 * SR) - int(.8 * SR))), "ding_hi": lambda: ding(1760, .1),
       "pop": lambda: pop(.28), "tick": lambda: tick(), "riser": lambda: riser(), "correct": lambda: correct()}

def mix(voice_parts, events, total, out_wav, music_start=0.0, seed=0, music_level=.32):
    """voice_parts: list of (start_time, samples). events: list of (name, time)."""
    N = int(total * SR); v = np.zeros(N)
    for st, x in voice_parts:
        i = int(st * SR); n = min(len(x), N - i)
        if n > 0: v[i:i + n] += x[:n]
    if np.abs(v).max() > 0: v = v / np.abs(v).max() * .9
    gaps = [t for n_, t in events if n_ == "gap"]
    mus = music(N, music_start, seed, gaps=gaps)
    k = int(.08 * SR); envv = np.convolve(np.abs(v), np.ones(k) / k, "same")
    duck = 1 - .55 * np.clip(envv / (envv.max() * .25 + 1e-9), 0, 1)
    k2 = int(.1 * SR); duck = np.convolve(duck, np.ones(k2) / k2, "same")
    mus = mus / (np.abs(mus).max() + 1e-9) * music_level * duck
    fo = int(1.5 * SR); mus[-fo:] *= np.linspace(1, 0, fo)
    sfx = np.zeros(N)
    for name, t in events:
        if name not in SFX: continue
        x = SFX[name](); i = int(max(0, t) * SR); n = min(len(x), N - i)
        if n > 0: sfx[i:i + n] += x[:n]
    m = v + mus + sfx; m = m / (np.abs(m).max() + 1e-9) * .95
    st = (np.stack([m, m], 1) * 32767).astype(np.int16)
    with wave.open(out_wav + ".raw.wav", "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out_wav + ".raw.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-ar", "48000", out_wav], check=True)

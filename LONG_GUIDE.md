# How to write a daily 3D video (channel: History Cutaway)

One video = one folder in `long/queue/YYYY-MM-DD-short-slug/` with 3 files:
`story.json` (words), `scene.py` (the 3D world + camera), `overlays.json` (labels, numbers, measuring lines).
GitHub renders the oldest folder every day at ~05:23 SA time (`make-long.yml`) and moves it to `long/done/`.
**Complete working example:** `long/done/2026-12-07-gotthard-base-tunnel/` (or still in `long/queue/` if not yet rendered).
Read all three of its files before writing a new one, and copy its structure.

## Pick the topic (alternate: look at the last folder in long/done + long/queue, do the other kind)
- **kind "history"** — a real, surprising event told as a cutaway: an escape, a heist, a siege, a rescue, a secret tunnel,
  a smuggling trick (e.g. The Great Escape, Alcatraz 1962, the Berlin tunnel 57, the Chilean miners rescue, Apollo 13).
- **kind "build"** — how something hidden or huge works/was built, as a cutaway: tunnels, dams, secret rooms, skyscraper foundations,
  canal locks, a mirror door hideout, a sofa hideout, the Channel tunnel, a nuclear bunker, Burj Khalifa foundations.
- It must be visual (things underground / inside / hidden), have 6–10 hard numbers, and a twist or a "wow" ending.
- Neutral and family-friendly: no gore, no recent tragedies, no politics opinions, no living private people.
- Never repeat a topic: check every folder name in `long/done/` and `long/queue/`.

## story.json
- `id` (slug), `kind` ("history" or "build"), `title` (≤ 70 chars + 1 emoji, a curiosity question or claim),
  `description` (2 lines + "Sources: ..." + 5 hashtags incl. #shorts), `tags` (6), `sources` (short names shown on screen).
- `sentences`: **12–15 sentences, 150–190 words, ~55–70 s.** Sentence 0 is the hook ("You need to…", "In 1944, 76 men…").
  Second-person "you" works great for builds. Last sentence: a question + "Tell me in the comments."
- **Write every number as words** in sentences (the free voice reads words best): "fifty seven kilometres", "nineteen forty four".
- `display`: map each spoken number phrase to how it shows in captions: `{"fifty seven kilometres": "57 KM"}`.
- `hot`: caption words to colour (lowercase display word → "gold" or "red"). Put the key numbers in.
- **Every fact must be checked on 2 trusted sources** (government, museum, encyclopaedia, the builder's site, major news).
  If you can't verify a number, leave it out.

## scene.py (Blender, via `long/kit3d.py` — read its function docstrings)
- Start with `import kit3d as K; from kit3d import T, TE, W, WE; K.setup(sky=(r,g,b))`, end with `K.finish()`.
- Timing helpers: `T(i)` = start of sentence i (seconds), `TE(i)` = its end, `W(i, "word")` = when that word is said.
- Build **separate sets far apart in x** (e.g. x≈0, 3000, 5000, 7000) and point the camera at one set per shot.
- Shapes: `box, cyl, tube, cone, sphere, prism (2D outline extruded), _xcyl (lying cylinder), cut / cut_cyl (carve holes)`.
  Ready-made: `ground_cutaway, drop_front, person, tree, forest, hut, ladder, tower, mountain, train`.
  Materials: textures 'sand','topsoil','grass','rock','darkrock','wood','hutwood','snow','roof','concrete','brick','water','clay','metal','asphalt'
  or colours 'yellow','orange','red','white','grey','dark','black','steel','uniform','skin' or an (r,g,b) tuple.
- Motion: `move, show, cover (digging reveal), grow, spin, bob, pulse_scale`.
- Camera: **one `K.shot(t0, cam_from, look_at, t1, cam_to, look_at2, lens)` per sentence** (slow push-in or slide; hard cut between shots).
  Use `T(i)` … `T(i+1)` for the times. Last shot ends at `TE(last) + 1.0`.
- `K.anchor("name", (x,y,z))` = a point that labels/measuring lines in overlays.json attach to.
- The classic look: ground/mountain cut in half at y=0, camera at negative y looking at +y, things inside the cut.

## overlays.json (a list; times are "sentence" or "sentence:word" or "e3" (end of 3) or "end", with optional +0.5/-0.3)
Word refs use the spoken word ("2:fifty") or the caption word ("2:57"); both work.
- `{"type":"label","anchor":"tbm","text":"TUNNEL BORING MACHINE","from":"3:boring","to":"4","dx":0,"dy":-300}`
- `{"type":"dim","a":"head_top","b":"head_bot","text":"9.5 m","from":"4:nine","to":"5","side":40}` — measuring line
- `{"type":"trace","points":["tun_start","tun_end"],"from":"1","to":"3","grow_from":"1","grow_to":"e2"}` — glowing path
- `{"type":"counter","from":"2:fifty","to":"3","start":0,"end":57,"format":"{:,.0f} KM","sub":"TUNNEL LENGTH","count_to":"e2"}`
- `{"type":"pill","text":"x4 MACHINES","from":"3:four","to":"4","color":"gold","y":340}`
- `{"type":"tint","from":"6","to":"7","color":"#FF5A2A","strength":0.35}`, `{"type":"night",...}`, `{"type":"spotlight","anchor":...}`
- `{"type":"card","from":"12","to":"13","lines":[["LONGEST + DEEPEST",60,"white"],["RAILWAY TUNNEL",60,"gold"]],"y":300}`
- `{"type":"question","from":"13","to":"end","lines":["WOULD YOU","RIDE THROUGH IT?"]}`
Aim for something new on screen every 2–4 seconds. Keep text in the top 40% of the screen (captions sit lower).

## Check before pushing (required)
`python3 long/make_long.py long/queue/<folder> --preview 2,6,10,...` (one time per ~4 s) then look at
`long/queue/<folder>/preview_sheet.png`. Fix: empty/black frames, camera inside objects, labels off-screen,
wrong numbers, overlays that don't match what's shown. Repeat until it looks good. Then commit only the 3 files and push.

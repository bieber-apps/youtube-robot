# YouTube robot

Makes and posts Shorts for two channels:
- **Africa in Numbers** — narrated data stories (voice: ElevenLabs), from storyboards in `storyboards/queue/`.
- **Geo Quiz Rush** — geography quizzes (country shapes, flags, capitals, which is bigger), Easy → Impossible.

## How it runs
| When (SA time) | What | Where |
|---|---|---|
| Daily ~02:17 | Build 1 data story + 2 geography quizzes → `outbox` branch | GitHub Actions (`.github/workflows/make-videos.yml`) |
| Daily ~11:43 | Upload the day's videos and **schedule** them in YouTube Studio for the best times (see `config.json → schedule`) | Claude scheduled task, using Claude in Chrome (see `POSTING_GUIDE.md`) |
| Weekly (Sunday evening) | Research + write 7 new data storyboards | Claude scheduled task (see `STORYBOARD_GUIDE.md`) |

## Posting times (South Africa time)
- **Africa in Numbers:** 1 a day — Mon–Fri 17:30, Sat–Sun 13:00
- **Geo Quiz Rush:** 2 a day — 17:00 and 00:30
Posting stays **off** until `posting_enabled` in `config.json` is set to `true`.

## Voice
Free **Kokoro** voice "Fenrir" (runs on GitHub, costs nothing). To use ElevenLabs instead, set `voice.provider` to
`"elevenlabs"` in `config.json` and add the secret `ELEVENLABS_API_KEY` (GitHub → Settings → Secrets and variables → Actions).

## Run by hand
GitHub → **Actions** → **Make videos** → **Run workflow**.

## Files
- `engine/` — video engines (`story.py`, `quiz.py`), voice, audio, `build.py`, `check.py` (storyboard checker)
- `config.json` — voice settings, channel names and ids
- `state/` — what's been posted (`posted.json`) and which quiz flags were used

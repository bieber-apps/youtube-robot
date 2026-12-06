# YouTube robot

Makes and posts Shorts for two channels:
- **Africa in Numbers** — narrated data stories (voice: ElevenLabs), from storyboards in `storyboards/queue/`.
- **3 Second Quiz** — "Guess the flag" quizzes, Easy → Impossible.

## How it runs
| When (SA time) | What | Where |
|---|---|---|
| Daily ~02:17 | Build 1 data story + 2 flag quizzes → `outbox` branch | GitHub Actions (`.github/workflows/make-videos.yml`) |
| Daily ~12:37 and ~20:23 | Post waiting videos to YouTube | Claude scheduled task, using Claude in Chrome (see `POSTING_GUIDE.md`) |
| Weekly (Sunday evening) | Research + write 7 new data storyboards | Claude scheduled task (see `STORYBOARD_GUIDE.md`) |

## Secrets (GitHub → Settings → Secrets and variables → Actions)
- `ELEVENLABS_API_KEY` — your ElevenLabs API key.

## Run by hand
GitHub → **Actions** → **Make videos** → **Run workflow**.

## Files
- `engine/` — video engines (`story.py`, `quiz.py`), voice, audio, `build.py`, `check.py` (storyboard checker)
- `config.json` — voice settings, channel names and ids
- `state/` — what's been posted (`posted.json`) and which quiz flags were used

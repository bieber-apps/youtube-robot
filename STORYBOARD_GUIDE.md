# How to write a storyboard (data stories on "Geo Quiz Rush")

Each video = one JSON file in `storyboards/queue/`. The robot builds the oldest one each day
(file names sort by date, so name them `YYYY-MM-DD-short-slug.json`).
See `storyboards/example_nigeria.json` for a complete, working example.

**First read `state/topic_tips.md` if it exists** (weekly lessons from the channel's real stats) and follow it.

## Rules (most important first)
1. **Every number must be real and checked.** Use a trusted source (World Bank, IMF, UN, Stats SA,
   Our World in Data, central banks). Compute differences/percentages with code, never in your head.
   Put the source in `"source"`. If you can't verify a number, don't use the topic.
2. **Story first.** A good topic has a twist: a rank change, a comeback, a crash, a surprising comparison.
   Africa-focused (South Africa, Nigeria, Kenya, Egypt…) works best for this channel.
3. **Length:** 9–13 short sentences, 110–140 words, about 40–55 seconds spoken.
4. **Sentence 0 is the hook** — the most surprising fact, stated in under 12 words. No intro, no "did you know".
5. **Last two sentences:** a question about the future + "Tell me in the comments."
6. Write numbers as digits with `$` (e.g. `$427 billion`, `2023`). Short words. No abbreviations the
   voice might misread (write "US dollars", not "USD").
7. Neutral, factual tone. No politics opinions, no tragedies/violence topics, nothing about real people's private lives.
8. Each topic only once — check `storyboards/done/` and `storyboards/queue/` first.

## Top-level fields
`id` (slug), `channel` ("data"), `title` (≤ 70 chars, curiosity-driven), `description` (2–3 lines + source + 3–5 hashtags incl. #shorts),
`tags` (list), `source`, `hot` (optional: word → colour for caption highlights), `sentences` (list), `scenes` (list).

## Word references
Many fields take a reference like `"3:crashed"` = sentence index 3, the first word starting with "crashed".
`"9"` alone = the start of sentence 9.

## Scenes
Each scene has `type` and `from` (sentence index where it starts; the first scene must be `from: 0`).
A scene lasts until the next scene starts. Use 5–7 scenes; change scene every 1–2 sentences.
Flags use 2-letter country codes (`"ZA"`, `"NG"`, `"KE"`…). Colours: gold, red, green, blue, purple,
orange, teal, pink, lime, or a hex like `"#FF4D5E"`.

| type | what it shows | fields |
|---|---|---|
| `hook` | flag(s) + big counting number + stamp | `flag` or `flags` (≤3), `value`, `prefix`, `suffix`, `decimals`, `count_at`, `count_end`, `label`, `stamp`, `stamp_at`, `color`, `arrow` ("up"/"down") |
| `bars` | ranked bars with flags (2–6 rows); can re-rank to new values | `year`, `subtitle`, `prefix`, `suffix`, `rows` [{`flag`,`name`,`value`,`color`}], `crown_at`, `glow_at`, `then` {`at`, `year`, `rows` [{`flag`,`value`}], `badge`, `badge_row`} |
| `line` | a line over time, can turn red at a point | `title`, `subtitle`, `prefix`, `suffix`, `points` [[year,value]…], `split_index`, `split_at`, `badge`, `color`, `color2` |
| `coin` | a currency coin that floats and can crash | `symbol` (₦ R $ € £ ₵ KSh), `title`, `subtitle`, `float_at`, `crash_at`, `crash_text` |
| `map` | region map, highlight countries, crown, stat panel | `region` (africa, europe, asia, world, south_america, north_america, middle_east), `highlight` (code or list), `color`, `label`, `highlight_at`, `crown_at`, `panel_at`, `panel_title`, `panel_value`, `panel_prefix`, `panel_suffix`, `panel_count_at`, `panel_sub` |
| `bigtext` | big statement lines that pop in | `flag` (optional), `color`, `lines` [{`text`, `at`, `color`, `size`}] |
| `question` | final question with 2–4 flags + comment bubble | `title`, `flags` [{`flag`,`name`}], `bubble_at` |

Recommended shape: hook → bars/line (setup) → twist (coin/line/bars `then`) → map or bigtext (payoff) → question.

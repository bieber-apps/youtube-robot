# How the poster posts a video (for the scheduled Claude task)

Repo: `bieber-apps/youtube-robot`. Videos waiting to be posted live on the **`outbox`** branch in `outbox/`:
`<id>.mp4` (full quality), `<id>_small.mp4` (≤3.7 MB backup copy, only for big videos) and `<id>.json`
(`channel` = "data" or "quiz", `title`, `description`, `tags`). Already-posted ids are keys in `state/posted.json` on `main`.

## Steps
1. `git clone` the repo (main) and `git clone --branch outbox --depth 1` the outbox into a separate folder.
0. If `config.json → posting_enabled` is `false`, do nothing and stop (the owner hasn't switched posting on yet).
2. Pending = ids in the outbox whose id is not in `state/posted.json`. The poster runs **once a day (around midday)**
   and uses YouTube's own **Schedule** option, so videos go live at the best times even if the computer is off later.
   Fill the open slots in `config.json → schedule` (SA time, `timezone`) for the next 24 hours, per video type
   (`quiz`, `data`, `long`). Oldest id first; never two videos in the same slot. If a type has no video waiting, leave its slot empty.
   Look at `state/posted.json` for slots already used.
2b. **Quality check before uploading (every video).** For each video you plan to post, make a contact sheet:
   `ffmpeg -i <ID>.mp4 -vf "fps=1/4,scale=270:-1,tile=6x3" -frames:v 1 sheet_<ID>.jpg` (long videos also have `<ID>_sheet.jpg`)
   and look at it with the Read tool. Also read the `.json` title/description. **Skip** (don't upload) a video that has:
   black or empty frames, broken/garbled text, labels off-screen, a wrong-looking fact or number, a title that doesn't
   match the video, or anything not family-friendly. Add a skipped id to `state/posted.json` as
   `{"skipped": "<reason>"}` so it isn't tried again, and mention it in the report.
3. In Claude in Chrome: open a new tab at `https://studio.youtube.com/channel/<CHANNEL_ID>` using `config.json → channel_ids`.
   Check the channel name shown in Studio matches `config.json → channels[<channel>]`. If it doesn't, stop and report.
4. Click **Create → Upload videos**. Don't click the file picker. Load the video into the hidden file input with
   javascript_tool:
   ```js
   const url = "https://raw.githubusercontent.com/bieber-apps/youtube-robot/outbox/outbox/<ID>.mp4";
   const blob = await fetch(url).then(r => r.blob());
   const file = new File([blob], "<ID>.mp4", {type: "video/mp4"});
   const input = document.querySelector('input[type=file]');
   const dt = new DataTransfer(); dt.items.add(file); input.files = dt.files;
   input.dispatchEvent(new Event('change', {bubbles: true}));
   ```
   If that doesn't start the upload, use the file_upload tool with the local `<ID>_small.mp4` (or `<ID>.mp4` if it is under 3.7 MB) from your clone.
5. Details page: replace the title with `title` (≤100 chars) and paste `description`. Audience: **"No, it's not made for kids"**.
   Altered content: **No** (these are animated graphics, not realistic footage of real people or events).
   Click **Next** until **Visibility**, choose **Schedule**, set the date and time of the slot (South Africa time —
   check the time zone shown), click **Schedule**. Copy the video link from the dialog.
6. Add `"<ID>": {"channel": ..., "url": ..., "slot": "<YYYY-MM-DD HH:MM>", "uploaded": "<ISO time>"}` to `state/posted.json` on main, commit, `git pull --rebase`, push.
7. If something fails twice, stop, append a short line to `state/poster_log.md` (time, id, what went wrong), push, and report it.
   Never post the same id twice: check YouTube Studio's content list for the same title before uploading if a previous run may have failed mid-way.
8. **Daily report** (your final message, short and plain): what was scheduled (title, channel, time), anything skipped and why,
   and robot health: with `gh api repos/bieber-apps/youtube-robot/actions/runs?per_page=10` check the latest
   "Make videos" and "Make long 3D video" runs; if one failed or hasn't run in 26 hours, say so in one line
   and re-run it once (`gh api -X POST repos/bieber-apps/youtube-robot/actions/workflows/<file>/dispatches -f ref=main`).
   Also say how many videos are waiting in the outbox per type and how many stories are queued
   (`storyboards/queue/`, `long/queue/`), and warn if any type will run out within 2 days.

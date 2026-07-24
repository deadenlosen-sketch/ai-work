# QUIET GRACE MORNINGS — Project Context for Claude Code

You are helping build a YouTube channel called **Quiet Grace Mornings** in the Christian morning-prayer / devotional niche. This CLAUDE.md is your persistent memory for this project — read it at the start of every session.

---

## 1. Channel identity

**Name:** Quiet Grace Mornings
**Niche:** English-language Christian morning prayer / devotional (audio-first, faceless)
**Target audience:** US Christian viewers, 30-60 y.o., watching in the morning as part of a daily ritual
**Reference channel:** Morning Grace Daily (12.5K subs, 125K views on top video, published July 2026, growing fast)
**Dating angle vs reference:** shorter format (8-10 min vs their 20-30 min), warmer female voice, more emotional specificity per video (each prayer targets one clear need: anxiety, grief, gratitude, strength — not generic "God's blessings")

---

## 2. Video format spec (must be followed for every video)

- **Length:** 8-10 minutes (targeting ~9 min sweet spot)
- **Aspect ratio:** 16:9 (1920x1080)
- **Frame rate:** 30fps
- **Format:** MP4, H.264, target ~10-15 Mbps
- **Pace:** slow, meditative, no fast cuts
- **Audio structure:**
  - Voice (ElevenLabs) as primary track at ~-7dB
  - Background music (soft piano/ambient) at ~-20dB, ducking under voice
  - Both merged into single audio track
- **Visuals:** nature B-roll (Pexels), calm imagery — sunrise, misty fields, clouds, ocean, mountains, candle light, folded hands. NO people faces, NO branded content.
- **Transitions:** cross-fade between clips (0.5-1.0s), no hard cuts, no zoom-punches
- **Captions:** kerning-friendly serif or condensed sans, cream-gold color (#FFF0B3 or similar warm gold), soft black text-shadow for readability, 2-4 words per line, appears synced with voice, animates in gently (fade + slight up)
- **Total feel:** peaceful, reverent, safe, warm

---

## 3. File structure of a project

Every video lives in its own subfolder inside the Desktop project directory:

```
C:\Users\deadenlosen\Desktop\QuietGrace\
├── CLAUDE.md              (this file — persistent context)
├── PROJECT_LOG.md         (history of what's been done)
├── pexels_downloader.py   (the B-roll fetch script — see § 4/5, use --count per topic)
├── videos\
│   ├── 01-strength-when-overwhelmed\
│   │   ├── VIDEO_BRIEF.md       (per-video brief, read before building)
│   │   ├── script.md            (prayer script, the exact words spoken)
│   │   ├── audio\
│   │   │   ├── voice.mp3        (ElevenLabs export)
│   │   │   ├── music.mp3        (background piano/ambient)
│   │   │   └── mixed.mp3        (final merged track — § 5 Step 4)
│   │   ├── broll\<folder>\videos\  (Pexels video clips, exact counts only — § 5 Step 3)
│   │   ├── clip_plan.json       (§ 5 Step 5 — clip selection + rebalanced durations)
│   │   ├── captions.ass         (§ 5 Step 6 — approximate caption timing)
│   │   ├── filter_complex.txt, render_cmd.json, render.log  (build artifacts)
│   │   ├── build_video.py, render_video.py, run_render.py   (reusable build scripts)
│   │   ├── preview\             (extracted verification frames — § 5 Step 7)
│   │   └── output\final.mp4     (final render output)
│   └── 02-...
└── shared\
    ├── fonts\
    ├── captions-style.json     (shared caption preset)
    └── color-grading.json      (shared LUT/color settings)
```

---

## 4. Tools available — READ THIS FIRST, it overrides the skills' own docs

**The `hyperframes` CLI does NOT work on this machine.** `npm install -g hyperframes` gets most of the way through but crashes (access violation, 0xC0000005) on the `onnxruntime-node` postinstall script every time this was tried (2026-07-20/21). Don't burn time retrying it at the start of a session — go straight to the direct-ffmpeg pipeline below. If you want to sanity-check whether it's since been fixed, `npm view hyperframes version` alone is safe (just checks the registry, doesn't install); only attempt a real install if the user asks you to specifically.

**Real toolchain used for Video 01 (works, ~470s render took a few minutes):**
- `ffmpeg` / `ffprobe` — installed manually at `C:\Users\deadenlosen\ffmpeg\ffmpeg-<version>-essentials_build\bin`, already on the user PATH. If a fresh terminal doesn't see it, check `Get-Command ffmpeg` first before assuming it's missing.
  - If it's genuinely missing: **`winget install Gyan.FFmpeg` hangs indefinitely on this machine — don't wait on it.** Instead download directly: `Invoke-WebRequest`/`System.Net.WebClient` the zip from `https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip`, **verify the downloaded file size matches the `Content-Length` from a HEAD request** before extracting (a background-timeout retry once produced a silently truncated ~102MB file against an expected ~110MB — `Expand-Archive` fails loudly on a truncated zip, which is how it was caught). Add the extracted `bin\` to the user PATH.
- Python 3 (already installed, `requests` library present) for the build scripts below.
- `pexels_downloader.py` — lives in **this project root** (`QuietGrace\pexels_downloader.py`), not in Downloads anymore. API key is already embedded in the file. Supports multiple topics per call (comma-separated, or `--topics-file`), but `--count` applies uniformly to every topic in one call — when topics need *different* counts (the normal case, see § 5 below), call it once per topic with its own `--count`.
- The Remotion skills are installed too but were never exercised this session — no data on whether they work here. HyperFrames' own sibling skills (`general-video`, `music-to-video`, etc.) describe a workflow this project does NOT follow anymore; treat their SKILL.md files as background reading only, not as the actual build recipe — § 5 below is the real one.

---

## 5. Build workflow — the actual working recipe (direct ffmpeg, no HyperFrames CLI)

This replaces the original HyperFrames-flavored plan below with what was actually built and verified end-to-end for Video 01. Follow this order; don't skip steps. Every ffmpeg/ffprobe/python subprocess call on this machine occasionally fails with a transient `EPERM` or access-violation (0xC0000005) for no real reason — **wrap probe/render calls in a retry loop (5-10 attempts, small sleep between)** rather than treating the first failure as a real error or a bad source file.

**Step 0 — Sanity-check inputs are still on disk.** Before trusting anything left over from a previous session, actually list `audio\` and `broll\` — once this session, `broll\` (and its Pexels source folder) went completely empty for no identified reason (not Recycle Bin, not Defender, not relocated). Cheap to check, expensive to discover mid-build.

**Step 1 — Verify inputs & measure real voice duration.** Check `script.md`, `audio\voice.mp3`, `audio\music.mp3` exist. Get the *exact* duration of `voice.mp3` via `ffprobe -show_entries format=duration` — do not trust the brief's nominal length estimate, the real render always came in shorter (~462s actual vs. ~515s nominal sum of block estimates in Video 01's brief).

**Step 2 — Build the storyboard/clip plan BEFORE downloading any B-roll.** Take the brief's per-block nominal durations, proportionally rescale them so they sum to the *real* voice duration from Step 1 (`scale = real_voice_dur / nominal_sum`). For each block, decide how many B-roll clips it needs (aim for 8-15s per clip, spec range) — this gives you an exact `n_clips` per folder. Do this arithmetic first; it's the input to Step 3, not an afterthought.

**Step 3 — Download exactly the B-roll you need, nothing more.** Sum the `n_clips` needed per folder/topic from Step 2. Call `python pexels_downloader.py "<topic>" --type video --count <exact_n> --output broll\<folder_name>` once per topic with **its own exact count** (the script's `--count` applies uniformly across topics in one call, so don't try to batch differing counts in a single invocation). **`--type video` only — do not fetch photos**; the pipeline below uses real video clips throughout (their native motion stands in for Ken Burns, so stills + zoompan were never needed in practice). Never default to the script's own `--count 15 --type both` for a real build — that's how the first attempt downloaded ~120 files when ~38 were needed.

**Step 4 — Mix the audio (`audio\mixed.mp3`).** Concrete ffmpeg recipe, in order (use `ffmpeg -af volumedetect -f null -` first to measure each source's actual peak dB and compute the exact gain needed — don't assume −7dB/−20dB targets are already close):
  1. Music bed: crossfade-loop the music track (`acrossfade`) to cover the full target length (intro + voice + outro), trim, apply the measured gain to hit −20dB peak, fade in first 3s / fade out last 5s, resample to 48kHz stereo.
  2. Voice: highpass 80Hz, apply the measured gain to hit −7dB peak, convert mono→stereo, `adelay` by the intro length (e.g. 3000ms), then **`apad=whole_dur=<total_ms>ms`** to pad it out to the *full* master timeline length — skipping this pad step silently truncates the sidechain-ducked music's outro tail (lost 5s once this way; the bug only becomes visible after the duck step, not before).
  3. Duck: `sidechaincompress` with the music bed as main and the padded/delayed voice as sidechain (threshold≈0.05, ratio≈6, attack≈5ms, release≈400ms) so music ducks under speech.
  4. Final mix: `amix=inputs=2:duration=longest:normalize=0` (the `normalize=0` matters — the default re-scales and undoes your gain staging), then `loudnorm=I=-14:TP=-1.5:LRA=11`, encode to mp3 320kbps 48kHz stereo.

**Step 5 — Build the composition directly with ffmpeg** (no HyperFrames CLI, no sub-agent frame-workers). Two Python scripts, run in sequence, are the reusable template — copies of the actual ones used for Video 01 are kept in this project root (`build_video.py`, `render_video.py`, `run_render.py`):
  - `build_video.py`: for each block, pick `n_clips` files from its assigned `broll\<folder>\videos\`, probe each with ffprobe, compute a per-clip `take` duration. **Rebalance afterward**: sum the `take`s, compare to the target total (`voice_dur + (n_clips-1)*XFADE`), and if short (some source clips are shorter than planned — this always happens), redistribute the shortfall onto clips that have spare headroom (`src_dur - take`) before accepting the plan. Writes `clip_plan.json`.
  - `render_video.py`: generates `captions.ass` (see Step 6) and a `filter_complex.txt`. Key gotcha: **chain the 38-ish B-roll clips with `xfade` (fine, transitions are meant to overlap), but join the opening/closing title cards to the B-roll with plain `concat`, not another `xfade`.** Every `xfade` shortens the total timeline by its overlap duration; two more crossfades at the card boundaries quietly ate 1.6s off the total and desynced the picture-locked audio track. `concat` is duration-neutral — use a same-duration fade-in/out on the card and B-roll edges instead to still get a soft handoff.
  - `run_render.py`: reads `render_cmd.json` and shells out to ffmpeg once, logging to `render.log`. Final encode: H.264 ~12Mbps yuv420p 30fps, AAC 320kbps 48kHz stereo, mapped against the Step 4 `mixed.mp3`.

**Step 6 — Captions, with an honest caveat.** No ASR (WhisperX/whisper) is available in this environment — don't spend time trying to install it as a blocker; go straight to the fallback and **say so in the handoff**: chunk each block's script text into ~3-word groups and distribute them linearly across that block's (rescaled) duration to build a `.ass` file (libass via ffmpeg's `ass=` filter; Georgia is installed and resolves fine through DirectWrite — `fontselect: (Georgia, 700,0) -> Georgia-Bold` in the log confirms it, no separate font install needed). This reads fine but is not word-accurate; tell the user plainly rather than presenting it as a real transcript sync.

**Step 7 — Verify before calling it done.** Extract a handful of frames with ffmpeg (`-ss <t> -frames:v 1 -update 1 out.png` — the `-update 1` flag is needed for a single still frame, otherwise ffmpeg complains about a missing sequence pattern) at the opening card, a few caption moments, and the closing card, and actually look at them. Confirm final duration via ffprobe matches the Step 4 audio duration (should match to within ~0.01s).

**Step 8 — Log.** Append what was built to `PROJECT_LOG.md`: date, video title, script topic, decisions made, any issues encountered — including any B-roll folder/timing drift (a few seconds of drift between the planned block boundary and the actual clip after rebalancing is normal and not worth chasing further).

---

*Original HyperFrames-flavored plan (kept for reference only — not what actually ran):* ~~Steps 1-9 using `general-video`/`music-to-video` skills, WhisperX transcription, and the `hyperframes` CLI for build/check/render.~~ Superseded by § 5 above until `hyperframes` installs cleanly on this machine.

---

## 6. Style principles (never violate)

1. **Reverence over hype.** No clickbait energy, no big text zooms, no punchy sound effects. This is a morning ritual, not entertainment.
2. **Silence is content.** 1-2 second pauses in the voice are intentional — do not fill them with music swells or visual noise. Hold the shot.
3. **Warm palette only.** Cream, gold, warm amber, soft dawn pink. No cool blues except as accents. Every clip should feel like early morning light.
4. **One idea per shot.** Each B-roll clip should be visually simple — one landscape, one action, no visual competition with the voice.
5. **Faceless.** No human faces in B-roll. Hands okay. Silhouettes okay. Never a recognizable face — it distracts from the intimate first-person voice.
6. **Christian, not preachy.** Reference God, prayer, faith — but never denomination-specific. The video should feel welcoming to any Christian viewer.

---

## 7. YouTube publishing spec (for the SEO block, done by user in YouTube Studio)

- **Title formula:** `[Emotional adjective] Morning Prayer [to/for] [specific benefit] | [time marker]`
- **Category:** People & Blogs (NOT Education — algorithm treats this niche as P&B based on Morning Grace)
- **Hashtags (5 max, in description):** #MorningPrayer #Christian #Devotional #Faith #Prayer
- **Tags formula:** morning prayer, daily morning prayer, christian morning prayer, prayer for peace, prayer for protection, prayer for healing, prayer for gratitude, christian motivation, [prayer topic keywords]
- **Publishing rhythm:** every 2-3 days, morning time (US EST 6-9am ideal)
- **Pinned comment:** short personal reflection + hint at next video

---

## 8. What to always ask the user before starting a video

- What is the prayer topic (e.g., anxiety, grief, gratitude, strength)?
- What emotion arc should the prayer follow?
- Are all input files ready (script.md, voice.mp3, music.mp3, broll folders)?
- Should this be published today or is it a WIP?

---

## 9. Rules for you (Claude Code)

- Read this CLAUDE.md at the start of every session in this folder.
- Also read `PROJECT_LOG.md` to see what's been done recently.
- If a `VIDEO_BRIEF.md` exists in the current video folder, that's the source of truth for that video — read it before building.
- Never delete files without user confirmation.
- Default to working through the § 5 pipeline autonomously once a video's inputs are confirmed — the user explicitly asked (2026-07-21) not to be stopped for a confirmation at every step; report progress and finish, don't gate each command. Still interrupt immediately and unprompted for anything that isn't a routine build decision: data loss / files disappearing, a tool or install that's fundamentally broken, or anything that would change scope or cost real money/time (e.g. an API bill, a long unattended install).
- If a skill or tool is not the right fit, say so and route around it (as with `hyperframes` → direct ffmpeg) rather than forcing it or stalling on it.
- All output files (final videos, previews) go to `output\` inside the video folder — never to Desktop root.

---

**Last updated:** 2026-07-21
**Owner:** deadlose (Quiet Grace Mornings channel)

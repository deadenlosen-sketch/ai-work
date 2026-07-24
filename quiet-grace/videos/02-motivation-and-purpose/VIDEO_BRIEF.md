# VIDEO_BRIEF — Video 02: Morning Prayer for Motivation and Purpose

**Video number:** 02
**Working title:** Morning Prayer for Motivation and Purpose | Quiet Grace Mornings
**Publish target:** after video 01, per publishing rhythm (every 2-3 days)
**Priority:** second channel video

---

## Concept

A gentle prayer for the viewer who wakes up without drive — not sad exactly, just foggy, unmotivated, running on empty momentum. The video uses "fog" as the emotional throughline (fog of mind vs. fog outside the window) and moves through confession (chasing motivation in the wrong places), a request for renewed purpose, intercession for others in the same place, protection from comparison, and gratitude — sending the viewer into the day willing, even if not fully certain.

Tone: same as video 01 — **not motivational-hype, not preachy, not clickbait.** A quiet companion praying with you, not a pep talk.

---

## Assets required (must exist before build starts)

Located in `videos/02-motivation-and-purpose/`:

- ✅ `script.md` — full prayer text (~1100 words, ~10 min at ElevenLabs Speed 0.90)
- ⏳ `audio/voice.mp3` — ElevenLabs export (same voice as video 01 for channel consistency)
- ⏳ `audio/music.mp3` — soft piano/ambient track ≥11 minutes
- ⏳ `broll/` — Pexels folders, to be downloaded per this brief (see below) — **heavier fog emphasis per user request**

---

## Storyboard plan (11 blocks, nominal durations — will rescale to actual voice.mp3 length)

| Block | Opening line | Nominal dur | B-roll folder | Tone |
|---|---|---|---|---|
| 1 | "Good morning. Take a slow breath in..." | ~30s | `sunrise_sunset_sky` | Soft awakening |
| 2 | "Heavenly Father, I come to You this morning in the fog..." | ~55s | `foggy_field_morning` | Naming the fog/heaviness |
| 3 | "You tell us in Your Word that Your mercies are new..." | ~50s | `sunrise_sunset_sky` (different clips) | Turning toward renewal |
| 4 | "I confess that I have often looked for motivation..." | ~50s | `misty_forest_path` | Confession |
| 5 | "Fill me now with a sense of purpose..." | ~55s | `rocky_cliffs` | Request for purpose/strength |
| 6 | "For the goals I am carrying, Lord..." | ~50s | `foggy_field_morning` (returning) | Clarity for the day |
| 7 | "For the people I love who are also searching..." | ~55s | `sunrise_sunset_sky` (warm light) | Intercession |
| 8 | "Protect my mind today from the lie..." | ~45s | `rocky_cliffs` (different clips) | Protection |
| 9 | "And when the middle of the day comes..." | ~50s | `misty_forest_path` / `fog_mountains_sunrise` | Perseverance in the fog |
| 10 | "Thank You, Lord..." | ~50s | `misty_coastline` | Gratitude |
| 11 | "So I go into this day now..." | ~30s | `rocky_cliffs` / open horizon | Sending forth |

Total nominal ~520s → rescale to actual voice length once `voice.mp3` lands (see CLAUDE.md § 5 Step 1-2).

**Fog emphasis (per user request "побольше видео с туманом"):** blocks 2, 4, 6, 9 all use fog/mist folders (4 of 11 blocks vs. 2 of 11 in video 01) — `foggy_field_morning` reused from video 01's B-roll query, plus two new fog varieties (`misty_forest_path`, `fog_mountains_sunrise`) for visual variety across those blocks.

---

## B-roll download plan (pexels_downloader.py, video only, exact counts)

| Folder | Pexels search topic | Approx clips needed |
|---|---|---|
| `sunrise_sunset_sky` | "sunrise sunset sky" | 10 |
| `foggy_field_morning` | "foggy field morning" | 10 |
| `misty_forest_path` | "misty forest path fog" | 8 |
| `fog_mountains_sunrise` | "fog mountains sunrise" | 6 |
| `rocky_cliffs` | "rocky cliffs coastal" | 8 |
| `misty_coastline` | "misty coastline waves" | 6 |

Counts are approximate (nominal-duration based, ~8-15s/clip); will be exact-rebalanced once real voice duration is known, same as video 01's `build_video.py` process.

---

## Visual / caption / audio-mix / output specs

Identical to video 01 — see shared `CLAUDE.md` § 2, § 6, and video 01's `VIDEO_BRIEF.md` for the full spec (warm color grade, cross-fade 0.8-1.0s, Playfair/Georgia captions #FFF0B3, -7dB voice / -20dB music / -14 LUFS mix, 1920x1080 30fps H.264 ~12Mbps).

---

## Opening card

"Quiet Grace Mornings" / "Prayer for Motivation" — same style as video 01, background from `sunrise_sunset_sky`.

## Closing card

"Peace to you today." — same style as video 01.

---

## After render — YouTube publishing spec

- **Title:** `Morning Prayer for Motivation and Purpose | Start Your Day With Renewed Strength 🙏`
- **Description first line:** `A gentle prayer for anyone who woke up without the drive to begin. You don't need to feel ready — just willing.`
- **Hashtags:** #MorningPrayer #Christian #Devotional #Prayer #Faith
- **Tags:** morning prayer, prayer for motivation, prayer for purpose, christian morning prayer, daily morning prayer, quiet grace, morning devotional, prayer for a new day, prayer to start your day, christian motivation, prayer for strength, prayer for clarity
- **Publish time:** early morning US EST (6-8am)

---

**Ready to build when all ⏳ items above are ✅**

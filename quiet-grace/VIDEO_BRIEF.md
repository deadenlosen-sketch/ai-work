# VIDEO_BRIEF — Video 01: Prayer for Strength When You Feel Overwhelmed

**Video number:** 01 (first on channel)
**Working title:** Prayer for Strength When You Feel Overwhelmed | Quiet Grace Mornings
**Publish target:** ASAP after render + review
**Priority:** launch the channel with this video

---

## Concept

A gentle, reverent morning prayer for the viewer who wakes up carrying weight — anxiety, exhaustion, overload. The video acknowledges the feeling honestly ("You do not have to carry it alone") and moves through confession, request for strength, prayer for loved ones, thanksgiving, and finally sends the viewer into their day with quiet courage.

The tone: **not motivational, not preachy, not clickbait**. It's a friend praying with you in the quiet before the day begins.

---

## Assets required (must exist before build starts)

Located in `videos/01-strength-when-overwhelmed/`:

- ✅ `script.md` — full prayer text (already written, ~1000 words, sits at ~9 min at ElevenLabs Speed 0.90)
- ⏳ `audio/voice.mp3` — ElevenLabs export (Sarah or Charlotte voice, Stability 65-70%, Speed 0.90, exported as single file OR 4 blocks joined seamlessly)
- ⏳ `audio/music.mp3` — one soft piano/ambient track ≥10 minutes, downloaded from pixabay.com/music, search "peaceful piano meditation"
- ✅ `broll/` — Pexels-downloaded folders, already gathered:
  - `sunrise_peaceful_morning/`
  - `misty_foggy_field/`
  - `cliff_coastal_edge/`
  - `rocky_mountains_landscape/`
  - (any others already downloaded)

---

## Storyboard plan (mapping script blocks to B-roll themes)

The script has natural blocks (separated by `---` in `script.md`). Map each block to a matching visual theme:

| Block | Script section (opening line) | Duration | B-roll theme | Emotional tone |
|---|---|---|---|---|
| 1 | "Good morning. Take a slow, deep breath..." | ~30s | `sunrise_peaceful_morning` | Soft awakening |
| 2 | "Heavenly Father, I come before You this morning..." | ~60s | `misty_foggy_field` | Acknowledgment of weight |
| 3 | "Lord, You tell us in Your Word..." | ~50s | `sunrise_peaceful_morning` (different clips) | Turning toward hope |
| 4 | "I confess to You this morning..." | ~45s | `misty_foggy_field` (returning) | Vulnerability, confession |
| 5 | "Fill me now with a strength that is not my own..." | ~55s | `rocky_mountains_landscape` | Request for strength |
| 6 | "For the tasks ahead of me today..." | ~50s | `cliff_coastal_edge` | Facing the day |
| 7 | "For the people I love, I lift them to You..." | ~55s | Soft nature — clouds, warm light | Intercession, love for others |
| 8 | "Lord, I ask You to protect me today..." | ~40s | `rocky_mountains_landscape` (different clips) | Protection, groundedness |
| 9 | "And when the day feels long, remind me to breathe..." | ~50s | `sunrise_peaceful_morning` (golden hour) | Rest in the ordinary |
| 10 | "Thank You, Lord. Thank You for being here..." | ~50s | Warm sunrise, ocean gentle waves | Gratitude |
| 11 | "So I go into this day now, held by You..." | ~30s | `cliff_coastal_edge` sunrise or open horizon | Sending forth, courage |

Total ~9 minutes. Adjust exact durations to match `voice.mp3` actual length.

---

## Visual style rules for this video

- **Every clip:** 8-15 seconds long, cross-fade in/out 0.8-1.0s
- **Ken burns motion** on all still images: 3-5% slow zoom or pan over the clip duration (not more — must feel meditative, not jittery)
- **Color grade:** all clips slightly warmed (temperature +5-10, tint neutral). Reject any clip with cold blue tones unless brief accent.
- **Never zoom into faces** — even distant hikers or silhouettes should not become the focus. Keep landscapes wide.
- **Openness** — prefer clips with visible sky, horizon, or negative space (matches the meditative pacing).

---

## Captions style for this video

- **Font:** Playfair Display (serif) OR Cormorant Garamond — both give reverent feel. Fallback: Georgia.
- **Weight:** semibold (600)
- **Color:** #FFF0B3 (warm cream-gold)
- **Text shadow:** rgba(0,0,0,0.6) 0 2px 8px (soft black glow for readability on any background)
- **Position:** lower third, centered, ~80-90px from bottom on 1080p
- **Size:** 42-48px on 1080p
- **Line length:** 2-4 words max per line, 1-2 lines max at once
- **Animation:** fade in 0.3s + subtle 5px vertical rise. Fade out 0.3s.
- **Sync:** appears exactly when the word is spoken, holds until the phrase ends (WhisperX word-level timestamps)
- **Punctuation:** clean, no period at end of each caption line. Use commas within lines if needed.

---

## Audio mix spec for this video

Create `audio/mixed.mp3` before final render:

- **Voice track:** normalize to -7dB peak, apply gentle high-pass at 80Hz (remove low rumble)
- **Music track:** normalize to -20dB peak, loop if shorter than voice, fade in first 3s, fade out last 5s
- **Sidechain ducking:** music dips to -25dB when voice is present, recovers to -20dB in voice gaps
- **Overall output:** target -14 LUFS (YouTube-friendly loudness)
- Export as MP3 320kbps or WAV 48kHz

---

## Opening card (first 3 seconds)

Before the voice starts, a title card:
- Background: soft warm sunrise (still image, no motion or very subtle)
- Text (fade in): **"Quiet Grace Mornings"** in Playfair Display, cream-gold, centered
- Below (smaller): **"Prayer for Strength"**
- Hold 2 seconds, then fade to first B-roll clip as voice begins with "Good morning..."

---

## Closing card (last 5 seconds after voice ends)

- Music continues at -20dB for 5s tail
- Text fades in: **"Peace to you today."** in same Playfair Display, cream-gold, centered on soft sunrise still
- Fade to black at 4.5s
- Final frame at 5.0s

---

## Output specs

- **File:** `output/final.mp4`
- **Resolution:** 1920x1080
- **Frame rate:** 30fps
- **Codec:** H.264, ~12 Mbps bitrate, yuv420p
- **Audio:** AAC 320kbps, 48kHz stereo
- **Duration:** matches voice.mp3 duration + 5s outro tail

---

## After render — for user (YouTube publishing)

- **YouTube title:** `Prayer for Strength When You Feel Overwhelmed | Morning Prayer to Start Your Day 🙏`
- **Description first line:** `A gentle morning prayer for anyone who wakes up carrying the weight of everything. You are not alone.`
- **Chapters:** yes (auto-generated from storyboard blocks — add to description after upload)
- **Hashtags:** #MorningPrayer #Christian #Devotional #Prayer #Faith
- **Tags (full list):** morning prayer, prayer for strength, prayer for overwhelm, christian morning prayer, daily morning prayer, quiet grace, morning devotional, prayer for anxiety, christian meditation, prayer to start your day, powerful morning prayer, prayer for peace, prayer for protection, prayer for healing, christian motivation
- **Thumbnail:** soft sunrise + folded hands silhouette + text "Prayer for STRENGTH" in cream-gold, condensed serif (design separately in Grok/Canva)
- **Pinned comment:** "If this prayer touched you, save it for the mornings when you need it most. And tell me in the comments — what are you carrying today? I'll be praying for you. 🙏"
- **Publish time:** early morning US EST (6-8am), any day of week

---

**Ready to build when all three ⏳ items above are ✅**

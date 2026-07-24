import json, math, os, random, subprocess, sys, time

PROJ = r"C:\Users\aemil ruslanovich\Desktop\QuietGrace\videos\02-motivation-and-purpose"
BROLL = os.path.join(PROJ, "broll")
FFPROBE = r"C:\Users\aemil ruslanovich\ffmpeg\ffmpeg-master-latest-win64-gpl\bin\ffprobe.exe"

random.seed(42)

VOICE_DUR = 257.862857
INTRO = 3.0
OUTRO = 5.0
XFADE = 0.8

# 11 blocks: (script text, nominal_dur, folder, n_clips) -- durations scaled from brief (sum 520s -> VOICE_DUR)
BLOCKS_RAW = [
    ("Good morning. Take a slow breath in with me, and let it out. Some mornings you wake up ready. And some mornings, you wake up and the will to move just isn't there yet. If today is one of those mornings, I am glad you are here.", 30, "sunrise_sunset_sky", 1),
    ("Heavenly Father, I come to You this morning in the fog. Not the fog outside my window, but the one inside me. The fog that makes today's tasks feel bigger than they are. The fog that makes me forget why any of this matters. I know what I am supposed to do today, Lord, but I confess I do not always know why I should want to do it. You see the difference between someone who is lazy and someone who is simply tired in a place words cannot reach. I am not asking You to make me busier. I am asking You to help me remember what I am moving toward. Lift the fog, Lord. Not all at once, just enough for me to see the next step.", 55, "foggy_field_morning", 2),
    ("You tell us in Your Word that Your mercies are new every morning. Not recycled. Not leftover from yesterday. New. So this morning, I will not borrow yesterday's tiredness and call it today's truth. Whatever momentum I lost, whatever plans stalled, whatever version of myself I was disappointed in last week, I release it here, in this quiet, and I ask You to meet me with something new. Not new circumstances necessarily. A new fire. A new reason. A new willingness to begin again.", 50, "sunrise_sunset_sky", 2),
    ("I confess that I have often looked for motivation in the wrong places. I have looked for it in comparison, and it left me emptier. I have looked for it in pressure, and it left me exhausted. I have looked for it in the applause of others, and it never lasted past the moment it was given. Forgive me for chasing a kind of drive that burns fast and leaves ash behind. Teach me instead the quieter kind, the kind that comes from knowing whose I am and what I was made for.", 50, "misty_forest_path", 2),
    ("Fill me now with a sense of purpose that does not depend on how I feel when I wake up. Let me move today not because I feel inspired every hour, but because I trust that the small, faithful things matter to You even when they feel invisible to me. Give me strength for the ordinary tasks. The ones nobody claps for. The email. The dish in the sink. The conversation I have been avoiding. The work that will not be finished today but still deserves my honest effort. Let those small things become, in Your hands, something that was never wasted.", 55, "rocky_cliffs", 2),
    ("For the goals I am carrying, Lord, give me clarity. Show me which ones are truly from You, and which ones I only picked up because I was afraid of being left behind. Help me hold my plans loosely enough to let You reshape them, and tightly enough to actually show up for them today. When I want to quit halfway through something You asked me to start, remind me gently that endurance is also a form of faith.", 50, "foggy_field_morning", 2),
    ("For the people I love who are also searching for their reason to keep going this morning, I lift them to You. The ones who feel behind in life. The ones comparing their middle chapter to someone else's highlight. The ones who are tired of starting over and wondering if it is even worth it this time. Meet them exactly where they are, Lord. Whisper to them what You are whispering to me, that a new beginning does not require perfect conditions. It only requires You.", 55, "sunrise_sunset_sky", 2),
    ("Protect my mind today from the lie that says I am behind, that says everyone else has it figured out, that says my pace is a failure. Protect my motivation from becoming another burden I carry alone. Let it stay rooted in You, not in fear, not in comparison, not in the need to prove anything to anyone. Draw my eyes back to You every time they drift toward someone else's race.", 45, "rocky_cliffs", 2),
    ("And when the middle of the day comes and the morning's resolve has quietly faded, remind me. Remind me that purpose is not a feeling I chase, but a direction I keep choosing, one small step at a time. Remind me that showing up tired still counts. Remind me that faithfulness in the fog is still faithfulness. Remind me that You are not waiting for me to feel ready. You are only asking me to take the next step, trusting You with the ones I cannot yet see.", 50, "fog_mountains_sunrise", 2),
    ("Thank You, Lord. Thank You for a fresh morning and a fresh reason to begin. Thank You for the strength that is not loud but steady. Thank You for caring about my ordinary Tuesday as much as my biggest moments. Thank You that my worth was never tied to my productivity, even on the days I forget that and try to earn what You already gave me freely.", 50, "misty_coastline", 2),
    ("So I go into this day now, not fully certain, but willing. Not without fog, but not lost in it either. Carried by You, one step, one small faithful thing at a time. In Jesus' name. Amen.", 30, "rocky_cliffs", 1),
]

orig_sum = sum(b[1] for b in BLOCKS_RAW)
scale = VOICE_DUR / orig_sum

blocks = []
cum = 0.0
for i, (text, dur, folder, n) in enumerate(BLOCKS_RAW):
    scaled = dur * scale
    if i == len(BLOCKS_RAW) - 1:
        scaled = VOICE_DUR - cum  # absorb rounding on the last block
    blocks.append({
        "idx": i + 1, "text": text, "start": cum, "dur": scaled, "end": cum + scaled,
        "folder": folder, "n_clips": n,
    })
    cum += scaled

print("=== Block timing (relative to voice start) ===")
for b in blocks:
    print(f"Block {b['idx']:2d}: {b['start']:7.2f} - {b['end']:7.2f}  ({b['dur']:6.2f}s)  folder={b['folder']}")

def probe_duration(path):
    last_err = None
    for attempt in range(10):
        try:
            out = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration",
                                   "-of", "default=noprint_wrappers=1:nokey=1", path],
                                  capture_output=True, text=True)
            val = out.stdout.strip()
            if val:
                return float(val)
            last_err = f"returncode {out.returncode}"
        except OSError as e:
            last_err = str(e)
        print(f"!!! ffprobe attempt {attempt+1} failed on: {path} ({last_err}), retrying...")
        time.sleep(0.5)
    raise RuntimeError(f"ffprobe kept failing on {path}: {last_err}")

# Build clip list: for each block, pick n_clips video files from broll/<folder>/videos/
used_per_folder = {}
clip_plan = []
for b in blocks:
    folder_dir = os.path.join(BROLL, b["folder"], "videos")
    files = sorted(f for f in os.listdir(folder_dir) if f.lower().endswith(".mp4"))
    used = used_per_folder.setdefault(b["folder"], set())
    available = [f for f in files if f not in used]
    if len(available) < b["n_clips"]:
        available = files  # allow reuse if we run out
    chosen = random.sample(available, b["n_clips"])
    for f in chosen:
        used.add(f)
    raw_dur = b["dur"] / b["n_clips"] + XFADE
    for f in chosen:
        full_path = os.path.join(folder_dir, f)
        src_dur = probe_duration(full_path)
        take = min(raw_dur, max(src_dur - 0.2, 4.0))
        clip_plan.append({
            "block": b["idx"], "file": full_path, "take": take, "src_dur": src_dur,
        })

target_total = VOICE_DUR + (len(clip_plan) - 1) * XFADE
total_raw = sum(c["take"] for c in clip_plan)
print(f"\nTotal clips planned: {len(clip_plan)}")
print(f"Sum of raw clip durations before rebalance: {total_raw:.2f}s (target {target_total:.2f}s)")

# Rebalance: some source clips were shorter than requested, redistribute the shortfall
# onto clips that still have spare source duration (headroom), capped at a generous max.
MAX_TAKE = 17.0
shortfall = target_total - total_raw
for _ in range(20):
    if shortfall <= 0.05:
        break
    candidates = [c for c in clip_plan if (c["src_dur"] - 0.2 - c["take"]) > 0.05 and c["take"] < MAX_TAKE]
    if not candidates:
        break
    share = shortfall / len(candidates)
    for c in candidates:
        headroom = min(c["src_dur"] - 0.2 - c["take"], MAX_TAKE - c["take"])
        add = min(headroom, share)
        c["take"] += add
        shortfall -= add

total_raw = sum(c["take"] for c in clip_plan)
print(f"Sum of raw clip durations after rebalance:  {total_raw:.2f}s (target {target_total:.2f}s, remaining shortfall {target_total-total_raw:.2f}s)")

with open(os.path.join(PROJ, "clip_plan.json"), "w", encoding="utf-8") as f:
    json.dump({"blocks": blocks, "clips": clip_plan}, f, indent=2)

print("\nWrote clip_plan.json")

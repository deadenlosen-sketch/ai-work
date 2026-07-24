import json, math, os, random, subprocess, sys, time

PROJ = r"C:\Users\deadenlosen\Desktop\QuietGrace\videos\01-strength-when-overwhelmed"
BROLL = os.path.join(PROJ, "broll")
FFPROBE = r"C:\Users\deadenlosen\ffmpeg\ffmpeg-8.1.2-essentials_build\bin\ffprobe.exe"

random.seed(42)

VOICE_DUR = 462.423265
INTRO = 3.0
OUTRO = 5.0
XFADE = 0.8

# 11 blocks: (script text, folder, n_clips) -- durations scaled from brief (sum 515s -> VOICE_DUR)
BLOCKS_RAW = [
    ("Good morning. Take a slow, deep breath with me. In and out. Whatever brought you here today, whatever weight you carry into this moment, I want you to know something. You do not have to carry it alone.", 30, "sunrise_sunset_sky", 2),
    ("Heavenly Father, I come before You this morning with a heart that feels heavy. Life has asked so much of me lately. There are days when the weight of everything feels like too much to hold. When the problems multiply faster than I can solve them. When my shoulders feel bruised from carrying what was never mine to carry alone. You see me, Lord. You know the tiredness that rest cannot fix. You know the anxious thoughts that circle at three in the morning. You know the moments when I smile through my day while something inside me is quietly breaking. I lay it all down before You now. Every worry. Every fear. Every task I could not finish. Every conversation that keeps replaying in my mind. Every unspoken burden I have been too proud to name. I place it all at Your feet.", 60, "foggy_field_morning", 4),
    ("Lord, You tell us in Your Word, come to Me, all you who are weary and burdened, and I will give you rest. I come to You now. Not because I have figured everything out. Not because I have the strength to face today. I come because I have nothing left, and I remember that this is exactly where Your grace begins. You do not ask for my perfection. You do not ask for my strength. You ask only for my willingness to be held. So hold me now, Father. Hold me the way a mother holds a child who has cried themselves out. Hold me in the quiet. Hold me in the wondering. Hold me in this small moment before the day begins its demands.", 50, "sunrise_sunset_sky", 4),
    ("I confess to You this morning that I have tried to be strong on my own. I have tried to plan my way out of what I could not see. I have tried to think my way through what only prayer could carry. I have believed the lie that asking for help was weakness, when all along You were waiting for me to come home to Your rest. Forgive me for the times I forgot that You were already there. Forgive me for pushing through when You were asking me to pause. Forgive me for measuring my worth in what I could produce, when You have already declared me beloved without needing to earn a single breath.", 45, "foggy_field_morning", 3),
    ("Fill me now with a strength that is not my own. Not the strength of clenched teeth. Not the strength of pretending I am fine. Give me the deeper strength, the quiet kind. The strength that trusts. The strength that waits. The strength that says, I do not know what today will bring, but I know Who walks with me through it. Let Your peace settle into every place where anxiety has made a home. Let Your presence soften every muscle that has been tight for too long. Let Your love reach the tender places inside me that I have tried so hard to protect.", 55, "rocky_cliffs", 4),
    ("For the tasks ahead of me today, give me Your wisdom. When I do not know what to say, put Your words in my mouth. When I do not know what step to take, let Your peace be the signal that guides me. When something feels too heavy to lift, remind me that I was never asked to lift it alone. Help me to move through this day with steady hands and a still heart. Help me to trust the timing of things I cannot control. Help me to remember that being present is enough. Being kind is enough. Being here is enough.", 50, "misty_coastline", 4),
    ("For the people I love, I lift them to You now. The ones who are struggling this morning in ways they may never say out loud. The ones who are hurting. The ones who are lonely. The ones who are pretending everything is fine while carrying invisible mountains. Meet them where they are. Send them the strength they need. Surround them with a peace that does not require them to earn it. And if there is someone I need to reach out to today, someone who needs to hear my voice, someone who has been on my heart, make me brave enough to make the call. Make me soft enough to listen well.", 55, "sunrise_sunset_sky", 4),
    ("Lord, I ask You to protect me today. Protect my mind from thoughts that would pull me under. Protect my heart from the words of others when those words are careless. Protect my energy from being poured into places that will only drain me. Draw me close to what is holy. Draw me close to what is true. Draw me close to what will nourish the parts of me that this world has been asking too much of.", 40, "rocky_cliffs", 3),
    ("And when the day feels long, remind me to breathe. Remind me that this hour will pass, and the next, and the next. Remind me that You are just as present in the ordinary minutes as You are in the mountaintop moments. Remind me that even now, in this quiet, You are already writing a story I cannot yet see. A story of endurance. A story of hope. A story where the very weight I feel this morning becomes the ground my strength is built upon.", 50, "sunrise_sunset_sky", 4),
    ("Thank You, Lord. Thank You for being here. Thank You for a new day, even when it comes with new challenges. Thank You for the breath in my lungs, for the light in my window, for the small mercies I so often overlook. Thank You that I do not have to be strong today. I only have to be Yours.", 50, "misty_coastline", 4),
    ("So I go into this day now, held by You. Loved by You. Carried by You. And whatever comes, I will not face it alone. In Jesus' name. Amen.", 30, "rocky_cliffs", 2),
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

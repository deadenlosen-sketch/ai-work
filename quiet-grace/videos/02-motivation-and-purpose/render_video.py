import json, os, re, subprocess

PROJ = r"C:\Users\aemil ruslanovich\Desktop\QuietGrace\videos\02-motivation-and-purpose"
FFMPEG = r"C:\Users\aemil ruslanovich\ffmpeg\ffmpeg-master-latest-win64-gpl\bin\ffmpeg.exe"

with open(os.path.join(PROJ, "clip_plan.json"), encoding="utf-8") as f:
    plan = json.load(f)

blocks = plan["blocks"]
clips = plan["clips"]

INTRO = 3.0
OUTRO = 5.0
XFADE = 0.8
W, H = 1920, 1080
FPS = 30

# ---------- 1. Captions (.ass) ----------
def chunk_words(text, size=3):
    words = text.split()
    return [" ".join(words[i:i+size]) for i in range(0, len(words), size)]

def ass_escape(s):
    return s.replace("\\", "\\\\").replace("{", "(").replace("}", ")")

def fmt_ts(t):
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return f"{h:d}:{m:02d}:{s:05.2f}"

ass_header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,Georgia,56,&H00B3F0FF,&H00B3F0FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,2,2,2,80,80,90,1
Style: Card,Georgia,88,&H00B3F0FF,&H00B3F0FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,2,3,5,80,80,80,1
Style: CardSub,Georgia,48,&H00B3F0FF,&H00B3F0FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,1,2,5,80,80,80,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

lines = [ass_header]

for b in blocks:
    groups = chunk_words(b["text"], 3)
    n = len(groups)
    dur_each = b["dur"] / n
    for i, g in enumerate(groups):
        start = INTRO + b["start"] + i * dur_each
        end = INTRO + b["start"] + (i + 1) * dur_each
        text = ass_escape(g)
        lines.append(
            f"Dialogue: 0,{fmt_ts(start)},{fmt_ts(end)},Caption,,0,0,0,,{{\\fad(250,150)}}{text}\n"
        )

# Opening card (0 - INTRO)
lines.append(
    f"Dialogue: 1,{fmt_ts(0)},{fmt_ts(INTRO)},Card,,0,0,0,,{{\\fad(400,300)\\pos(960,470)}}Quiet Grace Mornings\n"
)
lines.append(
    f"Dialogue: 1,{fmt_ts(0.3)},{fmt_ts(INTRO)},CardSub,,0,0,0,,{{\\fad(400,300)\\pos(960,600)}}Prayer for Motivation\n"
)

# Closing card (after voice ends: INTRO+VOICE_DUR .. end)
close_start = INTRO + blocks[-1]["end"]
total_dur = close_start + OUTRO
lines.append(
    f"Dialogue: 1,{fmt_ts(close_start + 0.3)},{fmt_ts(total_dur)},Card,,0,0,0,,{{\\fad(500,400)\\pos(960,540)}}Peace to you today.\n"
)

with open(os.path.join(PROJ, "captions.ass"), "w", encoding="utf-8") as f:
    f.writelines(lines)

print(f"Wrote captions.ass ({len(lines)-1} events)")
print(f"Total video duration target: {total_dur:.3f}s")

# ---------- 2. Build filter_complex_script ----------
filter_lines = []
labels = []
for idx, c in enumerate(clips):
    lbl = f"c{idx}"
    labels.append(lbl)
    filter_lines.append(
        f"[{idx}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
        f"setsar=1,fps={FPS},eq=gamma_r=1.05:gamma_b=0.95:saturation=1.05,"
        f"trim=0:{c['take']:.3f},setpts=PTS-STARTPTS[{lbl}]"
    )

# chain xfade across all broll clips
running_label = labels[0]
running_dur = clips[0]["take"]
for i in range(1, len(labels)):
    next_label = labels[i]
    out_label = f"x{i}"
    offset = running_dur - XFADE
    filter_lines.append(
        f"[{running_label}][{next_label}]xfade=transition=fade:duration={XFADE}:offset={offset:.3f}[{out_label}]"
    )
    running_dur = running_dur + clips[i]["take"] - XFADE
    running_label = out_label

filter_lines.append(f"[{running_label}]fade=t=in:st=0:d=0.5,fade=t=out:st={running_dur-0.5:.3f}:d=0.5[brollf]")
broll_label = "brollf"
broll_dur = running_dur
print(f"broll_dur computed: {broll_dur:.3f}s (target {blocks[-1]['end']:.3f}s)")

n_inputs = len(clips)
mixed_input_idx = n_inputs  # audio input index

filter_lines.append(
    f"color=c=0x2a1c10:s={W}x{H}:d={INTRO}:r={FPS},fade=t=out:st={INTRO-0.5:.3f}:d=0.5[openbg]"
)
filter_lines.append(
    f"color=c=0x2a1c10:s={W}x{H}:d={OUTRO}:r={FPS},fade=t=in:st=0:d=0.5[closebg]"
)

# Plain concat (no shortening) so total duration matches the fixed audio timeline exactly.
filter_lines.append(
    f"[openbg][{broll_label}][closebg]concat=n=3:v=1:a=0[precap]"
)
final_dur = INTRO + broll_dur + OUTRO
print(f"final_dur computed: {final_dur:.3f}s (target {total_dur:.3f}s)")

filter_lines.append(
    f"[precap]ass={os.path.join(PROJ, 'captions.ass').replace(chr(92), '/').replace(':', '\\\\:')}[vout]"
)

with open(os.path.join(PROJ, "filter_complex.txt"), "w", encoding="utf-8") as f:
    f.write(";\n".join(filter_lines))

print("Wrote filter_complex.txt")

# ---------- 3. Build ffmpeg command ----------
cmd = [FFMPEG, "-y"]
for c in clips:
    cmd += ["-i", c["file"]]
cmd += ["-i", os.path.join(PROJ, "audio", "mixed.mp3")]
with open(os.path.join(PROJ, "filter_complex.txt"), encoding="utf-8") as f:
    filter_complex_str = f.read()

cmd += [
    "-filter_complex", filter_complex_str,
    "-map", "[vout]", "-map", f"{mixed_input_idx}:a",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-b:v", "12M", "-r", str(FPS),
    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2",
    "-t", f"{total_dur:.3f}",
    os.path.join(PROJ, "output", "final.mp4"),
]

with open(os.path.join(PROJ, "render_cmd.json"), "w", encoding="utf-8") as f:
    json.dump(cmd, f, indent=2)

print("Wrote render_cmd.json")
print(f"\nTotal inputs: {n_inputs} clips + 1 audio")

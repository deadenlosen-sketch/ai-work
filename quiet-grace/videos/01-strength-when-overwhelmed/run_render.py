import json, os, subprocess, sys

PROJ = r"C:\Users\deadenlosen\Desktop\QuietGrace\videos\01-strength-when-overwhelmed"

with open(os.path.join(PROJ, "render_cmd.json"), encoding="utf-8") as f:
    cmd = json.load(f)

log_path = os.path.join(PROJ, "render.log")
with open(log_path, "w", encoding="utf-8") as logf:
    proc = subprocess.run(cmd, stdout=logf, stderr=subprocess.STDOUT)

print(f"ffmpeg exit code: {proc.returncode}")

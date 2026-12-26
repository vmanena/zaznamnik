"""Synchronize the two archived videos and preview images to the public site."""
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "propagace" / "video"
DEST = ROOT / "public" / "propagace"
DEST.mkdir(parents=True, exist_ok=True)

for name, poster, width in [
    ("Zaznamnik-jak-nahrat-prednasku-s-hudbou.mp4", "nahled-sirka.jpg", 960),
    ("Zaznamnik-jak-nahrat-prednasku-Shorts-s-hudbou.mp4", "nahled-vyska.jpg", 540),
]:
    shutil.copyfile(SOURCE / name, DEST / name)
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-ss", "25", "-i", str(SOURCE / name),
        "-frames:v", "1", "-vf", f"scale={width}:-2", "-q:v", "3",
        str(DEST / poster),
    ], check=True)
    print(DEST / name)

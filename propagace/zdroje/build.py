"""Generate both promotional videos with the archived soundtrack.

Usage: python zdroje/build.py [output directory]
"""
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT.parent / "build"
OUT.mkdir(parents=True, exist_ok=True)
subprocess.run([sys.executable, str(ROOT / "maket.py")], check=True)

with tempfile.TemporaryDirectory() as work:
    for script, name in [
        ("paint.py", "Zaznamnik-jak-nahrat-prednasku"),
        ("vertical.py", "Zaznamnik-jak-nahrat-prednasku-Shorts"),
    ]:
        silent = Path(work) / (name + ".mp4")
        subprocess.run([sys.executable, str(ROOT / script), str(silent)], check=True)
        result = OUT / (name + "-s-hudbou.mp4")
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-i", str(silent),
            "-i", str(ROOT / "hudba.m4a"), "-map", "0:v:0", "-map", "1:a:0",
            "-c", "copy", "-movflags", "+faststart", str(result),
        ], check=True)
        print(result)

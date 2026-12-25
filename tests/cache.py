"""Check the net change since the preceding push or pull request base."""
import os
import re
import subprocess
from pathlib import Path


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def version(source):
    match = re.search(r"""^const key\s*=\s*['"]zaznamnik-v(\d+)['"]""", source, re.M)
    if not match:
        raise SystemExit("V public/sw.js chybí klíč zaznamnik-vN.")
    return int(match[1])


current = version(Path("public/sw.js").read_text())
base = os.environ.get("BASE", "")
if not base or base == "0" * 40:
    base = "HEAD^" if len(git("rev-list", "--parents", "-1", "HEAD").split()) > 1 else ""
if base:
    changed = git("diff", "--name-only", base, "--", "public")
    if changed and git("ls-tree", "--name-only", base, "public/sw.js"):
        previous = version(git("show", base + ":public/sw.js"))
        if current <= previous:
            raise SystemExit(f"Změny webu vyžadují zvýšení verze v public/sw.js nad v{previous}.\n{changed}")
print(f"Mezipaměť v{current} je v pořádku.")

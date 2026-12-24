#!/usr/bin/env python3
"""Assemble the static site into _site/."""
import json
import shutil
from pathlib import Path

WEB = Path(__file__).resolve().parent
ROOT = WEB.parent
SITE = ROOT / "_site"

shutil.rmtree(SITE, ignore_errors=True)
SITE.mkdir()
files = sorted([*ROOT.glob("glyphlib/*.py"), *ROOT.glob("fonts/*.txt"),
                *ROOT.glob("styles/*.json"), ROOT / "colors.json", ROOT / "icons.txt"])
names = [f.relative_to(ROOT).as_posix() for f in files]
for source, name in zip(files, names):
    (SITE / name).parent.mkdir(exist_ok=True)
    shutil.copy(source, SITE / name)
for name in ("index.html", "style.css", "i18n.js", "app.js", "bridge.py"):
    shutil.copy(WEB / name, SITE / name)
(SITE / "manifest.json").write_text(json.dumps(names + ["bridge.py"]))

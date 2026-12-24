#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 OpenLF2 contributors
"""Checks that every picture and sound the configs and helpers name is there and has the size they say."""
import json
import re
import sys
from pathlib import Path

from PIL import Image

PACK = Path(__file__).resolve().parents[3] / "mods/multiverse-pack"
problems, checked = [], 0
for script in sorted([*PACK.glob("fighters/*.lua"), *PACK.glob("lib/*.lua")]):
    text = re.sub(r"--.*", "", script.read_text(encoding="utf-8"))
    for name, w, h, rows in re.findall(r'file = "([\w-]+)", w = (\d+), h = (\d+),(?: columns = 1,)? rows = (\d+)', text):
        path, checked = PACK / "assets" / f"{name}.bmp", checked + 1
        if not path.is_file():
            problems.append(f"{script.name}: assets/{name}.bmp is missing")
        elif (size := Image.open(path).size) != (int(w) + 1, (int(h) + 1) * int(rows)):
            problems.append(f"{script.name}: {name}.bmp is {size}, not {w} x {h} with {rows} rows")
    for name in re.findall(r'sound = "([\w-]+)"', text):
        checked += 1
        if not (PACK / "assets" / f"{name}.wav").is_file():
            problems.append(f"{script.name}: assets/{name}.wav is missing")
for script in sorted(PACK.glob("fighters/*.lua")):
    name, giant = script.stem, 'size = "giant"' in script.read_text(encoding="utf-8")
    layout = PACK / "layouts" / f"{name}.json"
    columns, rows = (4, 4) if not layout.is_file() else map(json.loads(layout.read_text(encoding="utf-8")).get, ("columns", "rows"))
    for ending, size in (("", (columns * 120, rows * 120)), ("-face", (120, 120)), ("-small", (40, 45))):
        path, checked = PACK / "assets" / f"{name}{ending}.bmp", checked + 1
        if not path.is_file() or Image.open(path).size != size:
            problems.append(f"assets/{path.name} is missing or not {size}")
    if (sheet := PACK / "assets" / f"{name}.bmp").is_file():
        picture = Image.open(sheet).convert("RGB")
        for cell in range(columns * rows):
            left, top = cell % columns * 120, cell // columns * 120
            if not picture.crop((left, top, left + 119, top + 119)).getbbox():
                problems.append(f"{name}: cell {cell} is empty")
print("\n".join(problems) or f"{checked} pictures and sounds are in order")
sys.exit(bool(problems))

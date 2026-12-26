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
    if re.search(r'^\s*art = "', script.read_text(encoding="utf-8"), re.M):  # a helper with another fighter's pictures
        continue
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
# Another form of a fighter, such as titan-shifter-giant, with a layout of its own.
for layout in sorted((PACK / "layouts").glob("*.json")):
    if (PACK / "fighters" / f"{layout.stem}.lua").is_file():
        continue
    form, checked = json.loads(layout.read_text(encoding="utf-8")), checked + 1
    (across, down), columns, rows = form["cell"], form["columns"], form["rows"]
    path = PACK / "assets" / f"{layout.stem}.bmp"
    if not path.is_file() or Image.open(path).size != (columns * across, rows * down):
        problems.append(f"assets/{path.name} is missing or not {columns} x {rows} cells of {across} x {down}")
        continue
    picture = Image.open(path).convert("RGB")
    for cell in range(columns * rows):
        left, top = cell % columns * across, cell // columns * down
        if not picture.crop((left, top, left + across - 1, top + down - 1)).getbbox():
            problems.append(f"{layout.stem}: cell {cell} is empty")
# The fighters with data files of their own: every sheet has the size its file(...) line says, none of
# the cells his layout names is empty.
for folder in sorted((PACK / "crafted").iterdir()):
    layout = json.loads((folder / "sprites_layout.json").read_text(encoding="utf-8"))
    for text in sorted(folder.glob("data/*.txt")):
        for name, w, h, columns, rows in re.findall(r"file\S*\s+\S+/([\w-]+\.bmp)\s+w: (\d+)\s+h: (\d+)\s+row: (\d+)\s+col: (\d+)",
                                                    text.read_text(encoding="utf-8")):
            path, checked = folder / "assets" / name, checked + 1
            w, h, columns, rows = int(w), int(h), int(columns), int(rows)
            if not path.is_file() or Image.open(path).size != ((w + 1) * columns, (h + 1) * rows):
                problems.append(f"{folder.name}: {name} is missing or not {columns} x {rows} cells of {w} x {h}")
            elif name == "fighter.bmp":
                if layout.get("cell", [80, 80]) != [w + 1, h + 1] or (layout["columns"], layout["rows"]) != (columns, rows):
                    problems.append(f"{folder.name}: sprites_layout.json has other cells than {text.name}")
                picture = Image.open(path).convert("RGB")
                for cell in (cell for group in layout["groups"] for cell in group["cells"]):
                    left, top = cell % columns * (w + 1), cell // columns * (h + 1)
                    if not picture.crop((left, top, left + w, top + h)).getbbox():
                        problems.append(f"{folder.name}: cell {cell} is empty")
    for name, size in (("portrait.bmp", (120, 120)), ("small.bmp", (40, 45))):
        checked += 1
        if not (folder / "assets" / name).is_file() or Image.open(folder / "assets" / name).size != size:
            problems.append(f"{folder.name}: {name} is missing or not {size}")
# The small pictures stand on the blue of the menu panels, as the original fighters' do; the game draws the background too.
for path in sorted([*(PACK / "assets").glob("*-small.bmp"), *(PACK / "crafted").glob("*/assets/small.bmp")]):
    picture = Image.open(path).convert("RGB")
    if {picture.getpixel(at) for at in ((0, 0), (39, 0), (0, 44), (39, 44))} != {(50, 77, 154)}:
        problems.append(f"{path.relative_to(PACK)} is not on the menus' blue; run tools/multiverse-pack/small_pictures.py")
print("\n".join(problems) or f"{checked} pictures and sounds are in order")
sys.exit(bool(problems))

#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 OpenLF2 contributors
"""Turns a folder of green-screen PNG strips into a fighter sheet. Needs Pillow and numpy.

For a mod (reads its sprites_layout.json, keeps the present picture of every cell you have no strip for):

    python3 tools/pack_sprites.py my-strips --mod mods/arc-striker

For anything else (all sprites one after the other, in file-name order):

    python3 tools/pack_sprites.py my-strips --out packed

A strip is a PNG with one or more sprites on #00FF00, all facing right, side by side with green between them. Its
name says where it goes: "walk.png" fills the cells the layout calls "walk", "cell_40.png" or "cells_40-41.png" the
cells with those numbers. When sprites touch, put their number in the name: "walk@4.png" is cut into 4 equal parts.
A picture called "portrait.png" becomes the two portraits of a mod.

Cells are 80 x 80 pixels unless the layout says otherwise ("cell": [100, 100]) or, without a mod, --cell does.
"""
import argparse
import json
import re
import statistics
import sys
from pathlib import Path

try:
    import numpy as np
    from PIL import Image, ImageDraw
except ImportError:
    sys.exit("pack_sprites.py needs Pillow and numpy:  python3 -m pip install Pillow numpy")

GRID = (80, 80)           # width and height of a cell; its last column and row stay empty, the game skips them
HEIGHT = 52               # of the standing fighter
DARKEST = 16              # pure black is transparent in the game, so nothing may be darker than this
notes = []


def note(text):
    notes.append(text)
    print("  note:", text)


# ---- Green screen ----------------------------------------------------------------------------------------------

def grown(mask):
    """The mask and its direct neighbours."""
    out = mask.copy()
    out[1:] |= mask[:-1]
    out[:-1] |= mask[1:]
    out[:, 1:] |= mask[:, :-1]
    out[:, :-1] |= mask[:, 1:]
    return out


def remove_green(image, tolerance, edge):
    """RGBA floats (0-1, colour not multiplied by alpha) without the green screen and its spill."""
    pixels = np.asarray(image.convert("RGBA")).astype(np.float32) / 255
    color, alpha = pixels[..., :3].copy(), pixels[..., 3].copy()
    # How much green screen is in a pixel: 1 on the screen, 0 or less on any colour that is not mainly green.
    excess = color[..., 1] - np.maximum(color[..., 0], color[..., 2])
    screen = (excess >= 1 - tolerance) & (alpha > 0)
    if not screen.any():
        return np.dstack([color, alpha]), bool((alpha < 0.5).any())
    # Only pixels next to the screen can be a mix with it. Green parts further inside belong to the sprite.
    limit = edge if edge is not None else max(2, round(max(image.size[1], 64) / 100))
    zone = screen.copy()
    for step in range(limit):
        zone |= grown(zone) & (excess > 0.04)
    mix = zone & ~screen
    share = np.clip(1 - excess[mix], 0.02, 1)         # what is left of the sprite in a mixed pixel ...
    clean = color[mix]
    clean[:, 1] -= 1 - share                          # ... and its colour once the green is taken out
    clean = np.clip(clean / share[:, None], 0, 1)
    clean[:, 1] = np.minimum(clean[:, 1], np.maximum(clean[:, 0], clean[:, 2]))
    color[mix] = clean
    alpha[mix] *= share
    color[screen], alpha[screen] = 0, 0
    return np.dstack([color, alpha]), True


# ---- Finding the sprites ---------------------------------------------------------------------------------------

def runs(filled, gap):
    """[start, end) of every stretch of True; stretches closer than `gap` count as one."""
    edges = np.flatnonzero(np.diff(np.concatenate([[False], filled, [False]]).astype(np.int8)))
    found = []
    for start, end in edges.reshape(-1, 2).tolist():
        if found and start - found[-1][1] < gap:
            found[-1][1] = end
        else:
            found.append([start, end])
    return found


def trim(sprite):
    solid = sprite[..., 3] >= 0.5
    if not solid.any():
        return None
    rows, columns = np.flatnonzero(solid.any(axis=1)), np.flatnonzero(solid.any(axis=0))
    return sprite[rows[0]:rows[-1] + 1, columns[0]:columns[-1] + 1]


def cut(pixels, count, gap, name):
    """The sprites of a strip, left to right (and top to bottom if it has several rows)."""
    if count:
        borders = [round(pixels.shape[1] * part / count) for part in range(count + 1)]
        parts = [trim(pixels[:, a:b]) for a, b in zip(borders, borders[1:])]
        if any(part is None for part in parts):
            note(f"{name}: {sum(part is None for part in parts)} of its {count} parts are empty")
        return [part for part in parts if part is not None]
    solid = pixels[..., 3] >= 0.5
    bands = runs(solid.any(axis=1), gap)
    while len(bands) > 1:                             # a loose hat or spark is not a row: join it to the nearest one
        heights = [b - a for a, b in bands]
        index = heights.index(min(heights))
        if heights[index] >= max(heights) * 0.5:
            break
        near = min((i for i in (index - 1, index + 1) if 0 <= i < len(bands)),
                   key=lambda i: max(bands[i][0] - bands[index][1], bands[index][0] - bands[i][1]))
        low, high = min(index, near), max(index, near)
        bands[low:high + 1] = [[bands[low][0], bands[high][1]]]
    sprites = []
    for top, bottom in bands:
        row = pixels[top:bottom]
        filled = row[..., 3] >= 0.5
        parts = [[a, b, int(filled[:, a:b].sum())] for a, b in runs(filled.any(axis=0), gap)]
        largest = max(part[2] for part in parts)
        parts = [part for part in parts if part[2] >= largest * 0.004]              # dirt
        while len(parts) > 1:                                                       # loose bits: join the nearest
            index = min(range(len(parts)), key=lambda i: parts[i][2])
            if parts[index][2] >= largest * 0.12:
                break
            a, b, area = parts[index]
            near = min((i for i in (index - 1, index + 1) if 0 <= i < len(parts)),
                       key=lambda i: max(parts[i][0] - b, a - parts[i][1]))
            low, high = min(index, near), max(index, near)
            parts[low:high + 1] = [[parts[low][0], parts[high][1], parts[low][2] + parts[high][2]]]
        widths = [b - a for a, b, _ in parts]
        if len(parts) > 1 and max(widths) > 1.9 * statistics.median(widths):
            note(f"{name}: one sprite is very wide; if two of them touch, name the file {Path(name).stem}@N.png")
        sprites += [trim(row[:, a:b]) for a, b, _ in parts]
    return [sprite for sprite in sprites if sprite is not None]


# ---- Into a cell -----------------------------------------------------------------------------------------------

def resized(sprite, scale, resample):
    size = max(1, round(sprite.shape[1] * scale)), max(1, round(sprite.shape[0] * scale))
    if resample == "auto":
        resample = "nearest" if scale >= 1 else "smooth"
    if resample == "nearest":
        method = Image.Resampling.NEAREST
    else:
        method = Image.Resampling.BOX if scale < 0.5 else Image.Resampling.LANCZOS
    alpha = sprite[..., 3]
    planes = [sprite[..., channel] * alpha for channel in range(3)] + [alpha]
    planes = [np.asarray(Image.fromarray(plane.astype(np.float32), "F").resize(size, method)) for plane in planes]
    alpha = np.clip(planes[3], 0, 1)
    color = np.dstack(planes[:3]) / np.maximum(alpha, 1e-3)[..., None]
    return np.dstack([np.clip(color, 0, 1), alpha])


def center_of(solid, anchor):
    """The column that goes to the middle of the cell."""
    if anchor == "feet":                              # the middle of what touches the ground
        solid = solid[-max(2, round(solid.shape[0] * 0.08)):]
        columns = np.flatnonzero(solid.any(axis=0))
        return (columns[0] + columns[-1]) / 2
    return float((solid.sum(axis=0) * np.arange(solid.shape[1])).sum() / solid.sum())


def into_cell(sprite, scale, anchor, lift, resample, name, cell_size, center):
    """One RGB cell without its empty edge; pure black is transparent."""
    across, down = cell_size
    room = min(across / sprite.shape[1], (down - lift) / sprite.shape[0])
    if scale > room:
        note(f"{name}: {round(sprite.shape[1] * scale)} x {round(sprite.shape[0] * scale)} is too big for a cell; "
             f"made {100 - round(room / scale * 100)}% smaller")
        scale = room
    small = trim(resized(sprite, scale, resample))
    cell = np.zeros((down, across, 3), np.uint8)
    if small is None:
        note(f"{name}: nothing is left of it at this size")
        return cell
    small = small[:down, :across]
    solid = small[..., 3] >= 0.5                      # the game has no half-transparent pixels
    height, width = solid.shape
    left = min(max(round(center - center_of(solid, anchor)), 0), across - width)
    top = max(0, down - lift - height)
    color = np.round(small[..., :3] * 255).astype(np.uint8)
    color[color.max(axis=2) < DARKEST] = DARKEST
    cell[top:top + height, left:left + width][solid] = color[solid]
    return cell


# ---- Which sprite goes where -----------------------------------------------------------------------------------

def natural(path):
    return [int(part) if part.isdigit() else part for part in re.split(r"(\d+)", path.name.lower())]


def spread(sprites, cells, name):
    """One sprite for each cell, also when there are more or fewer."""
    have, want = len(sprites), len(cells)
    if have == want:
        return sprites
    if have == 1:
        note(f"{name}: one sprite for {want} cells, used in all of them")
        return sprites * want
    if have > want:
        note(f"{name}: {have} sprites for {want} cells, took {want} evenly from them")
        return [sprites[round(i * (have - 1) / max(1, want - 1))] for i in range(want)]
    note(f"{name}: {have} sprites for {want} cells, some are used twice")
    return [sprites[i * have // want] for i in range(want)]


def place_by_layout(strips, layout, total):
    """{cell: (sprite, strip name, group settings)}"""
    groups = {group["name"]: group for group in layout["groups"]}
    owner = {cell: group for group in layout["groups"] for cell in group["cells"]}
    placed = {}
    # Whole groups first, so that a strip for single cells can replace one of theirs.
    for strip in sorted(strips, key=lambda s: s["name"].startswith("cell")):
        name = strip["name"]
        numbers = re.fullmatch(r"cells?_(\d+)(?:-(\d+))?", name)
        if numbers:
            first, last = int(numbers[1]), int(numbers[2] or numbers[1])
            if not first <= last < total:
                sys.exit(f"{strip['file']}: the sheet has the cells 0 to {total - 1}")
            cells = list(range(first, last + 1))
        elif name in groups:
            cells = groups[name]["cells"]
        else:
            note(f"{strip['file']}: skipped, the layout has no \"{name}\". It has: {', '.join(groups)}")
            continue
        for index, (cell, sprite) in enumerate(zip(cells, spread(strip["sprites"], cells, strip["file"]))):
            if cell in placed and placed[cell]["strip"]["name"] == name:
                sys.exit(f"{strip['file']} and {placed[cell]['strip']['file']} are for the same cells")
            placed[cell] = {"sprite": sprite, "strip": strip, "group": owner.get(cell, {"name": name}), "index": index}
    return placed


# ---- Output ----------------------------------------------------------------------------------------------------

def numbered(sheet, columns, rows, grid=GRID):
    """The sheet with its cell borders and numbers, only for people."""
    picture = Image.new("RGB", sheet.size, (74, 84, 74))
    picture.paste(sheet, (0, 0), Image.fromarray((np.asarray(sheet).any(axis=2) * 255).astype(np.uint8)))
    draw = ImageDraw.Draw(picture)
    for index in range(columns * rows):
        left, top = index % columns * grid[0], index // columns * grid[1]
        draw.rectangle([left, top, left + grid[0] - 1, top + grid[1] - 1], outline=(120, 132, 120))
        draw.text((left + 3, top + 1), str(index), fill=(255, 255, 255))
    return picture


def portraits(pixels, folder):
    sprite = trim(pixels)
    side = min(sprite.shape[:2])                      # a square from the top: head and shoulders
    left = (sprite.shape[1] - side) // 2
    square = sprite[:side, left:left + side]
    for name, size in (("portrait.bmp", (120, 120)), ("small.bmp", (40, 45))):
        planes = [Image.fromarray((square[..., c] * square[..., 3]).astype(np.float32), "F") for c in range(3)]
        planes = [np.asarray(plane.resize(size, Image.Resampling.LANCZOS)) for plane in planes]
        Image.fromarray(np.round(np.clip(np.dstack(planes), 0, 1) * 255).astype(np.uint8), "RGB").save(folder / name)


def cell_size(text):
    match = re.fullmatch(r"(\d+)(?:x(\d+))?", text.lower())
    size = match and (int(match[1]), int(match[2] or match[1]))
    if not size or not all(16 <= side <= 800 for side in size):
        raise argparse.ArgumentTypeError("write it like 100 or 120x100, from 16 to 800")
    return size


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                     epilog="How to name the strips: see the top of this file.")
    parser.add_argument("strips", type=Path, help="folder with the PNG strips")
    where = parser.add_mutually_exclusive_group(required=True)
    where.add_argument("--mod", type=Path, help="mod folder: writes its assets/fighter.bmp, portraits and grid")
    where.add_argument("--out", type=Path, help="folder for the sheet and its cell map")
    parser.add_argument("--layout", type=Path, help="which name fills which cells (default: the mod's own)")
    parser.add_argument("--cell", type=cell_size, metavar="SIZE",
                        help="cell size such as 100 or 120x100, with its empty edge (default: the layout's, or 80)")
    parser.add_argument("--height", type=int,
                        help=f"height of the standing fighter in pixels (default: the layout's, or {HEIGHT})")
    parser.add_argument("--reference", default="idle", help="the strip that shows him standing (default idle)")
    parser.add_argument("--scale", action="append", default=[], metavar="NAME=FACTOR",
                        help="extra size for one strip that was drawn smaller or larger, such as run=1.15")
    parser.add_argument("--anchor", choices=("feet", "body"), help="for all cells; the layout decides otherwise")
    parser.add_argument("--resample", choices=("auto", "smooth", "nearest"), default="auto",
                        help="nearest keeps the hard pixels of pixel art (default: smooth when shrinking)")
    parser.add_argument("--tolerance", type=float, default=0.35, help="how far from pure green the screen may be (0-1)")
    parser.add_argument("--edge", type=int, help="how many pixels deep to clean spill (default: by picture size)")
    parser.add_argument("--gap", type=int, help="green columns that separate two sprites (default: by picture size)")
    parser.add_argument("--columns", type=int, default=10, help="cells across, without a layout (default 10)")
    args = parser.parse_args()

    if not args.strips.is_dir():
        sys.exit(f"{args.strips} is not a folder")
    if args.mod and not (args.mod / "package.manifest").is_file():
        sys.exit(f"{args.mod} is not a mod folder")
    factors = {}
    for text in args.scale:
        match = re.fullmatch(r"(.+)=(\d*\.?\d+)", text)
        if not match or float(match[2]) <= 0:
            sys.exit(f"--scale {text}: write it like run=1.15")
        factors[match[1].lower()] = float(match[2])

    strips, portrait = [], None
    for path in sorted((p for p in args.strips.iterdir() if p.suffix.lower() == ".png"), key=natural):
        name, _, count = path.stem.lower().replace(" ", "-").partition("@")
        if count and not (count.isdigit() and int(count) > 0):
            sys.exit(f"{path.name}: after @ comes the number of sprites, such as {name}@4.png")
        with Image.open(path) as image:
            pixels, keyed = remove_green(image, args.tolerance, args.edge)
            height = image.size[1]
        if not keyed:
            note(f"{path.name}: skipped, it has no green screen and is not transparent")
            continue
        if trim(pixels) is None:
            note(f"{path.name}: skipped, it is empty")
            continue
        if name == "portrait":
            portrait = pixels
            continue
        gap = args.gap or max(1, round(height / 100))
        strips.append({"name": name, "file": path.name, "sprites": cut(pixels, int(count or 0), gap, path.name)})
        print(f"{path.name}: {len(strips[-1]['sprites'])} sprites")
    if not strips and portrait is None:
        sys.exit(f"no usable PNG strips in {args.strips}")

    layout, grid = {}, args.cell or GRID
    layout_path = args.layout or (args.mod / "sprites_layout.json" if args.mod else None)
    if layout_path:
        layout = json.loads(layout_path.read_text(encoding="utf-8"))
        columns, rows = layout["columns"], layout["rows"]
        grid = tuple(layout.get("cell", GRID))
        if args.cell and args.cell != grid:
            sys.exit(f"--cell: {layout_path} says {grid[0]} x {grid[1]}. The mod's data files depend on it, so change "
                     f"\"cell\" there and w:, h:, centerx: and centery: in the data file, then run this without --cell")
        placed = place_by_layout(strips, layout, columns * rows)
    else:
        columns, placed = args.columns, {}
        for strip in strips:
            for index, sprite in enumerate(strip["sprites"]):
                placed[len(placed)] = {"sprite": sprite, "strip": strip, "group": {"name": strip["name"]}, "index": index}
        rows = max(1, -(-len(placed) // columns))

    if columns * grid[0] > 8192 or rows * grid[1] > 8192:
        sys.exit(f"the sheet would be {columns * grid[0]} x {rows * grid[1]} pixels; the game reads at most 8192 x 8192")
    size = (grid[0] - 1, grid[1] - 1)
    center = layout.get("center", size[0] // 2)
    height = args.height or layout.get("height", HEIGHT)

    # One scale for everything, so that crouching stays lower than standing.
    scale = 1
    if strips:
        standing = [s for s in strips if s["name"] == args.reference.lower()]
        if not standing:
            standing = strips
            note(f"no {args.reference}.png to measure him by: used the middle height of all sprites. "
                 f"--reference NAME picks another strip")
        scale = height / statistics.median(p.shape[0] for s in standing for p in s["sprites"])
        print(f"scale {scale:.4f}: standing height {height} pixels in cells of {grid[0]} x {grid[1]}")

    sheet = np.zeros((rows * grid[1], columns * grid[0], 3), np.uint8)
    kept = []
    present = args.mod and args.mod / "assets/fighter.bmp"
    if present and present.is_file():
        old = np.asarray(Image.open(present).convert("RGB"))
        if old.shape == sheet.shape:
            sheet[:] = old
            kept = [c for c in range(columns * rows) if c not in placed
                    and old[c // columns * grid[1]:, c % columns * grid[0]:][:size[1], :size[0]].any()]
        else:
            note(f"{present} has another size than the layout, so its cells were not kept")
    cells = {}
    for cell, item in sorted(placed.items()):
        group, strip = item["group"], item["strip"]
        anchor = args.anchor or group.get("anchor", "feet")
        top, left = cell // columns * grid[1], cell % columns * grid[0]
        sheet[top:top + grid[1], left:left + grid[0]] = 0
        sheet[top:top + size[1], left:left + size[0]] = into_cell(
            item["sprite"], scale * factors.get(strip["name"], 1), anchor, group.get("lift", 0), args.resample,
            f"{strip['file']} for cell {cell}", size, center)
        cells[str(cell)] = {"name": group["name"], "strip": strip["file"], "x": left, "y": top, "anchor": anchor}
    for name in factors:
        if name not in {strip["name"] for strip in strips}:
            note(f"--scale {name}: there is no such strip")

    picture = Image.fromarray(sheet, "RGB")
    result = {"cell": size, "pitch": grid, "columns": columns, "rows": rows, "center": [center, size[1]],
              "height": height, "cells": cells, "kept": kept}
    if args.mod:
        folder, sheet_path = args.mod, args.mod / "assets/fighter.bmp"
        grid_path, map_path = folder / "SPRITES_GRID.png", folder / "SPRITES_MAP.json"
    else:
        folder = args.out
        folder.mkdir(parents=True, exist_ok=True)
        sheet_path, grid_path, map_path = folder / "fighter.bmp", folder / "fighter_grid.png", folder / "fighter_map.json"
        solid = (sheet.any(axis=2) * 255).astype(np.uint8)
        Image.fromarray(np.dstack([sheet, solid]), "RGBA").save(folder / "fighter.png")
    if portrait is not None:
        portraits(portrait, folder / "assets" if args.mod else folder)
    if strips:
        picture.save(sheet_path)
        numbered(picture, columns, rows, grid).save(grid_path)
        map_path.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {sheet_path} ({sheet.shape[1]} x {sheet.shape[0]}), {grid_path.name}, {map_path.name}: "
              f"{len(cells)} cells packed, {len(kept)} kept")
        if not args.mod:
            print(f"in the data file: file(0-{columns * rows - 1}): ... w: {size[0]} h: {size[1]} row: {columns} "
                  f"col: {rows}, and centerx: {center} centery: {size[1]} in every frame")
    if notes:
        print(f"{len(notes)} notes above")


if __name__ == "__main__":
    main()

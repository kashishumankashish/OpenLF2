#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 OpenLF2 contributors
"""Turns a folder of green-screen PNG strips into a fighter sheet. Needs Pillow and numpy.

For a fighter of mods/multiverse-pack: four strips of four sprites, move.png, action.png, hurt.png and special.png:

    python3 tools/pack_sprites.py my-strips --fighter my-hero --size standard

    That writes his sheet and portraits, and a config to start from if fighters/my-hero.lua does not exist yet. Then he
    is playable. Another form of him, such as a giant: --fighter my-hero --form giant. LEAN below lists the 16 cells.

A fighter of the pack with a file in mods/multiverse-pack/layouts/, such as hellfire-rider, has 70 cells instead: name the
strips after the groups or cells in that file.

For a fighter with his own layout (reads its sprites_layout.json, keeps the present picture of every cell you have no strip for):

    python3 tools/pack_sprites.py my-strips --mod mods/multiverse-pack/crafted/arc-striker

For everything in raw_sprites/, which the Vercel build does by itself (raw_sprites/README.md has the strips):

    python3 tools/pack_sprites.py --all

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
PANEL_BLUE = (50, 77, 154)                          # what the menus put behind the small pictures
# --size: height of the standing fighter and his cell.
SIZES = {"small": (55, (120, 120)), "standard": (75, (120, 120)), "large": (88, (120, 120)), "giant": (100, (160, 160))}
# The 16-cell sheet: four strips of four sprites, in this order. "lift" is how high the feet are above the ground.
LEAN = {"columns": 4, "rows": 4, "measure": 0, "groups": [
    {"name": "move", "cells": [0, 1, 2, 3], "shows": ["idle", "step 1", "step 2", "run"],
     "anchor": ["feet", "body", "body", "body"]},
    {"name": "action", "cells": [4, 5, 6, 7], "shows": ["jump", "guard", "punch", "kick"],
     "anchor": ["body", "feet", "feet", "feet"], "lift": [6, 0, 0, 0]},
    {"name": "hurt", "cells": [8, 9, 10, 11], "shows": ["hurt", "falling", "lying", "crouch"],
     "anchor": ["feet", "body", "body", "feet"], "lift": [0, 20, 0, 0]},
    {"name": "special", "cells": [12, 13, 14, 15], "shows": ["cast", "dash", "rise", "power"],
     "anchor": ["feet", "body", "body", "feet"]},
]}
PACK = Path("mods/multiverse-pack")
LAYOUTS = "layouts"       # in there: <fighter>.json for a fighter of the pack with more than the 16 cells
STARTER = """-- {name}
return {{
    name = "{title}",
    size = "{size}",
    speed = {{walk = 5, run = 10, jump = 16.5}},
    -- See mods/multiverse-pack/README.md for every kind of move and its settings.
    moves = {{
        {{keys = "Fa", kind = "boomerang", name = "Boomerang", mp = 35, damage = 25,
            sprite = {{file = "fx-moon", w = 39, h = 39, rows = 4}}}},
    }},
}}
"""
# dist/web/sprite-packer.js does the same in the browser. A change to the poses, sizes or placing belongs in both.
# ---- raw_sprites/<fighter>/ (--all): seven strips that are the same for every fighter --------------------------------
RAW = Path("raw_sprites")
# What the sprites of each strip show, in this order. idle and walk are loops of any length, fx is an effect.
RAW_STRIPS = {
    "idle": (), "walk": (),
    "mobility": ("run", "jump", "dash", "crouch", "guard"),
    "attacks": ("punch", "kick"),
    "specials": ("cast", "rise", "power"),
    "hurt": ("hurt", "falling", "lying"),
    "fx": (),
}
RAW_NAMES = ", ".join(f"{number:02}_{name}.png" for number, name in enumerate(RAW_STRIPS))
# What a pose shows when its strip has no sprite for it.
INSTEAD = {"jump": "run", "dash": "run", "crouch": "idle", "guard": "crouch", "kick": "punch", "rise": "cast",
           "power": "rise", "falling": "hurt", "lying": "falling"}
# Which poses the cells of each group of a layout show; the last one goes on to the end of the group.
LEAN_POSES = {"move": ("idle", "walk", "walk", "run"), "action": ("jump", "guard", "punch", "kick"),
              "hurt": ("hurt", "falling", "lying", "crouch"), "special": ("cast", "dash", "rise", "power")}
LAYOUT_POSES = {
    "idle": ("idle",), "walk": ("walk",), "guard": ("guard",), "guard-broken": ("hurt",), "run": ("run",),
    "brake": ("crouch",), "crouch": ("crouch",), "roll": ("crouch",), "heavy-carry": ("power",),
    "jump-start": ("crouch",), "jump": ("jump",), "dash-jump": ("dash",), "air-kick": ("jump", "kick"),
    "air-guard": ("guard",), "pick-up": ("crouch",), "drink": ("cast",), "punch": ("guard", "punch", "guard", "punch"),
    "kick": ("guard", "kick", "guard"), "running-strike": ("dash", "punch"), "swing": ("punch",),
    "hold": ("cast", "kick"), "held": ("hurt",), "hurt": ("hurt",), "hurt-behind": ("hurt",), "dizzy": ("hurt",),
    "fall-back": ("falling",), "fall-face": ("falling",), "lying-back": ("lying",), "lying-face": ("lying",),
    "frozen": ("hurt",), "burning": ("hurt",),
    "unused": ("idle",),              # a helper has no special moves
    # Iron Man
    "arc-bolt": ("guard", "cast"), "thruster-dash-start": ("crouch",), "thruster-dash": ("dash",),
    "micro-missiles": ("cast",), "ground-slam": ("power", "crouch"), "jet-boost-start": ("crouch",),
    "jet-boost": ("rise",), "long-beam": ("power", "cast"), "hover": ("jump",),
    # Hulk
    "clap": ("power", "cast"), "charge-start": ("crouch",), "charge": ("dash",), "boulder": ("crouch", "power", "cast"),
    "leap-start": ("crouch",), "leap": ("rise", "jump"), "leap-landing": ("crouch",), "ground-pound": ("power", "crouch"),
    # Spiderman
    "web-shot": ("guard", "cast"), "web-zip-start": ("crouch",), "web-zip": ("dash",), "web-yank": ("cast",),
    "web-swing-start": ("crouch",), "web-swing": ("jump",), "rising-uppercut-start": ("crouch",),
    "rising-uppercut": ("rise",),
    # Ghost Rider
    "sausage-lash": ("guard", "cast"), "trolley-start": ("crouch",), "trolley": ("crouch",),
    "grease-fire": ("rise", "punch"), "lasso": ("rise", "power"), "pressure-cooker": ("guard", "power"),
    # Rick Sanchez
    "laser-pistol": ("guard", "cast"), "portal-blink": ("crouch", "dash"), "helper-box": ("crouch", "cast"),
    "portal-drop": ("rise", "cast"), "flask": ("cast",), "portal-cannon": ("guard", "cast"),
    # Batman
    "curved-boomerang": ("guard", "punch"), "grapple-kick": ("cast", "cast", "kick"), "smoke-vanish": ("crouch", "dash"),
    "shock-uppercut": ("crouch", "rise", "jump"), "cape-swoop": ("rise", "kick", "crouch"),
    # Eren Yeager
    "wire-zip-slash": ("cast", "dash"), "spinning-rush": ("punch", "dash", "kick"),
    "vertical-launch": ("crouch", "rise", "jump", "punch", "crouch"), "giant-shift": ("guard", "rise", "power"),
    # his giant
    "growing": ("crouch", "guard", "power"), "roar": ("crouch", "guard", "cast", "power"),
    "kiln-charge": ("crouch", "run", "dash", "punch"), "shrinking": ("crouch",),
    # Harry Potter
    "sharp-note": ("guard", "cast", "rise"), "trombone-slide": ("jump", "dash", "crouch"), "long-rest": ("rise", "cast"),
    "wall-of-sound": ("crouch", "power"), "brass-stampede": ("rise", "power", "cast"),
    # Light Yagami
    "shadow-slash": ("rise", "cast"), "tactical-sidestep": ("dash", "crouch"), "apple-toss": ("guard", "punch"),
    "repel-aura": ("crouch", "power"), "channeled-judgment": ("rise", "guard", "crouch", "power", "cast"),
    # The off-duty hero
    "flurry": ("punch",), "flick": ("guard", "punch"), "flip": ("power", "crouch"), "hop": ("dash",),
    "big-punch": ("guard", "punch"), "yawn": ("power",), "panic": ("power",), "sprint": ("run",),
    # Tolliver, and the beast he becomes
    "ringing-drill": ("guard", "cast", "dash"), "change-ringing": ("rise", "kick"), "two-echoes": ("crouch", "cast"),
    "dropped-bell": ("crouch",), "great-toll": ("guard", "crouch", "power"), "worn-out": ("crouch",),
    "beast-rising": ("crouch", "crouch", "power"), "chain-clapper": ("guard", "punch"), "bellow": ("crouch", "power"),
    "falling-bell": ("rise", "punch"), "horn-bolt": ("crouch", "dash"), "last-stroke": ("guard", "cast"),
    # Ash Ketchum
    "capsule": ("cast",), "volt-dash": ("guard", "punch"), "shell-spin": ("crouch", "punch"),
    "flame-breath": ("cast",), "vine-whip": ("crouch", "power"), "giant-sky-drop": ("guard", "rise", "rise", "cast"),
    # The lamplighter and his four forms
    "cobble-skid": ("crouch",), "star-lantern": ("rise", "cast"), "turn-the-pane": ("cast", "dash", "power", "rise"),
    "tumble": ("crouch",), "tired": ("crouch",), "arriving": ("crouch", "power"), "coal-slide": ("crouch", "dash"),
    "spit-sparks": ("guard", "cast"), "chimney": ("power", "crouch"), "kiln-break": ("crouch", "guard", "power"),
    "quick-turn": ("guard",), "light-out": ("hurt",), "long-tail": ("crouch", "kick", "guard"),
    "ghost-miles": ("crouch", "dash"), "dust-devil": ("power", "rise", "power"), "nine-places": ("dash",),
    "horn-first": ("crouch", "dash"), "double-applause": ("power", "cast"), "knock-on-the-floor": ("rise", "crouch"),
    "the-anvil": ("guard", "rise", "crouch"), "lance-step": ("guard", "punch"), "splinter-volley": ("guard", "cast"),
    "return-to-sender": ("crouch", "guard"), "quartz-hedge": ("rise", "crouch"), "cathedral": ("power",),
    # Heisenberg
    "volatile-crystal": ("guard", "rise", "cast"), "barrel-roll": ("crouch", "cast"), "toxic-flask": ("guard", "cast"),
    "frisbee-disc": ("guard", "cast"), "auto-turret": ("cast", "crouch", "crouch", "cast"),
}
# Kinds of moves whose effect stands on the ground; the others are measured from their middle.
STANDING_EFFECTS = {"assist", "blast", "drop", "hazard", "leap", "strikes", "transform", "turret"}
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


def raw_name(path):
    """(strip, number of sprites or "") of a file in raw_sprites/: 03_attacks.png, attacks.png, 03_attacks@4.png."""
    name, _, count = path.stem.lower().partition("@")
    name = re.sub(r"\s*\(\d+\)$", "", name)             # "00_idle (1).png", a second download on a phone
    return re.sub(r"^\d+[\s_-]+", "", name).strip(), count.strip()


def place_raw(strips, layout, total, poses_of):
    """Like place_by_layout, for the strips of raw_sprites/."""
    by_name, poses = {strip["name"]: strip for strip in strips}, {}
    for name, order in RAW_STRIPS.items():
        strip = by_name.get(name)
        if not strip or name == "fx":
            continue
        if not order:
            poses[name] = [(sprite, strip) for sprite in strip["sprites"]]
            continue
        if len(strip["sprites"]) > len(order):
            note(f"{strip['file']}: {len(strip['sprites'])} sprites, used the first {len(order)}: {', '.join(order)}")
        for pose, sprite in zip(order, strip["sprites"]):
            poses[pose] = [(sprite, strip)]
    for name, order in RAW_STRIPS.items():               # in order, so that a stand-in can have a stand-in
        for pose in order if name in by_name else ():
            if pose not in poses and INSTEAD.get(pose) in poses:
                note(f"{by_name[name]['file']}: no sprite for {pose}, shows {INSTEAD[pose]} instead")
                poses[pose] = poses[INSTEAD[pose]]
    placed = {}
    for group in layout["groups"]:
        wanted = poses_of.get(group["name"])
        if not wanted:
            note(f"the cells of \"{group['name']}\" keep their picture, no strip is for them")
            continue
        shown = [wanted[min(index, len(wanted) - 1)] for index in range(len(group["cells"]))]
        for index, (cell, pose) in enumerate(zip(group["cells"], shown)):
            if pose in poses:
                # A loop is spread over all its cells, so two steps out of four are the opposite ones.
                frames, step, steps = poses[pose], shown[:index].count(pose), shown.count(pose)
                sprite, strip = frames[step * len(frames) // steps]
                placed[cell] = {"sprite": sprite, "strip": strip, "group": group, "index": index}
    placed.update(place_by_layout([s for s in strips if s["name"].startswith("cell")], layout, total))
    return placed


def effect_sheet(sprites, name, cell, columns, rows, stands):
    """The frames of one effect, all at one scale, each as large as fits."""
    across, down = cell
    sprites = spread(sprites, range(columns * rows), name)
    scale = min(min(across / sprite.shape[1], down / sprite.shape[0]) for sprite in sprites)
    sheet = np.zeros((rows * (down + 1), columns * (across + 1), 3), np.uint8)
    for index, sprite in enumerate(sprites):
        lift = 0 if stands else max(0, (down - round(sprite.shape[0] * scale)) // 2)
        # The middle of the picture, not of its mass, so that a trail does not push it aside.
        solid = sprite[..., 3] >= 0.5
        shift = (center_of(solid, "body") - (solid.shape[1] - 1) / 2) * scale
        picture = into_cell(sprite, scale, "body", lift, "auto", name, cell, (across - 1) / 2 + shift)
        top, left = index // columns * (down + 1), index % columns * (across + 1)
        sheet[top:top + down, left:left + across] = picture
    return Image.fromarray(sheet, "RGB")


def pack_effect(strip, args, config, sheet_name):
    """06_fx.png becomes the effect of the fighter's first special that has a picture of its own."""
    if args.mod:
        effect = json.loads((args.mod / "sprites_layout.json").read_text(encoding="utf-8")).get("fx")
        if not effect:
            sys.exit(f"{strip['file']}: {args.mod / 'sprites_layout.json'} has no \"fx\"")
        path = args.mod / "assets" / effect["file"]
        effect_sheet(strip["sprites"], strip["file"], effect["cell"], effect["columns"], effect["rows"],
                     effect["stands"]).save(path)
        print(f"wrote {path}")
        return
    text = config.read_text(encoding="utf-8")
    code = re.sub(r"--[^\n]*", lambda match: " " * len(match[0]), text)     # comments blanked, positions kept
    forms = re.search(r"\bforms\s*=", code)
    start, end = 0, forms.start() if forms else len(code)
    if args.form:
        start, end = re.compile(r"\b" + re.escape(args.form) + r"\s*=\s*{").search(code, end).end(), len(code)
    match = re.compile(r'\bsprite\s*=\s*{\s*file\s*=\s*"([^"]+)"\s*,\s*w\s*=\s*(\d+)\s*,\s*h\s*=\s*(\d+)\s*,'
                       r'\s*rows\s*=\s*(\d+)').search(code, start, end)
    if not match:
        note(f"{strip['file']}: not used, no special in {config.name} has a sprite = {{file = ...}} it could replace")
        return
    kinds = re.findall(r'\bkind\s*=\s*"(\w+)"', code[start:match.start()])
    path = args.pack / "assets" / f"{sheet_name}-fx.bmp"
    effect_sheet(strip["sprites"], strip["file"], (int(match[2]), int(match[3])), 1, int(match[4]),
                 bool(kinds) and kinds[-1] in STANDING_EFFECTS).save(path)
    # A file of his own, because other fighters use the shared effects too.
    config.write_text(text[:match.start(1)] + path.stem + text[match.end(1):], encoding="utf-8")
    print(f"wrote {path}; {config.name} shows it instead of {match[1]}")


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


def small_picture(pixels):
    """The 40 x 45 picture of the menus and the status bar, as the original fighters have it: the whole fighter with a soft
    dark edge on the blue of the panels. The game draws it with its background, so the blue belongs in the picture."""
    sprite = trim(pixels)
    small = resized(sprite, min(38 / sprite.shape[1], 39 / sprite.shape[0]), "smooth")[:39, :38]
    height, width = small.shape[:2]
    top, left = 41 - height, (40 - width) // 2
    layer = np.zeros((45, 40, 4))
    layer[top:top + height, left:left + width] = small
    alpha = layer[..., 3]
    halo = alpha
    for _ in range(2):                                # two 3 x 3 averages: a glow of two pixels
        edge = np.pad(halo, 1)
        halo = sum(edge[y:y + 45, x:x + 40] for y in range(3) for x in range(3)) / 9
    back = np.array(PANEL_BLUE) / 255 * (1 - 0.6 * halo[..., None])
    picture = back * (1 - alpha[..., None]) + layer[..., :3] * alpha[..., None]
    return Image.fromarray(np.floor(np.clip(picture, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")


def standing_cell(sheet, grid):
    """The first cell of a packed sheet, or None if it is empty."""
    cell = np.asarray(sheet)[:grid[1], :grid[0]]
    solid = cell.any(axis=2)
    return np.dstack([cell / 255, solid]).astype(np.float64) if solid.any() else None


def portraits(pixels, folder, names=("portrait.bmp", "small.bmp"), standing=None):
    """Head and shoulders for the picker, and the small picture of all of him: `standing`, or the same sprite."""
    sprite = trim(pixels)
    side = min(sprite.shape[:2])                      # a square from the top: head and shoulders
    left = (sprite.shape[1] - side) // 2
    square = sprite[:side, left:left + side]
    planes = [Image.fromarray((square[..., c] * square[..., 3]).astype(np.float32), "F") for c in range(3)]
    planes = [np.asarray(plane.resize((120, 120), Image.Resampling.LANCZOS)) for plane in planes]
    Image.fromarray(np.round(np.clip(np.dstack(planes), 0, 1) * 255).astype(np.uint8), "RGB").save(folder / names[0])
    small_picture(sprite if standing is None else standing).save(folder / names[1])


def config_size(path, form):
    """The size a fighter's config names, or None. Good enough for the plain tables the configs are."""
    if not path.is_file():
        return None
    text = re.sub(r"--.*", "", path.read_text(encoding="utf-8"))
    start = 0
    if form:
        match = re.search(r"\bforms\s*=.*?\b" + re.escape(form) + r"\s*=\s*{", text, re.S)
        if not match:
            note(f"{path} has no form called {form} yet")
            return None
        start = match.end()
    match = re.compile(r"\bsize\s*=\s*[\"'](\w+)[\"']").search(text, start)
    return match[1] if match else "standard"


def check_data_file(folder, layout, grid):
    """The data file of a fighter with his own layout must cut the sheet as the layout does."""
    path = folder / "data/fighter.txt"
    match = re.search(r"fighter\.bmp\s+w:\s*(\d+)\s+h:\s*(\d+)\s+row:\s*(\d+)\s+col:\s*(\d+)", path.read_text(encoding="utf-8"))
    want = (grid[0] - 1, grid[1] - 1, layout["columns"], layout["rows"])
    if not match or tuple(map(int, match.groups())) != want:
        sys.exit(f"{path}: fighter.bmp must have w: {want[0]} h: {want[1]} row: {want[2]} col: {want[3]}, as in sprites_layout.json")


def pack_all(parser, args):
    """Packs every folder of raw_sprites/ that has pictures. One bad folder does not hide the problems of the next."""
    root = args.strips or RAW
    if not root.is_dir():
        sys.exit(f"{root} is not a folder")
    if not (args.pack / "package.manifest").is_file():
        sys.exit(f"{args.pack} is not a mod folder; run this from the project folder or use --pack")
    packed, failed = [], []
    for folder in sorted(path for path in root.iterdir() if path.is_dir() and not path.name.startswith(".")):
        files = [path for path in folder.iterdir()
                 if not path.name.startswith(".") and path.suffix.lower() not in (".md", ".txt")]
        if not files:
            continue
        name = folder.name
        print(f"== {name}")
        notes.clear()
        options = [str(folder), "--raw", "--pack", str(args.pack)]
        owner, form = next(((path.stem, name[len(path.stem) + 1:]) for path in (args.pack / "fighters").glob("*.lua")
                            if name.startswith(path.stem + "-") and config_size(path, name[len(path.stem) + 1:])), (name, None))
        notes.clear()
        if (args.pack / "crafted" / name).is_dir():
            options += ["--mod", str(args.pack / "crafted" / name)]
        else:
            options += ["--fighter", owner] + (["--form", form] if form else [])
        try:
            wrong = [path.name for path in files if path.suffix.lower() != ".png"]
            if wrong:
                sys.exit(f"{', '.join(wrong)}: only PNG files can be packed")
            pack(parser.parse_args(options))
            packed.append(name)
        except (SystemExit, OSError, ValueError) as problem:
            print(f"  ERROR: {problem}")
            failed.append(f"{folder}: {problem}")
    print(f"{root}: packed {len(packed)} fighters{': ' if packed else ''}{', '.join(packed)}")
    if failed:
        sys.stdout.flush()
        sys.exit("Could not pack:\n  " + "\n  ".join(failed))


def cell_size(text):
    match = re.fullmatch(r"(\d+)(?:x(\d+))?", text.lower())
    size = match and (int(match[1]), int(match[2] or match[1]))
    if not size or not all(16 <= side <= 800 for side in size):
        raise argparse.ArgumentTypeError("write it like 100 or 120x100, from 16 to 800")
    return size


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                     epilog="How to name the strips: see the top of this file.")
    parser.add_argument("strips", type=Path, nargs="?", help=f"folder with the PNG strips (with --all: default {RAW})")
    where = parser.add_mutually_exclusive_group(required=True)
    where.add_argument("--mod", type=Path, help="mod folder: writes its assets/fighter.bmp, portraits and grid")
    where.add_argument("--fighter", metavar="NAME", help="a fighter of the pack, 16 cells from four strips")
    where.add_argument("--all", action="store_true", help=f"every fighter that has PNG strips in {RAW}/<fighter>/")
    where.add_argument("--out", type=Path, help="folder for the sheet and its cell map")
    parser.add_argument("--raw", action="store_true", help=f"the folder has the strips of {RAW}/: {RAW_NAMES}")
    parser.add_argument("--form", metavar="NAME", help="with --fighter: another form of him, such as giant")
    parser.add_argument("--pack", type=Path, default=PACK, help=f"with --fighter and --all: the pack's folder (default {PACK})")
    parser.add_argument("--size", choices=tuple(SIZES), help="small 55, standard 75, large 88 or giant 100 pixels tall (giant has "
                        "160 x 160 cells); with --fighter the default is what his config says")
    parser.add_argument("--lean", action="store_true", help="use the 16-cell map with --out too")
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
    if args.all:
        pack_all(parser, args)
    else:
        pack(args)


def pack(args):
    if not args.strips or not args.strips.is_dir():
        sys.exit(f"{args.strips} is not a folder" if args.strips else "name the folder with the PNG strips")
    if args.raw and not (args.fighter or args.mod):
        sys.exit("--raw goes with --fighter or --mod")
    if args.mod and not any((args.mod / name).is_file() for name in ("package.manifest", "sprites_layout.json")):
        sys.exit(f"{args.mod} is not a mod folder")
    if args.size and args.mod:
        sys.exit("--size: that mod's layout sets its size")
    config = None
    if args.fighter:
        for text in filter(None, (args.fighter, args.form)):
            if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", text):
                sys.exit(f"{text}: use lower case letters, digits, - and _")
        if not (args.pack / "package.manifest").is_file():
            sys.exit(f"{args.pack} is not a mod folder; run this from the project folder or use --pack")
        config = args.pack / "fighters" / f"{args.fighter}.lua"
        named = config_size(config, args.form)
        if named and named not in SIZES:
            sys.exit(f'{config}: size is "small", "standard", "large" or "giant", not "{named}"')
        if named and args.size and named != args.size:
            sys.exit(f'{config} says size = "{named}". Change it there, or leave out --size')
        args.size = args.size or named or ("giant" if args.form else "standard")
    elif args.form:
        sys.exit("--form goes with --fighter")
    preset_height, preset_cell = SIZES[args.size] if args.size else (None, None)
    if args.fighter and args.cell and args.cell != preset_cell:
        sys.exit("--cell: a fighter of the pack has the cells of his size")
    factors = {}
    for text in args.scale:
        match = re.fullmatch(r"(.+)=(\d*\.?\d+)", text)
        if not match or float(match[2]) <= 0:
            sys.exit(f"--scale {text}: write it like run=1.15")
        factors[match[1].lower()] = float(match[2])

    own_layout = args.fighter and args.pack / LAYOUTS / f"{args.fighter}{'-' + args.form if args.form else ''}.json"
    own_layout = own_layout if own_layout and own_layout.is_file() else None
    strips, portrait = [], None
    for path in sorted((p for p in args.strips.iterdir() if p.suffix.lower() == ".png"), key=natural):
        name, _, count = path.stem.lower().replace(" ", "-").partition("@")
        if args.raw:
            name, count = raw_name(path)
            if name not in RAW_STRIPS and name != "portrait" and not re.fullmatch(r"cells?_\d+(-\d+)?", name):
                sys.exit(f"{path.name}: not one of {RAW_NAMES} or portrait.png")
            if name in {strip["name"] for strip in strips}:
                sys.exit(f"{path.name}: there are two files for {name}, delete one")
        if count and not (count.isdigit() and int(count) > 0):
            sys.exit(f"{path.name}: after @ comes the number of sprites, such as {name}@4.png")
        with Image.open(path) as image:
            pixels, keyed = remove_green(image, args.tolerance, args.edge)
            height = image.size[1]
        if not keyed and args.raw and name != "portrait":
            sys.exit(f"{path.name}: the background is neither green (#00FF00) nor transparent")
        if not keyed and not args.raw:
            note(f"{path.name}: skipped, it has no green screen and is not transparent")
            continue
        if trim(pixels) is None and args.raw:
            sys.exit(f"{path.name}: it is empty")
        if trim(pixels) is None:
            note(f"{path.name}: skipped, it is empty")
            continue
        if name == "portrait":
            portrait = pixels
            continue
        gap = args.gap or max(1, round(height / 100))
        lean = (args.fighter or args.lean) and not args.raw and not own_layout
        if lean and not count:
            # Four sprites are certain here, so a strip whose sprites touch can be cut without being told.
            quiet = len(notes)
            if name in {group["name"] for group in LEAN["groups"]} and len(cut(pixels, 0, gap, path.name)) != 4:
                del notes[quiet:]
                note(f"{path.name}: cut into 4 equal parts, because its sprites touch or are not 4")
                count = "4"
        strips.append({"name": name, "file": path.name, "sprites": cut(pixels, int(count or 0), gap, path.name)})
        print(f"{path.name}: {len(strips[-1]['sprites'])} sprites")
        if args.raw and RAW_STRIPS.get(name) and not count and len(strips[-1]["sprites"]) == 1:
            sys.exit(f"{path.name}: found only one sprite. Leave green between them, or put their number in the name, "
                     f"such as {path.stem}@{len(RAW_STRIPS[name])}.png")
    if not strips and portrait is None:
        sys.exit(f"no usable PNG strips in {args.strips}")

    effect = next((strip for strip in strips if args.raw and strip["name"] == "fx"), None)
    strips = [strip for strip in strips if strip is not effect]
    if args.raw and "idle" not in {strip["name"] for strip in strips}:
        args.reference = "walk"
    layout, grid = {}, args.cell or preset_cell or GRID
    layout_path = args.layout or (args.mod / "sprites_layout.json" if args.mod else None)
    if args.fighter or args.lean:
        layout = json.loads(own_layout.read_text(encoding="utf-8")) if own_layout else LEAN
        if own_layout and tuple(layout["cell"]) != preset_cell:
            sys.exit(f"{own_layout}: \"cell\" must be {list(preset_cell)} for a fighter of the size {args.size}")
        columns, rows = layout["columns"], layout["rows"]
        placed = place_raw(strips, layout, columns * rows, LAYOUT_POSES if own_layout else LEAN_POSES) if args.raw else \
            place_by_layout(strips, layout, columns * rows)
    elif layout_path:
        layout = json.loads(layout_path.read_text(encoding="utf-8"))
        columns, rows = layout["columns"], layout["rows"]
        grid = tuple(layout.get("cell", GRID))
        if args.cell and args.cell != grid:
            sys.exit(f"--cell: {layout_path} says {grid[0]} x {grid[1]}. The mod's data files depend on it, so change "
                     f"\"cell\" there and w:, h:, centerx: and centery: in the data file, then run this without --cell")
        placed = place_raw(strips, layout, columns * rows, LAYOUT_POSES) if args.raw else \
            place_by_layout(strips, layout, columns * rows)
        if args.raw:
            check_data_file(args.mod, layout, grid)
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
    height = args.height or preset_height or layout.get("height", HEIGHT)

    # One scale for everything, so that crouching stays lower than standing.
    scale = 1
    if strips:
        standing = [s for s in strips if s["name"] == args.reference.lower()]
        if layout.get("measure") in placed:
            item = placed[layout["measure"]]
            standing = [{"sprites": [item["sprite"]]}]
        if not standing:
            standing = strips
            note(f"no {'move' if layout is LEAN and not args.raw else 'idle' if args.raw else args.reference}.png to measure him by: used the middle height of all sprites. "
                 f"--reference NAME picks another strip")
        scale = height / statistics.median(p.shape[0] for s in standing for p in s["sprites"])
        print(f"scale {scale:.4f}: standing height {height} pixels in cells of {grid[0]} x {grid[1]}")

    sheet = np.zeros((rows * grid[1], columns * grid[0], 3), np.uint8)
    kept = []
    sheet_name = f"{args.fighter}-{args.form}" if args.form else args.fighter
    present = args.mod and args.mod / "assets/fighter.bmp" or args.fighter and args.pack / "assets" / f"{sheet_name}.bmp"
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
        def setting(name, default):  # one for the whole group, or one for each cell
            found = group.get(name, default)
            return found[group["cells"].index(cell)] if isinstance(found, list) else found

        anchor = args.anchor or setting("anchor", "feet")
        top, left = cell // columns * grid[1], cell % columns * grid[0]
        sheet[top:top + grid[1], left:left + grid[0]] = 0
        sheet[top:top + size[1], left:left + size[0]] = into_cell(
            item["sprite"], scale * factors.get(strip["name"], 1), anchor, setting("lift", 0), args.resample,
            f"{strip['file']} for cell {cell}", size, center)
        cells[str(cell)] = {"name": setting("shows", group["name"]), "strip": strip["file"], "x": left, "y": top, "anchor": anchor}
    for name in factors:
        if name not in {strip["name"] for strip in strips}:
            note(f"--scale {name}: there is no such strip")

    picture = Image.fromarray(sheet, "RGB")
    result = {"cell": size, "pitch": grid, "columns": columns, "rows": rows, "center": [center, size[1]],
              "height": height, "cells": cells, "kept": kept}
    if args.mod:
        folder, sheet_path = args.mod, args.mod / "assets/fighter.bmp"
        grid_path, map_path = folder / "SPRITES_GRID.png", folder / "SPRITES_MAP.json"
    elif args.fighter:
        folder = args.pack
        (folder / "assets").mkdir(exist_ok=True)
        (folder / "sheets").mkdir(exist_ok=True)
        sheet_path = present
        grid_path, map_path = folder / "sheets" / f"{sheet_name}.png", folder / "sheets" / f"{sheet_name}.json"
    else:
        folder = args.out
        folder.mkdir(parents=True, exist_ok=True)
        sheet_path, grid_path, map_path = folder / "fighter.bmp", folder / "fighter_grid.png", folder / "fighter_map.json"
        solid = (sheet.any(axis=2) * 255).astype(np.uint8)
        Image.fromarray(np.dstack([sheet, solid]), "RGBA").save(folder / "fighter.png")
    standing = placed[0]["sprite"] if 0 in placed else standing_cell(sheet, grid)
    new_idle = args.raw and any(strip["name"] == "idle" for strip in strips)
    if args.mod and new_idle and portrait is None:
        note("no portrait.png: the portraits show him standing")
        portrait = placed[0]["sprite"]
    if args.fighter:
        names = [f"{args.fighter}-face.bmp", f"{args.fighter}-small.bmp"]
        missing = not all((folder / "assets" / name).is_file() for name in names)
        if portrait is None and (missing or new_idle) and 0 in placed:
            note("no portrait.png: the portraits show him standing")
            portrait = placed[0]["sprite"]
        if portrait is not None:
            portraits(portrait, folder / "assets", names, standing)
        if not config.is_file() and not args.form:
            config.parent.mkdir(exist_ok=True)
            title = args.fighter.replace("-", " ").replace("_", " ").title()
            config.write_text(STARTER.format(name=title, title=title, size=args.size), encoding="utf-8")
            print(f"wrote {config}: a config to start from")
    elif portrait is not None:
        portraits(portrait, folder / "assets" if args.mod else folder, standing=standing)
    if portrait is None and 0 in placed and not args.form and (args.fighter or args.mod):
        small_picture(standing).save(folder / "assets" / (f"{args.fighter}-small.bmp" if args.fighter else "small.bmp"))
    if strips:
        picture.save(sheet_path)
        numbered(picture, columns, rows, grid).save(grid_path)
        map_path.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
        print(f"wrote {sheet_path} ({sheet.shape[1]} x {sheet.shape[0]}), {grid_path.name}, {map_path.name}: "
              f"{len(cells)} cells packed, {len(kept)} kept")
        if args.out:
            print(f"in the data file: file(0-{columns * rows - 1}): ... w: {size[0]} h: {size[1]} row: {columns} "
                  f"col: {rows}, and centerx: {center} centery: {size[1]} in every frame")
    if effect:
        pack_effect(effect, args, config, sheet_name)
    if notes:
        print(f"{len(notes)} notes above")


if __name__ == "__main__":
    main()

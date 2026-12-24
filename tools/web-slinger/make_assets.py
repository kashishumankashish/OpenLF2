#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 OpenLF2 contributors
"""Draws the webs and makes the sounds of mods/multiverse-pack/crafted/web-slinger. Needs Pillow and numpy.

His own sprites (fighter.bmp, portrait.bmp, small.bmp) do not come from here and are never written: tools/pack_sprites.py
packs them, see his SPRITES_GUIDE.md. Run this again after changing a web:  python3 tools/web-slinger/make_assets.py
"""
import math
import wave
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parents[2] / "mods/multiverse-pack/crafted/web-slinger/assets"
# Index 0 is pure black, which the game draws as transparent. Nothing else may be pure black.
PALETTE = [(0, 0, 0), (58, 72, 98), (245, 250, 255), (168, 200, 228)]
CLEAR, INK, WHITE, SHADE = range(4)


def save(name, pixels):
    image = Image.fromarray(pixels, "P")
    flat = [channel for color in PALETTE for channel in color]
    image.putpalette(flat + [0] * (768 - len(flat)))
    image.save(OUT / name)


def outlined(cell):
    """A dark edge around everything, so that the webs show on a bright stage too."""
    solid = cell != CLEAR
    near = np.zeros_like(solid)
    near[1:] |= solid[:-1]
    near[:-1] |= solid[1:]
    near[:, 1:] |= solid[:, :-1]
    near[:, :-1] |= solid[:, 1:]
    cell[near & ~solid] = INK
    return cell


def sheet(cells, columns):
    """Cells side by side, each with an empty column to the right and an empty row below."""
    down, across = cells[0].shape
    rows = -(-len(cells) // columns)
    picture = np.zeros((rows * (down + 1), columns * (across + 1)), np.uint8)
    for index, cell in enumerate(cells):
        top, left = index // columns * (down + 1), index % columns * (across + 1)
        picture[top:top + down, left:left + across] = cell
    return picture


def shot(turn):
    """A ball of web flying right, its loose ends behind it."""
    yy, xx = np.mgrid[0:39, 0:39]
    cell = np.zeros((39, 39), np.uint8)
    for strand in (-1, 0, 1):
        y = 19 + strand * (27 - xx) * 0.24 + np.sin((xx + turn * 6) / 2.6 + strand) * 1.1
        cell[(abs(yy - y) < 0.8) & (xx < 24) & (xx > 5 + 3 * abs(strand) + 2 * turn)] = WHITE
    ball = np.hypot(xx - 28, yy - 19)
    cell[ball < 7] = WHITE
    angle = np.degrees(np.arctan2(yy - 19, xx - 28)) + turn * 30
    cell[(ball < 7) & ((abs(ball - 4.2) < 0.55) | ((abs((angle + 30) % 60 - 30) < 9) & (ball > 1.5)))] = SHADE
    return outlined(cell)


def snare(turn):
    """The net around whoever the shot hit, seen from the side."""
    yy, xx = np.mgrid[0:39, 0:39]
    cell = np.zeros((39, 39), np.uint8)
    wide = 15 + turn
    inside = (abs(xx - 19) <= wide) & (yy > 1) & (yy < 37)
    for slope in (0.42, -0.42):
        crossing = (yy - 19 + slope * (xx - 19) + 3 * turn) % 11
        cell[inside & (crossing < 1.5)] = SHADE
    for ring in range(3):
        across = (xx - 19) / wide
        y = 8 + ring * 10 + 3 * np.sqrt(np.clip(1 - across ** 2, 0, 1)) + turn
        cell[inside & (abs(yy - y) < 1.1)] = WHITE
    return outlined(cell)


def line(length):
    """Two threads twisted around each other, from the left edge to a splash of web."""
    cell = np.zeros((9, 199), np.uint8)
    yy, xx = np.mgrid[0:9, 0:199]
    swing = np.sin(xx / 4.0) * 1.2
    along = xx < length - 3
    cell[along & (abs(yy - 4 + swing) < 0.8)] = SHADE
    cell[along & (abs(yy - 4 - swing) < 0.8)] = WHITE
    end = length - 5
    star = (abs(xx - end) + abs(yy - 4) < 4) | ((abs(abs(xx - end) - abs(yy - 4)) < 1) & (abs(yy - 4) < 4)) & (abs(xx - end) < 4)
    cell[star] = WHITE
    return outlined(cell)


def rope(fading):
    """A line going up and forward from the lower left corner."""
    yy, xx = np.mgrid[0:79, 0:79]
    along, off = (xx + 78 - yy) / math.sqrt(2), (xx - (78 - yy)) / math.sqrt(2)
    swing = np.sin(along / 4.0) * 1.2
    cell = np.zeros((79, 79), np.uint8)
    cell[abs(off + swing) < 0.8] = SHADE
    cell[abs(off - swing) < 0.8] = WHITE
    if fading:
        cell[along % 12 > 5] = CLEAR
    return outlined(cell)


def webs():
    save("shot.bmp", sheet([shot(0), shot(1), snare(0), snare(1)], 4))
    save("line.bmp", sheet([line(length) for length in (70, 135, 199)], 1))
    save("rope.bmp", sheet([rope(False), rope(True)], 2))


def sounds():
    rate = 22050
    random = np.random.default_rng(7)

    def write(name, samples):
        with wave.open(str(OUT / name), "wb") as file:
            file.setparams((1, 2, rate, 0, "NONE", ""))
            file.writeframes((np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes())

    t = np.arange(int(rate * 0.16)) / rate
    hiss = random.standard_normal(t.size)
    write("shot.wav", (np.sin(2 * np.pi * (1500 * t - 3600 * t * t)) * 0.35 + hiss * 0.12) * np.exp(-t * 22))
    t = np.arange(int(rate * 0.24)) / rate
    hiss = np.convolve(random.standard_normal(t.size), np.ones(6) / 6, "same")
    write("whoosh.wav", (hiss * 0.8 + np.sin(2 * np.pi * (260 * t + 900 * t * t)) * 0.2) * np.sin(np.pi * t / t[-1]) ** 1.5 * 0.6)


if __name__ == "__main__":
    webs()
    sounds()
    print("wrote the webs and sounds in", OUT)

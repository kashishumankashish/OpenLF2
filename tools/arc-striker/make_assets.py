#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 OpenLF2 contributors
"""Draws the placeholder art and sounds of mods/multiverse-pack/crafted/arc-striker. Needs Pillow and numpy.

Everything is drawn from the poses below; no picture or sound of the original game is used.
It overwrites assets/, also a sheet of your own:  python3 tools/arc-striker/make_assets.py
"""
import math
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pack_sprites import numbered  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "mods/multiverse-pack/crafted/arc-striker/assets"
CELL, PITCH, COLUMNS, ROWS, SCALE = 79, 80, 10, 8, 8
# Index 0 is pure black, which the game draws as transparent. Nothing else may be pure black.
PALETTE = [(0, 0, 0), (24, 20, 36), (104, 78, 168), (66, 50, 112), (226, 220, 204), (160, 152, 146),
           (52, 48, 70), (236, 104, 92), (70, 214, 240), (240, 252, 255), (30, 132, 196), (255, 170, 70)]
CLEAR, INK, SUIT, SUIT_FAR, BONE, BONE_FAR, JOINT, CORAL, CYAN, WHITE, BLUE, FLAME = range(12)


def point(origin, angle, length):
    """Angles in degrees: 0 is down, 90 forward (right), 180 up, -90 back."""
    a = math.radians(angle)
    return origin[0] + math.sin(a) * length, origin[1] + math.cos(a) * length


def figure(lean=4, near=(20, 70), far=(40, 90), leg=(12, -4), leg2=(-14, -18), hip=None, head=0, jets=0, pack=0,
           glow=0, tint=None):
    """One pose. lean: torso from upright, forward positive. near, far: arms; leg, leg2: legs (upper, lower angle).
    jets: length of the flames under the boots, pack: behind the backpack, glow: light at the cannons."""
    layers = Image.new("L", (CELL * SCALE, CELL * SCALE), CLEAR)
    draw = ImageDraw.Draw(layers)
    base = (38, 46)
    neck = point(base, 180 - lean, 17)
    knees = [point(base, upper, 10) for upper, _ in (leg2, leg)]
    feet = [point(knee, lower, 11) for knee, (_, lower) in zip(knees, (leg2, leg))]
    if hip is None:  # stand on the ground
        shift = (0, CELL - 4.5 - max(y for _, y in [base, neck, *knees, *feet]))
    else:
        shift = (hip[0] - base[0], hip[1] - base[1])

    def at(p):
        return (p[0] + shift[0]) * SCALE, (p[1] + shift[1]) * SCALE

    def limb(a, b, width, color):
        a, b, r = at(a), at(b), width * SCALE / 2
        draw.line([a, b], fill=color, width=int(width * SCALE))
        for x, y in (a, b):
            draw.ellipse([x - r, y - r, x + r, y + r], fill=color)

    def plate(origin, along, corners, color):
        """A polygon in a tilted frame: (forward, along) pairs."""
        draw.polygon([at(point(point(origin, along, up), along - 90 if side < 0 else along + 90, abs(side)))
                      for side, up in corners], fill=color)

    def flame(origin, angle, length):
        for size, reach, color in ((5, 1, BLUE), (3.4, 0.75, CYAN), (1.6, 0.5, WHITE)):
            tip = point(origin, angle, length * reach)
            limb(origin, tip, size * 0.7, color)
            limb(origin, origin, size, color)

    def arm(angles, suit, bone):
        shoulder = point(neck, -lean, 3)
        elbow = point(shoulder, angles[0], 8)
        limb(shoulder, elbow, 5, JOINT)
        plate(elbow, angles[1], [(-3, -2), (3, -2), (4.4, 6), (4, 12), (-4, 12), (-4.4, 6)], bone)  # cannon forearm
        plate(elbow, angles[1], [(-4, 9), (4, 9), (4, 12), (-4, 12)], suit)
        muzzle = point(elbow, angles[1], 12.4)
        limb(muzzle, muzzle, 3.4, CYAN)
        if glow:
            limb(muzzle, muzzle, glow, BLUE)
            limb(muzzle, muzzle, glow * 0.75, CYAN)
            limb(muzzle, muzzle, glow * 0.45, WHITE)
        limb(shoulder, shoulder, 8.5, suit)

    def boot(index, lower, suit, bone):
        knee, foot = knees[index], feet[index]
        if jets:
            flame(point(foot, lower, 2), lower, jets)
        limb(base, knee, 6.5, JOINT)
        plate(knee, lower, [(-3, -2), (3.4, -3), (4, 9), (6.5, 12.5), (-4.4, 12.5), (-4.4, 8)], bone)
        plate(knee, lower, [(-4.4, 9.5), (5.4, 9.5), (6.5, 12.5), (-4.4, 12.5)], suit)

    if pack:
        flame(point(point(neck, -lean, 9), -90 - lean, 9), -90 - lean + 15, pack)
    arm(far, SUIT_FAR, BONE_FAR)
    boot(0, leg2[1], SUIT_FAR, BONE_FAR)
    # The backpack: a box with two fins.
    plate(neck, -lean, [(-5, 1), (-10, 2), (-15, -4), (-11, 13), (-5, 14)], JOINT)
    plate(neck, -lean, [(-9, 6), (-17, 3), (-12, 14)], CORAL)
    boot(1, leg[1], SUIT, BONE)
    plate(neck, -lean, [(-6.5, 0), (6, 0), (7.5, 6), (5, 17), (-5, 17), (-7, 6)], SUIT)
    plate(neck, -lean, [(-5, 13.5), (5.4, 13.5), (5, 17), (-5, 17)], BONE)
    plate(neck, -lean, [(1, 3), (6.7, 3), (6.9, 8), (3, 10)], BONE)
    # A wide, flat helmet with a visor all around and an antenna at the back.
    up = 180 - lean - head
    plate(neck, up, [(-6, -1), (6, -1), (8, 3), (7, 9), (4, 11), (-5, 11), (-8, 8), (-8, 3)], BONE)
    plate(neck, up, [(-8, 3.4), (8, 3.4), (7.6, 6.6), (-8, 6.6)], INK)
    plate(neck, up, [(-8.4, 4), (0, 4), (0, 6), (-8.3, 6)], CYAN)
    limb(point(point(neck, up, 9), up - 90, -6), point(point(neck, up, 16), up - 90, -9), 1.4, CORAL)
    arm(near, SUIT, BONE)

    # Shrink by the colour that covers most of each pixel, then outline.
    big = np.asarray(layers).reshape(CELL, SCALE, CELL, SCALE)
    small = np.stack([(big == i).sum(axis=(1, 3)) for i in range(len(PALETTE))]).argmax(axis=0).astype(np.uint8)
    body = (small != CLEAR) & (small < CYAN)
    border = np.zeros_like(body)
    border[1:] |= body[:-1]; border[:-1] |= body[1:]; border[:, 1:] |= body[:, :-1]; border[:, :-1] |= body[:, 1:]
    small[border & (small == CLEAR)] = INK
    yy, xx = np.mgrid[0:CELL, 0:CELL]
    if tint == "ice":
        block = (abs(xx - 39) + abs(yy - 44) * 0.75 < 42) & (abs(xx - 39) < 27) & (yy > 14) & (yy < 78)
        small[block & (small == CLEAR) & ((xx + yy) % 3 != 0)] = CYAN
        small[block & ((xx - yy) % 17 == 0)] = WHITE
    if tint == "fire":
        halo = border.copy()
        for step in range(1, 7):
            halo[:-step] |= body[step:]
        small[halo & (small <= INK)] = CORAL
        small[halo & ((xx * 7 + yy * 3) % 5 < 3) & (small == CORAL)] = FLAME
    return small


def air(**pose):
    pose.setdefault("hip", (39, 52))
    return figure(**pose)


def hover(**pose):
    """Just above the ground on short flames: how he walks and runs."""
    pose.setdefault("hip", (39, 47))
    pose.setdefault("jets", 6)
    return figure(**pose)


EMPTY = np.zeros((CELL, CELL), np.uint8)
CELLS = [
    # 0-3 idle, 4-7 walk (hovering), 8 guard, 9 guard broken
    figure(), figure(lean=5, near=(22, 74), far=(42, 94)), figure(lean=7, near=(24, 78), far=(44, 98)),
    figure(lean=5, near=(22, 72), far=(42, 92)),
    hover(lean=10, leg=(16, -14), leg2=(-6, -30)), hover(lean=11, leg=(18, -10), leg2=(-8, -34), hip=(39, 46), jets=7),
    hover(lean=12, leg=(16, -14), leg2=(-6, -30), jets=5), hover(lean=11, leg=(14, -18), leg2=(-4, -26), hip=(39, 48), jets=6),
    figure(lean=6, near=(62, 172), far=(78, 176), leg=(26, -6), leg2=(-24, -30)),
    figure(lean=-20, near=(110, 60), far=(-60, -20), leg=(20, 0), leg2=(-20, -30), head=-10),
    # 10-12 run (skimming), 13 brake, 14 crouch, 15-17 roll, 18-19 carrying something heavy
    hover(lean=48, leg=(-24, -50), leg2=(-40, -66), near=(-40, -30), far=(-20, -10), hip=(36, 50), jets=9, pack=6),
    hover(lean=50, leg=(-28, -54), leg2=(-42, -68), near=(-44, -34), far=(-24, -14), hip=(36, 49), jets=11, pack=8),
    hover(lean=49, leg=(-26, -52), leg2=(-41, -67), near=(-42, -32), far=(-22, -12), hip=(36, 51), jets=8, pack=5),
    figure(lean=-18, leg=(48, 30), leg2=(10, -50), near=(50, 80), far=(-50, -20)),
    figure(lean=26, leg=(75, -35), leg2=(20, -75), near=(10, 40), far=(-20, 20)),
    figure(lean=70, leg=(100, -20), leg2=(80, -40), near=(20, 80), far=(30, 90), head=30),
    figure(lean=165, leg=(150, 60), leg2=(130, 40), near=(-120, -30), far=(-110, -20), hip=(37, 44), head=40),
    figure(lean=-60, leg=(80, -10), leg2=(100, 10), near=(60, 100), far=(40, 90), head=30),
    figure(lean=0, near=(160, 182), far=(-160, 178)),
    figure(lean=4, leg=(26, 8), leg2=(-22, -34), near=(160, 182), far=(-160, 178)),
    # 20-22 jump, 23-24 dash forward / back, 25-26 air kick, 27 air guard, 28 pick up, 29 drink
    figure(lean=18, leg=(60, -30), leg2=(10, -60), near=(-40, -10), far=(-50, -20)),
    air(lean=8, leg=(20, -20), leg2=(-6, -30), near=(-30, 0), far=(-40, -10), jets=13),
    air(lean=4, leg=(26, -10), leg2=(-16, -36), near=(60, 40), far=(-70, -40), jets=4),
    air(lean=40, leg=(-20, -50), leg2=(-40, -66), near=(-40, -20), far=(70, 90), hip=(37, 50), jets=9, pack=6),
    air(lean=-20, leg=(50, 20), leg2=(20, -20), near=(60, 100), far=(-60, -20), jets=7),
    air(lean=-8, leg=(84, -40), leg2=(-10, -60), near=(-30, 20), far=(50, 110)),
    air(lean=-26, leg=(84, 86), leg2=(20, -60), near=(-60, -20), far=(50, 110), hip=(33, 52)),
    air(lean=10, leg=(70, -20), leg2=(50, -40), near=(62, 172), far=(78, 176)),
    figure(lean=56, leg=(60, -30), leg2=(-10, -50), near=(10, 20), far=(-20, 10)),
    figure(lean=-6, near=(80, 178), far=(20, 40), head=-14),
    # 30-31 left punch, 32-33 right punch, 34-36 finishing kick, 37-38 running strike, 39 swing or throw
    figure(lean=2, near=(-50, 70), far=(50, 110), leg=(20, -6), leg2=(-20, -30)),
    figure(lean=16, near=(86, 90), far=(20, 100), leg=(28, 0), leg2=(-28, -34)),
    figure(lean=2, near=(40, 110), far=(-50, 70), leg=(20, -6), leg2=(-20, -30)),
    figure(lean=18, near=(0, 90), far=(86, 90), leg=(28, 0), leg2=(-28, -34)),
    figure(lean=-6, leg=(80, -30), leg2=(0, -6), near=(40, 110), far=(-40, 20)),
    figure(lean=-26, leg=(96, 100), leg2=(4, -4), near=(-50, -10), far=(60, 110), hip=(33, 57)),
    figure(lean=-10, leg=(60, 0), leg2=(0, -10), near=(20, 90), far=(-20, 40)),
    hover(lean=36, leg=(-10, -40), leg2=(-30, -60), near=(-70, 10), far=(50, 110), hip=(36, 50), pack=5),
    hover(lean=44, leg=(-20, -46), leg2=(-40, -64), near=(88, 90), far=(-40, 0), hip=(33, 50), pack=8),
    figure(lean=18, near=(104, 95), far=(-40, 0), leg=(30, 2), leg2=(-28, -36)),
    # 40-41 bolt, 42-44 dash, 45-46 missiles, 47-49 slam, 50-52 boost
    figure(lean=-6, near=(-50, 60), far=(60, 80), leg=(20, -8), leg2=(-24, -32)),
    figure(lean=10, near=(88, 90), far=(-40, -10), leg=(32, 4), leg2=(-30, -36), glow=9),
    figure(lean=30, leg=(70, -36), leg2=(-10, -66), near=(-60, -30), far=(-40, -10), pack=5),
    air(lean=66, leg=(-50, -76), leg2=(-62, -84), near=(-50, -60), far=(100, 95), hip=(35, 48), jets=10, pack=6),
    air(lean=80, leg=(-76, -88), leg2=(-84, -92), near=(96, 92), far=(100, 94), hip=(31, 48), jets=11, pack=8),
    figure(lean=24, leg=(50, -20), leg2=(-10, -50), near=(20, 50), far=(30, 60)),
    figure(lean=34, leg=(56, -20), leg2=(-16, -56), near=(-20, 10), far=(0, 30), pack=8),
    figure(lean=-14, leg=(24, -4), leg2=(-20, -30), near=(168, 178), far=(-172, 176), glow=6),
    figure(lean=52, leg=(76, -30), leg2=(-4, -70), near=(20, 4), far=(36, 8), glow=8),
    figure(lean=34, leg=(66, -30), leg2=(0, -64), near=(16, 10), far=(30, 20)),
    figure(lean=20, leg=(70, -36), leg2=(16, -66), near=(-50, -30), far=(-60, -40), pack=4),
    air(lean=0, leg=(4, -4), leg2=(-6, -8), near=(-16, -4), far=(-24, -8), hip=(39, 44), jets=13),
    air(lean=6, leg=(16, -14), leg2=(-10, -28), near=(-40, -10), far=(50, 30), hip=(39, 48), jets=6),
    # 53-54 holding someone, 55 being held, 56-57 hurt from the front, 58 from behind, 59 dizzy
    figure(lean=10, near=(76, 96), far=(76, 104), leg=(24, -4), leg2=(-24, -30)),
    figure(lean=16, near=(76, 96), far=(76, 104), leg=(80, -10), leg2=(-10, -16)),
    figure(lean=-14, near=(-20, 10), far=(10, 20), leg=(14, -10), leg2=(-10, -20), head=20),
    figure(lean=-14, near=(50, 90), far=(-30, 10), head=-16),
    figure(lean=-26, near=(80, 40), far=(-60, -30), leg=(26, 4), leg2=(-10, -30), head=-20),
    figure(lean=30, near=(-40, 0), far=(60, 40), leg=(20, -10), leg2=(-20, -40), head=20),
    figure(lean=18, near=(4, 10), far=(-6, 4), leg=(20, -14), leg2=(-6, -30), head=30),
    # 60-63 falling on the back, 64-65 on the face, 66 lying on the back, 67 on the face, 68 frozen, 69 burning
    air(lean=-50, near=(100, 60), far=(120, 80), leg=(60, 30), leg2=(40, 10), hip=(42, 46)),
    air(lean=-85, near=(140, 120), far=(160, 130), leg=(100, 70), leg2=(80, 50), hip=(42, 48)),
    air(lean=-118, near=(-170, 170), far=(170, 150), leg=(130, 100), leg2=(110, 80), hip=(42, 44)),
    air(lean=-80, near=(-150, -120), far=(150, 120), leg=(80, 40), leg2=(110, 60), hip=(42, 60)),
    air(lean=60, near=(110, 130), far=(-20, 20), leg=(-50, -80), leg2=(-30, -60), hip=(36, 46)),
    air(lean=100, near=(80, 60), far=(100, 90), leg=(-100, -110), leg2=(-80, -90), hip=(38, 50)),
    figure(lean=-88, near=(-70, -90), far=(-100, -80), leg=(86, 90), leg2=(80, 94), hip=(40, 66)),
    figure(lean=88, near=(80, 90), far=(100, 80), leg=(-86, -90), leg2=(-80, -94), hip=(38, 69)),
    figure(lean=-6, near=(60, 120), far=(-50, -10), tint="ice"),
    figure(lean=-30, near=(110, 150), far=(-110, -150), leg=(40, 0), leg2=(-10, -50), tint="fire"),
    # 70-72 long beam: charging, firing (two), 73-74 hovering, 75-79 spare
    figure(lean=-10, near=(-10, 80), far=(0, 84), leg=(26, 0), leg2=(-28, -34), glow=7),
    figure(lean=12, near=(80, 90), far=(76, 90), leg=(40, 8), leg2=(-34, -40), glow=11, pack=4),
    figure(lean=9, near=(76, 90), far=(72, 90), leg=(40, 8), leg2=(-34, -40), glow=13, pack=6),
    air(lean=6, leg=(16, -10), leg2=(-10, -24), near=(40, 50), far=(-50, -20), hip=(39, 48), jets=8),
    air(lean=7, leg=(16, -12), leg2=(-10, -26), near=(42, 54), far=(-52, -22), hip=(39, 48), jets=11),
    EMPTY, EMPTY, EMPTY, EMPTY, EMPTY,
]


def save(name, pixels):
    image = Image.fromarray(pixels.astype(np.uint8), "P")
    flat = [channel for color in PALETTE for channel in color]
    image.putpalette(flat + [0] * (768 - len(flat)))
    image.save(OUT / name)


def fighter_sheet():
    assert len(CELLS) == COLUMNS * ROWS, len(CELLS)
    sheet = np.zeros((ROWS * PITCH, COLUMNS * PITCH), np.uint8)
    for index, cell in enumerate(CELLS):
        top, left = index // COLUMNS * PITCH, index % COLUMNS * PITCH
        sheet[top:top + CELL, left:left + CELL] = cell
    save("fighter.bmp", sheet)
    numbered(Image.open(OUT / "fighter.bmp").convert("RGB"), COLUMNS, ROWS).quantize(32).save(
        OUT.parent / "SPRITES_GRID.png")


def portraits():
    yy, xx = np.mgrid[0:120, 0:120]
    big = np.full((120, 120), JOINT)
    big[(yy // 6 + xx // 40) % 4 == 0] = SUIT_FAR
    big[(xx > 12) & (xx < 34) & (yy > 60 - (xx - 12) * 0.9)] = CORAL                           # a fin of the backpack
    big[(yy > 84) & (abs(xx - 60) < 30 + (yy - 84) * 1.2)] = SUIT
    big[(yy > 88) & (abs(xx - 60) < 14)] = BONE
    big[(abs(xx - 30 + (yy - 14) * 0.2) < 2) & (yy > 6) & (yy < 40)] = CORAL                   # antenna
    helmet = (abs(xx - 62) < 40 - np.clip(36 - yy, 0, 40) * 0.9 - np.clip(yy - 72, 0, 40) * 0.9) & (yy > 20) & (yy < 88)
    rim = helmet & ~((abs(xx - 62) < 37 - np.clip(36 - yy, 0, 40) * 0.9 - np.clip(yy - 72, 0, 40) * 0.9) & (yy > 23) & (yy < 85))
    big[helmet] = BONE
    big[helmet & (xx < 36)] = BONE_FAR
    big[rim] = INK
    big[helmet & (yy > 44) & (yy < 63)] = INK
    big[helmet & (yy > 48) & (yy < 59) & (xx > 40)] = CYAN
    big[helmet & (yy > 50) & (yy < 53) & (xx > 48) & (xx < 88)] = WHITE
    for x in (54, 62, 70, 78):
        big[(abs(xx - x) < 2) & (yy > 70) & (yy < 80)] = BONE_FAR
    big[(xx < 3) | (yy < 3) | (xx > 116) | (yy > 116)] = INK
    save("portrait.bmp", big)
    save("small.bmp", np.asarray(Image.fromarray(big.astype(np.uint8), "P").resize((40, 45), Image.NEAREST)))


def cells(name, width, height, pictures):
    """A row of pictures below each other, one empty pixel after each."""
    sheet = np.zeros((len(pictures) * (height + 1), width + 1), np.uint8)
    for index, picture in enumerate(pictures):
        sheet[index * (height + 1):index * (height + 1) + height, :width] = picture
    save(name, sheet)


def effects():
    yy, xx = np.mgrid[0:39, 0:59]

    def bolt(phase):
        cell = np.zeros((39, 59))
        for size, color in ((1, BLUE), (0.7, CYAN), (0.36, WHITE)):
            reach = np.where(xx > 44, 13, 40 + phase * 3) * size
            cell[((xx - 44) / reach) ** 2 + ((yy - 19) / (7 * size)) ** 2 < 1] = color
        return cell

    def burst(radius):
        cell, far = np.zeros((39, 59)), np.hypot(xx - 29, yy - 19)
        angle = np.arctan2(yy - 19, xx - 29)
        edge = radius * (0.75 + 0.25 * np.cos(angle * 7 + radius))
        cell[far < edge], cell[far < edge * 0.7], cell[far < edge * 0.35] = BLUE, CYAN, WHITE
        cell[far < radius - 13] = CLEAR
        return cell

    cells("arc_bolt.bmp", 59, 39, [bolt(0), bolt(1), burst(12), burst(18)])

    def missile(phase):
        cell = np.zeros((19, 39))
        y, x = np.mgrid[0:19, 0:39]
        cell[(abs(y - 9) < (x - 2 - phase * 3) * 0.3) & (x < 13)] = FLAME
        cell[(abs(y - 9) < (x - 6) * 0.25) & (x < 13)] = WHITE
        cell[(abs(y - 9) < 4) & (x >= 13) & (x < 31)] = INK
        cell[(abs(y - 9) < 3) & (x >= 14) & (x < 28)] = BONE
        cell[(abs(y - 9) < (36 - x) * 0.45) & (x >= 28)] = CORAL
        cell[(abs(y - 9) < 7 - (x - 13) * 0.6) & (x >= 12) & (x < 18) & (abs(y - 9) > 2)] = SUIT
        return cell

    def smoke(radius):
        y, x = np.mgrid[0:19, 0:39]
        cell, far = np.zeros((19, 39)), np.hypot(x - 19, (y - 9) * 1.1)
        cell[far < radius], cell[far < radius * 0.7], cell[far < radius * 0.35] = CORAL, FLAME, WHITE
        return cell

    cells("arc_missile.bmp", 39, 19, [missile(0), missile(1), smoke(8), smoke(10)])

    def shockwave(radius):
        y, x = np.mgrid[0:59, 0:199]
        cell, ring = np.zeros((59, 199)), np.hypot((x - 99) / radius, (y - 44) / (radius * 0.14))
        spikes = (y > 44 - (10 + 22 * np.abs(np.sin(x * 0.45))) * (1 - np.abs(np.abs(x - 99) - radius * 0.8) / 16)) & (y < 46)
        cell[spikes & (np.abs(np.abs(x - 99) - radius * 0.8) < 16) & (np.abs(x - 99) < radius)] = CYAN
        cell[np.abs(ring - 0.88) < 0.14], cell[np.abs(ring - 0.88) < 0.06] = CYAN, WHITE
        return cell

    cells("arc_shockwave.bmp", 199, 59, [shockwave(40), shockwave(70), shockwave(98)])

    def beam(half, phase):
        y, x = np.mgrid[0:59, 0:599]
        cell = np.zeros((59, 599))
        width = half * np.minimum(1, 0.35 + x / 60) + np.sin(x / 9 + phase * 2.1) * half * 0.1
        width = width * np.sqrt(np.clip((599 - x) / half, 0, 1))
        far = np.abs(y - 29)
        cell[far < width], cell[far < width * 0.72], cell[far < width * 0.4] = BLUE, CYAN, WHITE
        return cell

    cells("arc_beam.bmp", 599, 59, [beam(6, 0), beam(22, 0), beam(25, 1), beam(10, 2)])

    def exhaust(length, size):
        y, x = np.mgrid[0:39, 0:79]
        cell, back = np.zeros((39, 79)), (78 - x) / length
        for part, color in ((1, BLUE), (0.66, CYAN), (0.3, WHITE)):
            cell[(np.abs(y - 19) < size * part * (1 - back / (0.4 + part * 0.6))) & (back < 1)] = color
        return cell

    def puff(spread):
        y, x = np.mgrid[0:39, 0:79]
        cell = np.zeros((39, 79))
        for side in (-1, 1):
            for step in range(3):
                far = np.hypot(x - 39 - side * (6 + step * spread), (y - 33 + step * 2) * 1.2)
                cell[(far < 8 - step * 1.6) & (y < 39)] = BONE_FAR
                cell[(far < 5 - step * 1.4)] = BONE
        return cell

    cells("arc_exhaust.bmp", 79, 39, [exhaust(50, 11), exhaust(76, 13), exhaust(34, 7), puff(7), puff(11)])


def sounds():
    rate, random = 22050, np.random.default_rng(11)

    def write(name, seconds, make):
        t = np.arange(int(rate * seconds)) / rate
        hiss = random.standard_normal(t.size)
        with wave.open(str(OUT / name), "wb") as file:
            file.setparams((1, 2, rate, 0, "NONE", ""))
            file.writeframes((np.clip(make(t, hiss), -1, 1) * 32767).astype("<i2").tobytes())

    def low(hiss, n):
        return np.convolve(hiss, np.ones(n) / n, "same") * math.sqrt(n)

    write("bolt.wav", 0.2, lambda t, h: np.sign(np.sin(2 * np.pi * (900 * t - 1700 * t * t))) * 0.2 * np.exp(-t * 18)
          + h * 0.05 * np.exp(-t * 30))
    write("jet.wav", 0.34, lambda t, h: low(h, 9) * 0.28 * np.sin(np.pi * t / t[-1]) ** 0.8)
    write("missile.wav", 0.28, lambda t, h: low(h, 4) * 0.25 * np.exp(-t * 9) * np.minimum(1, t * 60))
    write("slam.wav", 0.4, lambda t, h: np.sin(2 * np.pi * (95 * t - 70 * t * t)) * 0.7 * np.exp(-t * 9)
          + low(h, 14) * 0.25 * np.exp(-t * 16))
    write("beam.wav", 0.7, lambda t, h: (np.sin(2 * np.pi * 130 * t + 3 * np.sin(2 * np.pi * 31 * t)) * 0.4
          + low(h, 5) * 0.08) * np.minimum(1, t * 30) * np.minimum(1, (t[-1] - t) * 6))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    fighter_sheet()
    portraits()
    effects()
    sounds()
    print("wrote", ", ".join(sorted(path.name for path in OUT.iterdir())))

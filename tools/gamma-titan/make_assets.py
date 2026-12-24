#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 OpenLF2 contributors
"""Draws the placeholder art and sounds of mods/multiverse-pack/crafted/gamma-titan (Gamma Titan). Needs Pillow and numpy.

Everything is drawn from the poses below; no picture or sound of the original game is used.
It overwrites assets/, also a sheet of your own:  python3 tools/gamma-titan/make_assets.py
"""
import math
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pack_sprites import numbered  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "mods/multiverse-pack/crafted/gamma-titan/assets"
CELL, PITCH, COLUMNS, ROWS, SCALE = 99, 100, 10, 8, 6
SPARE = 20   # drawn left and right of a cell, to slide long poses back into it
SIZE = 1.13  # everything in figure() is this much larger than its numbers
# Index 0 is pure black, which the game draws as transparent. Nothing else may be pure black.
PALETTE = [(0, 0, 0), (22, 20, 30), (52, 74, 124), (34, 48, 86), (236, 224, 194), (192, 172, 140),
           (212, 122, 62), (150, 80, 44), (178, 164, 196), (250, 246, 232), (120, 200, 240), (255, 176, 64)]
CLEAR, INK, HIDE, HIDE_FAR, WOOL, WOOL_DARK, COPPER, COPPER_DARK, MUZZLE, WHITE, ICE, FLAME = range(12)


def point(origin, angle, length):
    """Angles in degrees: 0 is down, 90 forward (right), 180 up, -90 back."""
    a = math.radians(angle)
    return origin[0] + math.sin(a) * length, origin[1] + math.cos(a) * length


def figure(lean=16, near=(14, 34), far=(34, 60), leg=(14, -8), leg2=(-18, -14), hip=None, head=0, stone=None, tint=None):
    """One pose. lean: torso from upright, forward positive. near, far: arms; leg, leg2: legs (upper, lower angle).
    hip: where the hips are, None to stand on the ground. stone: size of a boulder at the near hand."""
    layers = Image.new("L", ((CELL + 2 * SPARE) * SCALE, CELL * SCALE), CLEAR)
    draw = ImageDraw.Draw(layers)
    base = (46, 60)
    neck = point(base, 180 - lean, 25)
    knees = [point(base, upper, 10) for upper, _ in (leg2, leg)]
    feet = [point(knee, lower, 10) for knee, (_, lower) in zip(knees, (leg2, leg))]
    if hip is None:
        shift = (2 - base[0] * (SIZE - 1), CELL - SIZE * (4.5 + max(y for _, y in [base, neck, *knees, *feet])))
    else:
        shift = (hip[0] + 1 - base[0] * SIZE, hip[1] - 3 - base[1] * SIZE)

    def at(p):
        return (p[0] * SIZE + shift[0] + SPARE) * SCALE, (p[1] * SIZE + shift[1]) * SCALE

    def limb(a, b, width, color, end=None):
        a, b, r, q = at(a), at(b), width * SIZE * SCALE / 2, (end or width) * SIZE * SCALE / 2
        turn = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2
        x, y = math.cos(turn), math.sin(turn)
        draw.polygon([(a[0] + x * r, a[1] + y * r), (b[0] + x * q, b[1] + y * q),
                      (b[0] - x * q, b[1] - y * q), (a[0] - x * r, a[1] - y * r)], fill=color)
        for (cx, cy), size in ((a, r), (b, q)):
            draw.ellipse([cx - size, cy - size, cx + size, cy + size], fill=color)

    def dot(p, width, color):
        limb(p, p, width, color)

    def arm(angles, hide, copper, side):
        shoulder = point(point(neck, -lean, 5), 90 - lean, side)
        elbow = point(shoulder, angles[0], 13)
        hand = point(elbow, angles[1], 13)
        limb(shoulder, elbow, 11, hide, 9)
        limb(elbow, hand, 9, hide, 10)
        limb(point(elbow, angles[1], 5), point(elbow, angles[1], 9), 11, copper)
        dot(hand, 11, hide)
        return shoulder, hand

    def hind(index, hide):
        limb(base, knees[index], 12, hide, 10)
        limb(knees[index], feet[index], 9, hide, 8)
        limb(feet[index], point(feet[index], 90, 3.5), 7, INK)

    arm(far, HIDE_FAR, COPPER_DARK, 5)
    hind(0, HIDE_FAR)
    tail = point(base, -70 - lean, 9)
    limb(base, tail, 3, HIDE_FAR)
    dot(point(tail, -40, 3), 5, WOOL_DARK)
    hind(1, HIDE)
    limb(base, point(neck, -lean, 4), 17, HIDE, 25)
    limb(point(base, 90 - lean, -6), point(base, 90 - lean, 6), 6, COPPER_DARK)
    # The mantle: tufts of wool over the shoulders and down the back.
    for along, across, size, color in ((13, -11, 9, WOOL_DARK), (8, -13, 11, WOOL_DARK), (2, -11, 13, WOOL),
                                       (-3, -5, 14, WOOL), (-3, 3, 13, WOOL), (3, 8, 9, WOOL_DARK)):
        dot(point(point(neck, -lean, along), 90 - lean, across), size, color)
    # A low head in front of the shoulders, with a horn that curves down and up again.
    up = 180 - lean - head
    skull = point(point(neck, up, 5), up - 90, 9)
    dot(skull, 14, HIDE)
    limb(skull, point(skull, up - 125, 7), 10, HIDE, 8)
    dot(point(skull, up - 118, 9), 7.5, MUZZLE)
    dot(point(skull, up - 105, 11.5), 1.8, INK)
    dot(point(skull, up, 6), 9, WOOL)
    dot(point(skull, up - 70, 3.5), 2.6, WHITE)
    dot(point(skull, up - 78, 4.2), 1.4, INK)
    horn = [point(skull, up + 20, 5), point(skull, up + 80, 9), point(skull, up + 125, 11), point(skull, up + 165, 13)]
    horn = [point(p, 180 - lean, 1) for p in horn]
    for a, b, width in zip(horn, horn[1:], (6, 5, 3.6)):
        limb(a, b, width, COPPER, width - 1.4)
    dot(horn[-1], 2.2, WHITE)
    shoulder, hand = arm(near, HIDE, COPPER, -4)
    dot(shoulder, 13, WOOL)
    if stone:
        place = point(hand, near[1], stone * 0.45)
        corners = [point(place, turn, stone * (0.5 if turn % 80 else 0.58)) for turn in range(10, 370, 40)]
        draw.polygon([at(p) for p in corners], fill=WOOL_DARK)
        limb(point(place, 200, stone * 0.2), point(place, 160, stone * 0.25), stone * 0.3, WOOL)

    # Shrink by the colour that covers most of each pixel, then outline.
    big = np.asarray(layers).reshape(CELL, SCALE, CELL + 2 * SPARE, SCALE)
    small = np.stack([(big == i).sum(axis=(1, 3)) for i in range(len(PALETTE))]).argmax(axis=0).astype(np.uint8)
    body = small != CLEAR
    border = np.zeros_like(body)
    border[1:] |= body[:-1]; border[:-1] |= body[1:]; border[:, 1:] |= body[:, :-1]; border[:, :-1] |= body[:, 1:]
    small[border & ~body] = INK
    used = np.flatnonzero((small != CLEAR).any(axis=0))
    left = min(max(SPARE, used[-1] + 2 - CELL), used[0] - 1)
    small, body, border = (part[:, left:left + CELL].copy() for part in (small, body, border))
    yy, xx = np.mgrid[0:CELL, 0:CELL]
    if tint == "ice":
        block = (abs(xx - 49) + abs(yy - 58) * 0.75 < 50) & (abs(xx - 49) < 36) & (yy > 16)
        small[block & (small == CLEAR) & ((xx + yy) % 3 != 0)] = ICE
        small[block & ((xx - yy) % 19 == 0)] = WHITE
    if tint == "fire":
        halo = border.copy()
        for step in range(1, 8):
            halo[:-step] |= body[step:]
        rim = halo & (small <= INK)
        small[rim] = COPPER
        small[rim & ((xx * 7 + yy * 3) % 5 < 3)] = FLAME
    return small


def air(**pose):
    pose.setdefault("hip", (47, 72))
    return figure(**pose)


EMPTY = np.zeros((CELL, CELL), np.uint8)
CELLS = [
    # 0-3 idle, 4-7 walk, 8 guard, 9 guard broken
    figure(), figure(lean=18, near=(15, 37), far=(35, 63)), figure(lean=20, near=(17, 40), far=(37, 66)),
    figure(lean=18, near=(15, 36), far=(35, 62)),
    figure(lean=20, leg=(30, 6), leg2=(-28, -34), near=(-22, 4), far=(44, 66)),
    figure(lean=18, leg=(12, -8), leg2=(-4, -46), near=(0, 22), far=(24, 48)),
    figure(lean=20, leg=(-28, -34), leg2=(30, 6), near=(40, 62), far=(-14, 10)),
    figure(lean=18, leg=(-4, -46), leg2=(12, -8), near=(22, 46), far=(6, 30)),
    figure(lean=10, near=(54, 158), far=(70, 166), leg=(26, -4), leg2=(-26, -28)),
    figure(lean=-16, near=(100, 60), far=(-60, -20), leg=(22, 2), leg2=(-20, -30), head=-10),
    # 10-12 run, 13 brake, 14 crouch, 15-17 roll, 18-19 carrying something heavy
    figure(lean=46, leg=(58, 0), leg2=(-46, -76), near=(-40, 10), far=(70, 110)),
    figure(lean=48, leg=(8, -50), leg2=(4, -26), near=(10, 60), far=(24, 70)),
    figure(lean=46, leg=(-46, -76), leg2=(58, 0), near=(64, 104), far=(-34, 14)),
    figure(lean=-8, leg=(50, 30), leg2=(12, -50), near=(50, 70), far=(-40, -20)),
    figure(lean=36, leg=(74, -34), leg2=(14, -72), near=(8, 26), far=(-10, 14)),
    figure(lean=80, leg=(100, -20), leg2=(80, -40), near=(20, 70), far=(30, 80), head=20),
    figure(lean=170, leg=(150, 70), leg2=(130, 50), near=(-120, -40), far=(-110, -30), hip=(46, 52), head=20),
    figure(lean=-50, leg=(80, -10), leg2=(100, 10), near=(60, 90), far=(40, 80), head=20),
    figure(lean=6, near=(150, 178), far=(172, 184)),
    figure(lean=10, leg=(28, 6), leg2=(-24, -36), near=(150, 178), far=(172, 184)),
    # 20-22 jump, 23-24 dash forward / back, 25-26 air kick, 27 air guard, 28 pick up, 29 drink
    figure(lean=30, leg=(66, -30), leg2=(10, -64), near=(-30, -4), far=(-40, -14)),
    air(lean=14, leg=(50, -20), leg2=(10, -50), near=(110, 150), far=(-60, -30)),
    air(lean=12, leg=(24, -10), leg2=(-16, -40), near=(80, 120), far=(-70, -50)),
    air(lean=50, leg=(-10, -50), leg2=(-40, -70), near=(80, 96), far=(-50, -30), hip=(44, 68)),
    air(lean=-10, leg=(54, 10), leg2=(10, -40), near=(60, 100), far=(-60, -30)),
    air(lean=0, leg=(80, -30), leg2=(-8, -60), near=(-30, 10), far=(50, 100)),
    air(lean=-16, leg=(84, 86), leg2=(20, -60), near=(-60, -20), far=(50, 100), hip=(42, 70)),
    air(lean=16, leg=(70, -20), leg2=(50, -40), near=(54, 158), far=(70, 166)),
    figure(lean=66, leg=(60, -30), leg2=(-10, -50), near=(4, 10), far=(-14, 6)),
    figure(lean=2, near=(74, 168), far=(20, 40), head=-14),
    # 30-31 left punch, 32-33 right punch, 34-36 finishing kick, 37-38 running strike, 39 swing or throw
    figure(lean=8, near=(-54, 40), far=(50, 90), leg=(22, -6), leg2=(-22, -30)),
    figure(lean=28, near=(80, 88), far=(10, 70), leg=(34, 0), leg2=(-32, -36)),
    figure(lean=10, near=(40, 90), far=(-54, 40), leg=(22, -6), leg2=(-22, -30)),
    figure(lean=30, near=(-10, 60), far=(82, 90), leg=(34, 0), leg2=(-32, -36)),
    figure(lean=0, leg=(80, -30), leg2=(0, -6), near=(40, 90), far=(-40, 0)),
    figure(lean=-18, leg=(92, 94), leg2=(4, -4), near=(-50, -10), far=(60, 100), hip=(41, 75)),
    figure(lean=0, leg=(60, 0), leg2=(0, -10), near=(20, 70), far=(-20, 20)),
    figure(lean=50, leg=(64, -10), leg2=(-40, -66), near=(-50, 10), far=(50, 90)),
    figure(lean=58, leg=(70, 0), leg2=(-46, -56), near=(84, 90), far=(-40, 0)),
    figure(lean=26, near=(98, 92), far=(-30, 0), leg=(32, 2), leg2=(-30, -36)),
    # 40-42 clap, 43-45 charge, 46-48 boulder, 49-52 leap
    figure(lean=-4, near=(-86, -70), far=(116, 130), leg=(28, 0), leg2=(-26, -32)),
    figure(lean=30, near=(80, 88), far=(74, 88), leg=(38, 4), leg2=(-34, -40)),
    figure(lean=26, near=(70, 80), far=(64, 80), leg=(38, 4), leg2=(-34, -40)),
    figure(lean=34, near=(-30, 60), far=(-40, 20), leg=(60, -20), leg2=(-20, -60)),
    figure(lean=64, near=(40, 150), far=(-40, 10), leg=(60, 0), leg2=(-48, -78), head=16),
    figure(lean=66, near=(40, 150), far=(-40, 10), leg=(-30, -72), leg2=(40, -20), head=16),
    figure(lean=62, near=(16, 8), far=(24, 14), leg=(64, -26), leg2=(-10, -52), stone=15),
    figure(lean=-6, near=(166, 180), far=(172, 186), leg=(24, 0), leg2=(-24, -30), hip=(46, 81), stone=20),
    figure(lean=36, near=(74, 84), far=(60, 78), leg=(40, 4), leg2=(-34, -40)),
    figure(lean=40, leg=(76, -36), leg2=(16, -74), near=(-50, -30), far=(-60, -40)),
    air(lean=24, leg=(-6, -30), leg2=(-24, -50), near=(150, 170), far=(140, 164), hip=(45, 68)),
    air(lean=34, leg=(70, -20), leg2=(40, -50), near=(160, 186), far=(150, 180), hip=(45, 64)),
    figure(lean=62, leg=(80, -30), leg2=(0, -70), near=(24, 10), far=(40, 16)),
    # 53-54 holding someone, 55 being held, 56-57 hurt from the front, 58 from behind, 59 dizzy
    figure(lean=16, near=(70, 88), far=(70, 96), leg=(26, -4), leg2=(-26, -30)),
    figure(lean=22, near=(70, 88), far=(70, 96), leg=(80, -10), leg2=(-10, -16)),
    figure(lean=-8, near=(-20, 10), far=(10, 20), leg=(14, -10), leg2=(-10, -20), head=20),
    figure(lean=-6, near=(50, 80), far=(-30, 0), head=-14),
    figure(lean=-22, near=(80, 40), far=(-60, -30), leg=(26, 4), leg2=(-10, -30), head=-16),
    figure(lean=40, near=(-40, -10), far=(60, 40), leg=(20, -10), leg2=(-20, -40), head=16),
    figure(lean=30, near=(4, 8), far=(-6, 4), leg=(20, -14), leg2=(-6, -30), head=26),
    # 60-63 falling on the back, 64-65 on the face, 66 lying on the back, 67 on the face, 68 frozen, 69 burning
    air(lean=-50, near=(100, 60), far=(120, 80), leg=(60, 30), leg2=(40, 10), hip=(54, 64)),
    air(lean=-85, near=(140, 120), far=(160, 130), leg=(100, 70), leg2=(80, 50), hip=(56, 62)),
    air(lean=-116, near=(-170, 170), far=(170, 150), leg=(130, 100), leg2=(110, 80), hip=(56, 54)),
    air(lean=-80, near=(-150, -120), far=(150, 120), leg=(80, 40), leg2=(110, 60), hip=(56, 74)),
    air(lean=60, near=(110, 130), far=(-20, 20), leg=(-50, -80), leg2=(-30, -60), hip=(38, 62)),
    air(lean=98, near=(80, 60), far=(100, 90), leg=(-100, -110), leg2=(-80, -90), hip=(36, 62)),
    figure(lean=-88, near=(-70, -90), far=(-100, -80), leg=(86, 90), leg2=(80, 94), hip=(56, 83)),
    figure(lean=90, near=(80, 90), far=(100, 80), leg=(-86, -90), leg2=(-80, -94), hip=(36, 80)),
    figure(lean=8, near=(60, 100), far=(-50, -10), tint="ice"),
    figure(lean=-20, near=(110, 150), far=(-110, -150), leg=(40, 0), leg2=(-10, -50), tint="fire"),
    # 70-72 ground pound, 73-79 spare
    figure(lean=-10, near=(164, 190), far=(176, 196), leg=(30, 0), leg2=(-28, -34), hip=(45, 78)),
    figure(lean=74, leg=(70, -26), leg2=(-24, -60), near=(20, 4), far=(34, 10)),
    figure(lean=48, leg=(60, -24), leg2=(-16, -56), near=(12, 14), far=(22, 20)),
    *[EMPTY] * 7,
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
    numbered(Image.open(OUT / "fighter.bmp").convert("RGB"), COLUMNS, ROWS, (PITCH, PITCH)).quantize(32).save(
        OUT.parent / "SPRITES_GRID.png")


def portraits():
    size = 480
    image = Image.new("L", (size, size), COPPER_DARK)
    draw = ImageDraw.Draw(image)

    def blob(x, y, w, h, color):
        draw.ellipse([(x - w / 2) * 4, (y - h / 2) * 4, (x + w / 2) * 4, (y + h / 2) * 4], fill=color)

    for x in range(-20, 140, 24):
        draw.polygon([(x * 4, 0), ((x + 10) * 4, 0), ((x - 20) * 4, size), ((x - 30) * 4, size)], fill=INK)
    for x, y, w in ((16, 104, 50), (46, 98, 54), (78, 98, 54), (106, 104, 50), (30, 116, 50), (92, 116, 50)):
        blob(x, y, w, w * 0.8, WOOL_DARK)
    for x, y, w in ((8, 114, 40), (60, 114, 60), (112, 114, 40)):
        blob(x, y, w, w * 0.7, WOOL)
    for side in (-1, 1):  # horns: down along the cheeks, then out and up
        path = [(60 + side * a, b) for a, b in ((12, 28), (32, 32), (44, 48), (50, 60), (55, 46))]
        for (a, b), (c, d), w in zip(path, path[1:], (17, 15, 11, 7)):
            for t in range(21):
                blob(a + (c - a) * t / 20, b + (d - b) * t / 20, w - t * 0.12, w - t * 0.12, COPPER)
        blob(*path[-1], 5, 6, WHITE)
        blob(60 + side * 31, 56, 16, 9, HIDE_FAR)
    blob(60, 58, 56, 62, HIDE)
    blob(60, 82, 40, 34, MUZZLE)
    for x, y, w in ((44, 30, 20), (60, 26, 26), (76, 30, 20), (52, 38, 18), (68, 38, 18)):
        blob(x, y, w, w, WOOL)
    for side in (-1, 1):
        blob(60 + side * 13, 57, 11, 8, WHITE)
        blob(60 + side * 11, 58, 5, 6, INK)
        draw.polygon([((60 + side * a) * 4, b * 4) for a, b in ((5, 55), (21, 48), (21, 52), (6, 58))], fill=INK)
        blob(60 + side * 8, 78, 7, 5, INK)
    draw.line([(49 * 4, 91 * 4), (71 * 4, 91 * 4)], fill=INK, width=8)
    draw.rectangle([0, 0, size - 1, size - 1], outline=INK, width=12)
    big = np.asarray(image)[2::4, 2::4]
    save("portrait.bmp", big)
    save("small.bmp", np.asarray(Image.fromarray(big, "L").resize((40, 45), Image.NEAREST)))


def cells(name, width, height, pictures):
    """Pictures below each other, one empty pixel after each."""
    sheet = np.zeros((len(pictures) * (height + 1), width + 1), np.uint8)
    for index, picture in enumerate(pictures):
        sheet[index * (height + 1):index * (height + 1) + height, :width] = picture
    save(name, sheet)


def effects():
    y, x = np.mgrid[0:99, 0:79]

    def wave_front(size, thick):
        cell = np.zeros((99, 79))
        far = np.hypot((x - 10) / 1.25, y - 56) - size
        arc = (np.abs(np.arctan2(y - 56, x - 10)) < 1.0)
        for reach, color in ((thick, WOOL_DARK), (thick * 0.65, WOOL), (thick * 0.3, WHITE)):
            cell[arc & (np.abs(far) < reach)] = color
        cell[arc & (np.abs(far + thick * 2.6) < thick * 0.35) & ((y // 4) % 3 != 0)] = WOOL
        return cell

    cells("clap_wave.bmp", 79, 99, [wave_front(24, 5), wave_front(34, 7), wave_front(43, 7), wave_front(46, 3)])

    y2, x2 = np.mgrid[0:59, 0:59]

    def boulder(turn):
        angle = np.arctan2(y2 - 29, x2 - 29) + turn
        edge = 22 + 2.2 * np.sign(np.sin(angle * 4)) + 1.5 * np.sin(angle * 7)
        far = np.hypot(x2 - 29, y2 - 29)
        cell = np.zeros((59, 59))
        cell[far < edge] = INK
        cell[far < edge - 1.6] = WOOL_DARK
        cell[(far < edge - 4) & (np.hypot(x2 - 23, y2 - 21) < 14)] = WOOL
        for start in (0.6, 2.7, 4.6):
            crack = np.abs(np.sin((angle - start) / 2 + np.sin(far / 4) * 0.12)) < 0.045
            cell[crack & (far > 6) & (far < edge - 2)] = COPPER_DARK
        return cell

    def rubble(spread):
        cell = np.zeros((59, 59))
        for index in range(11):
            angle = index * 2.4
            a, b = 29 + math.cos(angle) * spread * (0.5 + index % 3 * 0.25), 31 + math.sin(angle) * spread * (0.4 + index % 4 * 0.2)
            chunk = 6.5 - index % 4 - spread / 14
            far = np.abs(x2 - a) + np.abs(y2 - b)
            cell[far < chunk + 1.5], cell[far < chunk], cell[far < chunk - 3] = INK, WOOL_DARK, WOOL
        return cell

    cells("boulder.bmp", 59, 59, [boulder(0), boulder(math.pi / 2), boulder(math.pi), boulder(-math.pi / 2),
                                  rubble(16), rubble(27)])

    y3, x3 = np.mgrid[0:69, 0:279]

    def quake(radius, height):
        cell = np.zeros((69, 279))
        near = np.abs(x3 - 139)
        ring = np.hypot(near / radius, (y3 - 54) / (radius * 0.1))
        cell[np.abs(ring - 0.9) < 0.1], cell[np.abs(ring - 0.9) < 0.04] = WOOL_DARK, WOOL
        for index in range(9):  # slabs of ground thrown up
            place = (index - 4) / 4.6 * radius + 139
            tall = height * (0.55 + 0.45 * abs(math.sin(index * 2.1 + radius)))
            slab = (np.abs(x3 - place - (54 - y3) * (place - 139) / radius * 0.4) < 7 * np.clip((y3 - 54 + tall) / tall, 0, 1)) & (y3 < 56)
            cell[slab] = COPPER_DARK
            cell[slab & (x3 < place)] = COPPER
        return cell

    cells("quake.bmp", 279, 69, [quake(56, 26), quake(100, 44), quake(136, 30), quake(138, 10)])


def sounds():
    rate, random = 22050, np.random.default_rng(23)

    def write(name, seconds, make):
        t = np.arange(int(rate * seconds)) / rate
        hiss = random.standard_normal(t.size)
        with wave.open(str(OUT / name), "wb") as file:
            file.setparams((1, 2, rate, 0, "NONE", ""))
            file.writeframes((np.clip(make(t, hiss), -1, 1) * 32767).astype("<i2").tobytes())

    def low(hiss, n):
        return np.convolve(hiss, np.ones(n) / n, "same") * math.sqrt(n)

    write("clap.wav", 0.35, lambda t, h: h * 0.3 * np.exp(-t * 45) + low(h, 12) * 0.3 * np.exp(-t * 12))
    write("quake.wav", 0.55, lambda t, h: np.sin(2 * np.pi * (72 * t - 40 * t * t)) * 0.75 * np.exp(-t * 7)
          + low(h, 18) * 0.28 * np.exp(-t * 9))
    write("snort.wav", 0.3, lambda t, h: low(h, 7) * 0.26 * np.sin(np.pi * t / t[-1]) * (0.7 + 0.3 * np.sign(np.sin(2 * np.pi * 42 * t))))
    write("stone.wav", 0.4, lambda t, h: low(h, 5) * 0.32 * np.exp(-((t * 9) % 1) * 5) * np.exp(-t * 6))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    fighter_sheet()
    portraits()
    effects()
    sounds()
    print("wrote", ", ".join(sorted(path.name for path in OUT.iterdir())))

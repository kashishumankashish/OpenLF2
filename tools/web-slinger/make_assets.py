#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 OpenLF2 contributors
"""Draws the placeholder art and sounds of mods/multiverse-pack/crafted/web-slinger. Needs Pillow and numpy.

Everything is drawn from the poses below; no picture or sound of the original game is used.
Run it again after changing a pose:  python3 tools/web-slinger/make_assets.py
"""
import math
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[2] / "mods/multiverse-pack/crafted/web-slinger/assets"
CELL, PITCH, COLUMNS, ROWS, SCALE = 79, 80, 10, 7, 8
# Index 0 is pure black, which the game draws as transparent. Nothing else may be pure black.
PALETTE = [(0, 0, 0), (20, 26, 34), (28, 132, 128), (18, 88, 92), (62, 70, 92), (44, 50, 68),
           (240, 164, 48), (196, 118, 28), (232, 190, 156), (245, 250, 255), (150, 206, 240), (240, 110, 40)]
CLEAR, INK, JACKET, JACKET_FAR, LEGS, LEGS_FAR, SCARF, SCARF_FAR, SKIN, WHITE, ICE, FLAME = range(12)


def point(origin, angle, length):
    """Angles in degrees: 0 is down, 90 forward (right), 180 up, -90 back."""
    a = math.radians(angle)
    return origin[0] + math.sin(a) * length, origin[1] + math.cos(a) * length


def figure(lean=5, near_arm=(30, 100), far_arm=(50, 120), near_leg=(12, -6), far_leg=(-14, -20), hip=None, head=0,
           scarf=-100, tint=None):
    """One pose. lean: torso from upright, forward positive. Arms and legs: upper and lower limb angles."""
    layers = Image.new("L", (CELL * SCALE, CELL * SCALE), CLEAR)
    draw = ImageDraw.Draw(layers)
    base = (38, 46)
    neck = point(base, 180 - lean, 21)
    legs = [(point(base, a, 13), a, b) for a, b in (far_leg, near_leg)]
    feet = [point(knee, b, 14) for knee, _, b in legs]
    joints = [base, neck, point(neck, 180 - lean - head, 10)] + [k for k, _, _ in legs] + feet
    if hip is None:  # stand on the ground
        shift = (0, CELL - 5 - max(y for _, y in joints))
    else:
        shift = (hip[0] - base[0], hip[1] - base[1])

    def at(p):
        return (p[0] + shift[0]) * SCALE, (p[1] + shift[1]) * SCALE

    def limb(a, b, width, color):
        a, b, r = at(a), at(b), width * SCALE / 2
        draw.line([a, b], fill=color, width=int(width * SCALE))
        for x, y in (a, b):
            draw.ellipse([x - r, y - r, x + r, y + r], fill=color)

    def arm(angles, sleeve, wrap):
        shoulder = point(neck, -lean, 3)
        elbow = point(shoulder, angles[0], 10)
        hand = point(elbow, angles[1], 10)
        limb(shoulder, elbow, 5.5, sleeve)
        limb(elbow, hand, 4.5, sleeve)
        limb(point(elbow, angles[1], 7), hand, 5, wrap)

    def leg(index, color, wrap):
        knee, _, lower = legs[index]
        limb(base, knee, 7, color)
        limb(knee, feet[index], 5.5, color)
        limb(point(knee, lower, 11), feet[index], 6, wrap)
        limb(feet[index], point(feet[index], lower + 80, 4), 4.5, wrap)

    arm(far_arm, JACKET_FAR, SCARF_FAR)
    leg(0, LEGS_FAR, SCARF_FAR)
    tail = point(neck, scarf, 11)
    limb(neck, tail, 3.5, SCARF_FAR)
    limb(tail, point(tail, scarf + 25, 9), 2.5, SCARF_FAR)
    leg(1, LEGS, SCARF)
    limb(base, point(neck, -lean, 3), 11, JACKET)
    limb(point(base, 90 - lean, -4), point(base, 90 - lean, 4), 4, SCARF)
    skull = point(neck, 180 - lean - head, 7)
    limb(skull, skull, 13.5, JACKET)  # the hood, with a point at the back
    x, y = at(point(skull, 200 - lean - head, 0))
    peak = [at(point(skull, 180 - lean - head + side, dist)) for side, dist in ((-20, 6.5), (75, 6.5), (45, 12))]
    draw.polygon(peak, fill=JACKET)
    face = point(skull, 90 - lean - head, 3.5)
    limb(face, face, 7, SKIN)
    limb(point(neck, 90 - lean, -3), point(neck, 90 - lean, 4), 5, SCARF)
    arm(near_arm, JACKET, SCARF)

    # Shrink by the colour that covers most of each pixel, then outline.
    big = np.asarray(layers).reshape(CELL, SCALE, CELL, SCALE)
    cover = np.stack([(big == index).sum(axis=(1, 3)) for index in range(len(PALETTE))])
    small = cover.argmax(axis=0).astype(np.uint8)
    solid = small != CLEAR
    near = np.zeros_like(solid)
    near[1:] |= solid[:-1]; near[:-1] |= solid[1:]; near[:, 1:] |= solid[:, :-1]; near[:, :-1] |= solid[:, 1:]
    small[near & ~solid] = INK
    if tint == "ice":
        yy, xx = np.mgrid[0:CELL, 0:CELL]
        block = (abs(xx - 39) + abs(yy - 42) * 0.75 < 42) & (abs(xx - 39) < 27) & (yy > 8) & (yy < 78)
        small[block & (small == CLEAR) & ((xx + yy) % 3 != 0)] = ICE
        small[block & ((xx - yy) % 17 == 0)] = WHITE
    if tint == "fire":
        yy, xx = np.mgrid[0:CELL, 0:CELL]
        halo = near.copy()
        for step in range(1, 7):
            halo[:-step] |= solid[step:]
        flicker = (xx * 7 + yy * 3) % 5 < 3
        small[halo & (small <= INK) & flicker] = FLAME
        small[halo & (small <= INK)] = SCARF
    return small


def air(**pose):
    pose.setdefault("hip", (38, 48))
    return figure(**pose)


CELLS = [
    # 0-3 idle, 4-7 walk, 8 guard, 9 guard broken
    figure(), figure(lean=6, near_arm=(32, 104), far_arm=(52, 124)), figure(lean=8, near_arm=(34, 108), far_arm=(54, 128)),
    figure(lean=6, near_arm=(30, 102), far_arm=(50, 122)),
    figure(lean=6, near_leg=(28, 12), far_leg=(-24, -34), near_arm=(-20, 30), far_arm=(40, 90)),
    figure(lean=6, near_leg=(12, -4), far_leg=(-6, -50), near_arm=(0, 50), far_arm=(20, 70)),
    figure(lean=6, near_leg=(-24, -34), far_leg=(28, 12), near_arm=(40, 90), far_arm=(-20, 30)),
    figure(lean=6, near_leg=(-6, -50), far_leg=(12, -4), near_arm=(20, 70), far_arm=(0, 50)),
    figure(lean=-4, near_arm=(70, 170), far_arm=(80, 175), near_leg=(24, -8), far_leg=(-22, -30)),
    figure(lean=-22, near_arm=(110, 60), far_arm=(-60, -20), near_leg=(20, 0), far_leg=(-20, -30), head=-10),
    # 10-12 run, 13 brake, 14 crouch, 15-17 roll, 18-19 carrying something heavy
    figure(lean=32, near_leg=(60, -10), far_leg=(-40, -80), near_arm=(-50, 30), far_arm=(60, 140), scarf=-85),
    figure(lean=32, near_leg=(10, -60), far_leg=(5, -30), near_arm=(0, 80), far_arm=(10, 90), scarf=-80),
    figure(lean=32, near_leg=(-40, -80), far_leg=(60, -10), near_arm=(60, 140), far_arm=(-50, 30), scarf=-90),
    figure(lean=-18, near_leg=(48, 30), far_leg=(10, -50), near_arm=(50, 80), far_arm=(-50, -20), scarf=80),
    figure(lean=30, near_leg=(75, -35), far_leg=(20, -75), near_arm=(20, 60), far_arm=(-20, 30)),
    figure(lean=75, near_leg=(100, -20), far_leg=(80, -40), near_arm=(20, 80), far_arm=(30, 90), head=30),
    figure(lean=165, near_leg=(150, 60), far_leg=(130, 40), near_arm=(-120, -30), far_arm=(-110, -20), hip=(37, 40), head=40),
    figure(lean=-60, near_leg=(80, -10), far_leg=(100, 10), near_arm=(60, 100), far_arm=(40, 90), head=30),
    figure(lean=0, near_arm=(160, 185), far_arm=(-160, 175)),
    figure(lean=4, near_leg=(26, 8), far_leg=(-22, -34), near_arm=(160, 185), far_arm=(-160, 175)),
    # 20-22 jump, 23-24 dash forward / back, 25-26 air kick, 27 air guard, 28 pick up, 29 drink
    figure(lean=18, near_leg=(60, -30), far_leg=(10, -60), near_arm=(-40, -10), far_arm=(-50, -20)),
    air(lean=8, near_leg=(70, -30), far_leg=(20, -60), near_arm=(120, 160), far_arm=(-110, -150)),
    air(lean=4, near_leg=(20, -20), far_leg=(-20, -50), near_arm=(130, 170), far_arm=(-120, -170), scarf=-160),
    air(lean=40, near_leg=(40, -40), far_leg=(-50, -80), near_arm=(100, 110), far_arm=(-60, -40), scarf=-80),
    air(lean=-20, near_leg=(60, 0), far_leg=(-10, -60), near_arm=(60, 120), far_arm=(-80, -40), scarf=90),
    air(lean=-10, near_leg=(90, -40), far_leg=(-10, -70), near_arm=(-40, 20), far_arm=(60, 130)),
    air(lean=-28, near_leg=(84, 86), far_leg=(20, -70), near_arm=(-60, -20), far_arm=(60, 130), hip=(32, 50)),
    air(lean=10, near_leg=(80, -20), far_leg=(60, -40), near_arm=(70, 170), far_arm=(80, 175)),
    figure(lean=60, near_leg=(60, -30), far_leg=(-10, -50), near_arm=(10, 20), far_arm=(-20, 10)),
    figure(lean=-8, near_arm=(100, 200), far_arm=(20, 40), head=-14),
    # 30-31 left punch, 32-33 right punch, 34-36 finishing kick, 37-38 running strike, 39 swing or throw
    figure(lean=2, near_arm=(-40, 80), far_arm=(60, 130), near_leg=(20, -6), far_leg=(-20, -30)),
    figure(lean=16, near_arm=(88, 90), far_arm=(20, 110), near_leg=(28, 0), far_leg=(-28, -34)),
    figure(lean=2, near_arm=(40, 130), far_arm=(-40, 80), near_leg=(20, -6), far_leg=(-20, -30)),
    figure(lean=18, near_arm=(10, 110), far_arm=(88, 92), near_leg=(28, 0), far_leg=(-28, -34)),
    figure(lean=-6, near_leg=(80, -30), far_leg=(0, -6), near_arm=(40, 120), far_arm=(-40, 20)),
    figure(lean=-30, near_leg=(100, 104), far_leg=(4, -4), near_arm=(-50, -10), far_arm=(60, 120), hip=(32, 50)),
    figure(lean=-10, near_leg=(60, 0), far_leg=(0, -10), near_arm=(20, 100), far_arm=(-20, 40)),
    figure(lean=40, near_leg=(70, -50), far_leg=(-40, -60), near_arm=(-60, 20), far_arm=(60, 130), scarf=-85),
    figure(lean=46, near_leg=(80, -20), far_leg=(-46, -52), near_arm=(86, 88), far_arm=(-40, 10), scarf=-85),
    figure(lean=20, near_arm=(110, 95), far_arm=(-40, 0), near_leg=(30, 2), far_leg=(-28, -36)),
    # 40-41 Web Shot, 42 Web Zip wind-up, 43-44 Web Zip kick, 45-46 Web Yank, 47-49 Web Swing
    figure(lean=-8, near_arm=(-60, 40), far_arm=(80, 100), near_leg=(20, -8), far_leg=(-24, -32)),
    figure(lean=14, near_arm=(90, 90), far_arm=(-50, -20), near_leg=(34, 4), far_leg=(-30, -36)),
    figure(lean=36, near_leg=(76, -36), far_leg=(-20, -70), near_arm=(-60, -40), far_arm=(90, 95)),
    air(lean=-50, near_leg=(80, 60), far_leg=(50, -30), near_arm=(-70, -60), far_arm=(-80, -70), hip=(43, 46)),
    air(lean=-64, near_leg=(88, 88), far_leg=(60, -40), near_arm=(-80, -80), far_arm=(110, 120), hip=(45, 46), scarf=-60),
    figure(lean=10, near_arm=(92, 92), far_arm=(80, 95), near_leg=(34, 4), far_leg=(-30, -36)),
    figure(lean=-24, near_arm=(50, 120), far_arm=(60, 130), near_leg=(40, 16), far_leg=(-14, -40)),
    figure(lean=8, near_arm=(150, 160), far_arm=(-20, 20), near_leg=(50, -24), far_leg=(-10, -50)),
    air(lean=24, near_arm=(165, 170), far_arm=(150, 165), near_leg=(-20, -50), far_leg=(-40, -70), hip=(36, 50), scarf=-70),
    air(lean=-30, near_arm=(-140, -160), far_arm=(120, 150), near_leg=(80, 30), far_leg=(60, 0), hip=(38, 50), scarf=-130),
    # 50-52 Rising Uppercut, 53-54 holding someone, 55 being held, 56-57 hurt from the front, 58 from behind, 59 dizzy
    figure(lean=36, near_leg=(70, -40), far_leg=(-10, -60), near_arm=(0, 60), far_arm=(40, 120)),
    air(lean=0, near_arm=(172, 178), far_arm=(-30, 10), near_leg=(50, -40), far_leg=(-6, -20), hip=(38, 52), scarf=-20),
    air(lean=-14, near_arm=(-172, 176), far_arm=(-40, -10), near_leg=(30, -40), far_leg=(-20, -50), hip=(40, 52), scarf=-20),
    figure(lean=10, near_arm=(80, 100), far_arm=(80, 110), near_leg=(24, -4), far_leg=(-24, -30)),
    figure(lean=16, near_arm=(80, 100), far_arm=(80, 110), near_leg=(80, -10), far_leg=(-10, -16)),
    figure(lean=-14, near_arm=(-20, 10), far_arm=(10, 20), near_leg=(14, -10), far_leg=(-10, -20), head=20),
    figure(lean=-14, near_arm=(50, 90), far_arm=(-30, 10), head=-16),
    figure(lean=-28, near_arm=(80, 40), far_arm=(-60, -30), near_leg=(26, 4), far_leg=(-10, -30), head=-20),
    figure(lean=30, near_arm=(-40, 0), far_arm=(60, 40), near_leg=(20, -10), far_leg=(-20, -40), head=20),
    figure(lean=18, near_arm=(4, 10), far_arm=(-6, 4), near_leg=(20, -14), far_leg=(-6, -30), head=30),
    # 60-63 falling on the back, 64-65 falling on the face, 66 lying on the back, 67 lying on the face, 68 frozen, 69 burning
    air(lean=-50, near_arm=(100, 60), far_arm=(120, 80), near_leg=(60, 30), far_leg=(40, 10), hip=(42, 44)),
    air(lean=-85, near_arm=(140, 120), far_arm=(160, 130), near_leg=(100, 70), far_leg=(80, 50), hip=(42, 46)),
    air(lean=-118, near_arm=(-170, 170), far_arm=(170, 150), near_leg=(130, 100), far_leg=(110, 80), hip=(42, 42)),
    air(lean=-80, near_arm=(-150, -120), far_arm=(150, 120), near_leg=(80, 40), far_leg=(110, 60), hip=(42, 58)),
    air(lean=60, near_arm=(110, 130), far_arm=(-20, 20), near_leg=(-50, -80), far_leg=(-30, -60), hip=(34, 44)),
    air(lean=100, near_arm=(80, 60), far_arm=(100, 90), near_leg=(-100, -110), far_leg=(-80, -90), hip=(36, 48)),
    figure(lean=-88, near_arm=(-70, -90), far_arm=(-100, -80), near_leg=(86, 90), far_leg=(80, 94), hip=(40, 71)),
    figure(lean=88, near_arm=(80, 90), far_arm=(100, 80), near_leg=(-86, -90), far_leg=(-80, -94), hip=(38, 70)),
    figure(lean=-6, near_arm=(60, 130), far_arm=(-50, -10), tint="ice"),
    figure(lean=-30, near_arm=(110, 150), far_arm=(-110, -150), near_leg=(40, 0), far_leg=(-10, -50), tint="fire"),
]


def save(name, pixels):
    image = Image.fromarray(pixels, "P")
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


def portraits():
    big = np.zeros((120, 120), np.uint8)
    yy, xx = np.mgrid[0:120, 0:120]
    big[:] = LEGS_FAR
    big[(xx + yy) % 24 < 2] = LEGS
    big[(yy > 88) & (abs(xx - 60) < 24 + (yy - 88) * 1.3)] = JACKET          # shoulders
    hood = ((xx - 58) / 34) ** 2 + ((yy - 56) / 40) ** 2 < 1
    big[hood | ((yy < 40) & (xx < 60) & (xx - 18 > (yy - 6) * 0.2) & (yy > 14 - (xx - 24) * 0.1))] = JACKET
    big[((xx - 64) / 24) ** 2 + ((yy - 62) / 29) ** 2 < 1] = JACKET_FAR
    big[((xx - 66) / 20) ** 2 + ((yy - 62) / 25) ** 2 < 1] = SKIN
    big[(yy > 70) & (yy < 96) & (abs(xx - 62) < 27 - abs(yy - 82) * 0.4)] = SCARF
    big[(yy > 70) & (yy < 96) & (abs(xx - 62) < 27) & ((yy - 72) % 9 == 0) & (big == SCARF)] = SCARF_FAR
    for eye in (57, 76):
        big[(abs(xx - eye) < 5) & (abs(yy - 58) < 2)] = INK
        big[(abs(xx - eye) < 6) & (yy > 49) & (yy < 53)] = INK
    big[(xx < 3) | (yy < 3) | (xx > 116) | (yy > 116)] = INK
    save("portrait.bmp", big)
    save("small.bmp", np.asarray(Image.fromarray(big, "P").resize((40, 45), Image.NEAREST)))


def effects():
    # Four 39x39 cells: the shot in flight (two), the snare around whatever it hit (two).
    shot = np.zeros((40, 160), np.uint8)
    yy, xx = np.mgrid[0:39, 0:39]
    for index in range(2):
        ball = (xx - 27) ** 2 + (yy - 19) ** 2
        cell = np.zeros((39, 39), np.uint8)
        cell[ball < 40] = WHITE
        cell[(ball < 40) & ((xx + yy * (1 - 2 * index)) % 4 == 0)] = ICE
        for strand, reach in ((-4, 4), (0, 0), (4, 8)):
            wave_y = 19 + strand * (27 - xx) / 24 + np.sin((xx + index * 5) / 3.0)
            cell[(abs(yy - wave_y) < 0.7) & (xx < 24) & (xx > reach)] = WHITE
        shot[:39, index * 40:index * 40 + 39] = cell
    for index in range(2):
        cell = np.zeros((39, 39), np.uint8)
        for ring in range(4):  # loops of thread, seen from the side
            middle = 7 + ring * 8 + index
            loop = ((xx - 19) / (13 + 2 * index)) ** 2 + ((yy - middle) / 3.4) ** 2
            cell[abs(loop - 1) < 0.28] = WHITE if ring % 2 == index else ICE
        shot[:39, 80 + index * 40:80 + index * 40 + 39] = cell
    save("thread_shot.bmp", shot)

    # Three 199x9 cells below each other: short, middle and full length, starting at the left edge.
    line = np.zeros((30, 200), np.uint8)
    for index, length in enumerate((70, 135, 199)):
        for x in range(length):
            y = 4 + round(math.sin(x / 9.0) * 0.8)
            line[index * 10 + y, x] = WHITE
            line[index * 10 + y + 1, x] = ICE if x % 4 else WHITE
        line[index * 10 + 2:index * 10 + 8, max(0, length - 5):length] = WHITE
    save("thread_line.bmp", line)

    # Two 79x79 cells: a thread going up and forward from the lower left corner.
    rope = np.zeros((80, 160), np.uint8)
    yy, xx = np.mgrid[0:79, 0:79]
    for index, gap in enumerate((1, 3)):
        near = abs((78 - yy) - xx * 1.0)
        cell = np.zeros((79, 79), np.uint8)
        cell[(near < 1.1) & ((xx // 2) % gap == 0)] = WHITE
        cell[(near >= 1.1) & (near < 2.1) & ((xx // 2) % gap == 0)] = ICE
        rope[:79, index * 80:index * 80 + 79] = cell
    save("thread_rope.bmp", rope)


def numbered_grid():
    """SPRITES_GRID.png: the sheet with its cell borders and numbers, only for people."""
    sheet = Image.open(OUT / "fighter.bmp").convert("RGB")
    picture = Image.new("RGB", sheet.size, (74, 84, 74))
    solid = Image.fromarray((np.asarray(sheet).any(axis=2) * 255).astype(np.uint8))
    picture.paste(sheet, (0, 0), solid)
    draw = ImageDraw.Draw(picture)
    for index in range(COLUMNS * ROWS):
        left, top = index % COLUMNS * PITCH, index // COLUMNS * PITCH
        draw.rectangle([left, top, left + CELL, top + CELL], outline=(120, 132, 120))
        draw.text((left + 3, top + 1), str(index), fill=(255, 255, 255))
    picture.quantize(32).save(OUT.parent / "SPRITES_GRID.png", optimize=True)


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
    OUT.mkdir(parents=True, exist_ok=True)
    fighter_sheet()
    numbered_grid()
    portraits()
    effects()
    sounds()
    print("wrote", ", ".join(sorted(path.name for path in OUT.iterdir())))

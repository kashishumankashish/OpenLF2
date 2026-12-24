#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 OpenLF2 contributors
"""What the moves of Harry Potter show: bolts, a shield and a beast, all made of light. All of it is original and drawn by
this file. latecomers.py runs it with the rest; alone, it draws only these six pictures:

    python3 tools/multiverse-pack/wand_effects.py

Sizes and numbers of cells are those of mods/multiverse-pack/fighters/wand-duelist.lua; hit areas come from there and
from the size of a cell, so a picture can change here without a change to the fight. The game knows no half-transparent
pixels: a glow is made of a few solid tones, from a dark rim that shows on light ground to a heart that is nearly white.
"""
import math

import numpy as np
from PIL import Image

from hellfire_effects import Path, Picture
from newcomers import curve, save


def tones(*colors):
    return tuple(zip((0.05, 0.26, 0.46, 0.66, 0.86), colors))


RED, RED_RIM = tones((178, 14, 38), (228, 34, 46), (255, 88, 70), (255, 168, 138), (255, 240, 226)), (92, 8, 30)
BLUE, BLUE_RIM = tones((26, 70, 196), (40, 120, 240), (92, 180, 255), (172, 224, 255), (244, 252, 255)), (14, 26, 92)
GOLD, GOLD_RIM = tones((200, 122, 18), (240, 166, 30), (255, 206, 74), (255, 234, 146), (255, 253, 226)), (108, 58, 10)
VIOLET, VIOLET_RIM = tones((104, 56, 204), (150, 96, 240), (196, 152, 255), (228, 208, 255), (254, 250, 255)), (52, 20, 108)
SILVER, SILVER_RIM = tones((66, 108, 196), (108, 158, 230), (156, 204, 248), (206, 234, 255), (250, 254, 255)), (22, 38, 100)


def star(picture, x, y, size, colors, rim, turn=0.0, points=4, thin=0.3):
    """A spark with long points; its middle is lighter."""
    def draw(polygon):
        for share, color in ((1, colors[2][1]), (0.6, colors[4][1])):
            polygon([(x + math.sin(turn + k * math.pi / points) * size * share * (1 if k % 2 == 0 else thin),
                      y - math.cos(turn + k * math.pi / points) * size * share * (1 if k % 2 == 0 else thin)) for k in range(points * 2)], color)
    picture.shapes(draw, rim)


def around(x, y, wide, high, first=0.0, last=math.tau, steps=120):
    return [(x + math.cos(a) * wide, y + math.sin(a) * high) for a in np.linspace(first, last, steps)]


# ---- The six pictures --------------------------------------------------------------------------------------------

def quick_bolt():
    """A spear of red light, two cells in flight and one where it bursts. Its middle, 24, 19, starts at the tip of the wand."""
    pictures = []
    for phase in range(2):
        picture, flip = Picture(49, 39, 10 + phase), -1 if phase else 1
        for corners in ([(36, 0), (30, -7), (25, -3), (18, -10), (13, -4), (4, -8)], [(33, 0), (26, 6), (21, 3), (14, 10), (10, 4), (2, 6)]):
            line = Path([(x, 19 + y * flip) for x, y in corners])  # it crackles
            picture.streak([line.at(k * 0.5)[:2] for k in range(int(line.long * 2))], 3.4, 1, 0.78, 0.35)
        picture.burn(0, palette=RED, rim=RED_RIM)
        picture.streak([(38 - k * 0.5, 19) for k in range(70)], 10, 1, 1.25, 0.5)
        picture.streak([(48 - k * 0.5, 19) for k in range(21)], 1, 10, 1.25, 0)
        picture.burn(0.5, palette=RED, rim=RED_RIM)
        pictures.append(picture.image)
    picture = Picture(49, 39, 12)
    for k in range(10):
        a, far = k * math.tau / 10 + 0.2, (19, 13)[k % 2]
        picture.streak([(24 + math.cos(a) * far * t, 19 + math.sin(a) * far * t * 0.92) for t in np.linspace(0.1, 1, 30)], 8, 1, 1.0, 0.55)
    picture.warm(24, 19, 11, 1.35)
    for k in range(5):
        a = k * math.tau / 5 + 0.5
        picture.spark(24 + math.cos(a) * 20, 19 + math.sin(a) * 16, 1.4)
    picture.burn(0.6, palette=RED, rim=RED_RIM)
    save("fx-sharpnote", pictures + [picture.image])


def ride():
    """A stream of golden light that carries him, with wind behind it. His feet are at 79, 23 and the ground is at 47;
    in front of his legs there is nothing."""
    pictures = []
    for phase in range(3):
        picture, beat = Picture(159, 59, 20 + phase), phase / 3 * math.tau
        for number, (high, start, long, wave) in enumerate(((4, 50, 40, 1.6), (12, 57, 52, 2.0), (20, 58, 50, 2.0))):   # wind behind him
            shift = (phase * 5 + number * 7) % 15
            picture.streak([(start - shift - k, high + math.sin(k * 0.13 + beat + number) * wave) for k in range(long - shift + 4)], 4.6, 1, 0.86, 0.45)
        picture.burn(0.5, palette=GOLD, rim=GOLD_RIM)
        for up, thick in ((1, 7), (-1, 7)):                       # two ribbons that cross and cross again
            line = [(146 - k, 32 + up * math.sin(k * math.tau / 72 + beat) * (2 + 7 * min(1, k / 60))) for k in range(142)]
            picture.streak(line, thick, 1.4, 0.92, 0.5)
        picture.burn(0.6, 0.12, palette=GOLD, rim=GOLD_RIM)
        picture.streak([(150 - k, 30 + 2 * min(1, k / 40) + math.sin(k * 0.09 + beat) * 1.4) for k in range(144)], 14, 1, 1.25, 0.62)
        picture.streak(curve([(154, 28), (147, 23), (134, 21), (118, 24)], 12), 6, 1, 1.0, 0.5)                          # it parts at the front
        picture.streak(curve([(154, 31), (147, 38), (133, 42), (114, 41)], 12), 6, 1, 1.0, 0.5)
        picture.burn(0.6, palette=GOLD, rim=GOLD_RIM)
        for x, y, size in ((22, 26, 4), (48, 47, 3.6), (92, 48, 3.4), (8, 15, 3.4)):
            star(picture, x - phase * 5 + (15 if x - phase * 5 < 4 else 0), y, size - phase % 2 * 0.6, GOLD, GOLD_RIM)
        pictures.append(picture.image)
    save("fx-trombone", pictures)


def slow_bolt():
    """A round blue light with a star in it and two sparks that circle it, two cells in flight and one where it opens."""
    pictures = []
    for phase in range(2):
        picture = Picture(49, 39, 30 + phase)
        for up in (-1, 0, 1):
            picture.streak([(26 - k, 19 + up * (5 + k * 0.16) + math.sin(k * 0.34 + phase * math.pi) * 1.8) for k in range(23 - abs(up) * 5)], 6, 1, 0.8, 0.45)
        picture.burn(0.5, palette=BLUE, rim=BLUE_RIM)
        for half in range(2):                                     # the sparks, each with a tail along its way round
            a = (phase + 0.5) * math.pi / 2 + half * math.pi + 0.45
            picture.streak([(30 + math.cos(a - t) * 15, 19 + math.sin(a - t) * 15) for t in np.linspace(0, 1.2, 40)], 4.4, 1, 1.0, 0.5)
        picture.burn(0, palette=BLUE, rim=BLUE_RIM)
        picture.warm(30, 19, 10.6, 0.84)
        picture.burn(0.4, palette=BLUE, rim=BLUE_RIM)
        star(picture, 30, 19, 8.4, BLUE, None, phase * math.pi / 4)
        pictures.append(picture.image)
    picture = Picture(49, 39, 32)
    picture.streak(around(24, 19, 19, 15), 5, 5, 0.85, 0)
    picture.streak(around(24, 19, 11, 8.6), 3, 3, 0.7, 0)
    picture.burn(0.7, palette=BLUE, rim=BLUE_RIM)
    for k in range(5):
        a = k * math.tau / 5 - math.pi / 2
        star(picture, 24 + math.cos(a) * 18, 19 + math.sin(a) * 14, 4.4, BLUE, BLUE_RIM)
    star(picture, 24, 19, 9, BLUE, BLUE_RIM)
    save("fx-longrest", pictures + [picture.image])


def daze():
    """Stars that circle over a stunned head, whose top is just below the ring. Three stars and three cells: it goes round."""
    pictures = []
    for phase in range(3):
        picture = Picture(69, 29, 40)
        places = [((phase / 3 + k) * math.tau / 3 + 0.3) for k in range(3)]
        for front in (False, True):
            for a in places:                                      # each draws a thread of light behind it
                line = [(34 + math.cos(a - t) * 26, 16 + math.sin(a - t) * 7.4) for t in np.linspace(0, 1.75, 50)]
                line = [(x, y) if (y > 16) == front else None for x, y in line]
                for number, spot in enumerate(line):
                    if spot:
                        picture.warm(*spot, 1.9 - number * 0.022, 0.86 - number * 0.011)
            picture.burn(0, palette=BLUE, rim=BLUE_RIM)
            for a in sorted(places, key=math.sin):
                if (math.sin(a) > 0) == front:
                    star(picture, 34 + math.cos(a) * 26, 16 + math.sin(a) * 7.4, 6 + math.sin(a) * 1.3, GOLD, GOLD_RIM, thin=0.38)
        pictures.append(picture.image)
    save("fx-dizzynotes", pictures)


def tint(picture, x, y, wide, high):
    """What looks like coloured glass: single dots, closer together towards the edge, with the fight to be seen between."""
    rows, columns = np.indices((picture.height, picture.width))
    out = np.hypot((columns - x) / wide, (rows - y) / high)
    dots = (out < 1) & (((out > 0.86) & ((rows + columns) % 2 == 0)) | ((out > 0.7) & (rows % 2 == 0) & ((columns + rows) % 4 == 0))
                        | ((out > 0.5) & (rows % 4 == 0) & ((columns + rows) % 8 == 0)))
    colors = np.zeros((picture.height, picture.width, 4), np.uint8)
    colors[dots] = VIOLET[1][1] + (255,)
    picture.image.alpha_composite(Image.fromarray(colors, "RGBA"))


def shield():
    """A shield of light that opens around him and comes apart. He stands at 69 with his feet at 116 and is 75 high; the
    middle stays open, so that he can be seen through it."""
    pictures = []
    for phase in range(4):
        picture, size = Picture(139, 119, 50 + phase), (0.66, 0.9, 1, 1)[phase]
        wide, high = 65 * size, 54 * size
        y = 114 - high
        turn = phase * 0.42
        if phase < 3:
            tint(picture, 69, y, wide, high)
            for k in range(6):                                    # arcs that turn inside it
                a = turn + k * math.tau / 6
                picture.streak(around(69, y, wide * 0.84, high * 0.84, a, a + 0.62, 40), 2.4, 1.2, 0.62, 0.3)
            picture.burn(0, palette=VIOLET, rim=VIOLET_RIM)
            picture.streak(around(69, y, wide, high, steps=260), (12, 10, 8)[phase], (12, 10, 8)[phase], (1.1, 0.94, 0.86)[phase], 0)
            for k in range(12):                                   # and light that leaves it
                a = k * math.tau / 12 + turn
                tip = 1 + (0.16, 0.1, 0)[phase] * (1 if k % 2 else 0.6)
                if phase < 2 and math.sin(a) < 0.8:
                    picture.streak([(69 + math.cos(a) * wide * t, y + math.sin(a) * high * t) for t in np.linspace(1, tip + 0.06, 14)], 8, 1, 0.9, 0.5)
            picture.burn((1, 0.7, 0.4)[phase], palette=VIOLET, rim=VIOLET_RIM)
            shine = around(69, y, wide * 0.92, high * 0.92, math.pi * 1.1, math.pi * 1.42, 50)       # light on glass
            picture.streak(shine, 1.6, 3, 1.2, 0)
            picture.burn(0, palette=VIOLET, rim=None)
        else:
            for k in range(9):                                    # it breaks into pieces that drift on
                a = turn + k * math.tau / 9
                out = 1.0 if k % 2 else 0.93
                picture.streak(around(69, y, wide * out, high * out, a, a + (0.44 if k % 2 else 0.3), 40), 6, 1.4, 0.95, 0.4)
            picture.burn(0.8, palette=VIOLET, rim=VIOLET_RIM)
        for k in range(5 if phase else 0):
            a = k * math.tau / 5 - 1.2 + turn
            out = 1 if phase < 3 else 0.84
            star(picture, 69 + math.cos(a) * wide * out, y + math.sin(a) * high * out, (0, 7, 6, 5)[phase], VIOLET, VIOLET_RIM)
        pictures.append(picture.image)
    save("fx-soundwall", pictures)


def between(a, b, steps):
    return [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, steps)]


def beast():
    """A great shaggy beast of silver light with the curled horns of a ram and the hump of a bison, in a gallop. The
    ground is at 147."""
    # Hoof of the near and far foreleg, of the near and far hind leg, how high the body is, how far it dips forward.
    gallop = (((150, 143), (174, 134), (44, 136), (28, 126), 0, 3),         # lands on the forelegs
              ((118, 144), (136, 145), (74, 128), (58, 122), 2, 5),         # rolls over them
              ((112, 126), (128, 122), (98, 144), (80, 145), 1, 0),         # hind legs under the body
              ((172, 122), (190, 114), (50, 143), (32, 138), -5, -5))       # leaps off
    pictures = []

    def leg(picture, top, hoof, thick, bend):
        (x0, y0), (x1, y1) = top, hoof
        far = math.hypot(x1 - x0, y1 - y0)
        out = math.sqrt(max(0, 41 ** 2 - (far / 2) ** 2)) * bend            # the joint, so that the leg keeps its length
        knee = ((x0 + x1) / 2 - (y1 - y0) / far * out, (y0 + y1) / 2 + (x1 - x0) / far * out)
        picture.streak(between(top, knee, 26), thick, thick * 0.52, 0.72, 0)
        picture.streak(between(knee, hoof, 26)[:22], thick * 0.52, thick * 0.4, 0.72, 0)
        return x1, y1, math.atan2(y1 - knee[1], x1 - knee[0]) - math.pi / 2

    def hoof(picture, x, y, turn):
        turn = 0 if y > 141 else turn
        c, s = math.cos(turn), math.sin(turn)
        for color, corners in ((SILVER[4][1], [(-5, -5), (4.4, -5.6), (8, 3), (-6, 3)]), (SILVER[2][1], [(-5.6, -0.4), (6.4, -0.4), (8, 3), (-6, 3)])):
            picture.shapes(lambda polygon: polygon([(x + px * c - py * s, y + px * s + py * c) for px, py in corners], color),
                           SILVER_RIM if color == SILVER[4][1] else None)

    for phase, (fore, fore_far, hind, hind_far, up, dip) in enumerate(gallop):
        picture, beat = Picture(219, 149, 60 + phase), phase / 4 * math.tau
        rump, hump, head = (62, 74 + up - dip * 0.6), (122, 62 + up + dip * 0.4), (172, 78 + up + dip * 1.3)
        for k, (high, start, long) in enumerate(((-24, 58, 56), (-8, 48, 40), (12, 46, 46), (34, 20, 18))):         # light it leaves behind
            line = [(rump[0] - 62 + start - t * long, rump[1] + high + math.sin(t * 5 + beat + k * 1.9) * 4 * t) for t in np.linspace(-0.4, 1, 60)]
            picture.streak(line, 8, 1, 0.62, 0.35)
        picture.burn(0.8, palette=SILVER, rim=SILVER_RIM)
        for hx, hy in (fore, fore_far, hind, hind_far):           # and where a hoof strikes
            if hy > 141:
                for side in (-1, 1):
                    picture.streak([(hx + side * (6 + k), 146 - k * 0.5) for k in range(15)], 5, 1, 0.95, 0.4)
        picture.burn(0.3, palette=SILVER, rim=SILVER_RIM, ground=147)
        feet = [leg(picture, (hump[0] + 14, hump[1] + 22), fore_far, 21, -1), leg(picture, (rump[0] - 2, rump[1] + 10), hind_far, 23, 1)]
        picture.burn(0.7, 0.28, palette=SILVER, rim=SILVER_RIM)
        for foot in feet:
            hoof(picture, *foot)

        feet = [leg(picture, (rump[0] - 2, rump[1] + 6), hind, 30, 1), leg(picture, (hump[0] + 6, hump[1] + 24), fore, 25, -1)]     # the body
        waist = (90, (rump[1] + hump[1]) / 2 - 1)
        picture.streak(between(rump, waist, 20), 54, 48, 0.72, 0)
        picture.streak(between(waist, hump, 20), 48, 76, 0.72, 0)
        picture.streak(between((hump[0] + 10, hump[1] + 2), head, 30), 62, 40, 0.72, 0)
        picture.streak(curve([(rump[0] - 14, rump[1] - 12), (88, waist[1] - 14), (hump[0], hump[1] - 22)], 20), 14, 24, 0.94, 0)
        picture.warm(rump[0] - 4, rump[1] + 4, 14, 0.85)
        picture.burn(1.3, palette=SILVER, rim=SILVER_RIM)
        for foot in feet:
            hoof(picture, *foot)
        root = (rump[0] - 22, rump[1] - 12)                       # a tail like a small flame
        swing = math.sin(beat) * 5
        picture.streak(curve([root, (root[0] - 10, root[1] - 8), (root[0] - 20, root[1] - 6 + swing * 0.5)], 14), 6, 6, 0.8, 0)
        for side in (-1, 0, 1):
            picture.streak(curve([(root[0] - 17, root[1] - 7 + swing * 0.4), (root[0] - 27, root[1] - 8 + side * 6 + swing * 0.7), (root[0] - 37 + abs(side) * 5, root[1] - 9 + side * 9 + swing)], 14), 10, 1, 1.0, 0.5)
        picture.burn(0.5, palette=SILVER, rim=SILVER_RIM)

        for row, (count, long, light) in enumerate(((7, 40, 0.8), (6, 30, 1.0))):                                       # the mane blows back
            for k in range(count):
                t = (k + 0.5 * row) / (count - 1)
                x, y = hump[0] + 34 - row * 6 - 26 * abs(t - 0.4), hump[1] - 34 + row * 6 + t * 70
                wave = math.sin(beat + k * 1.3 + row) * 5
                back = long * (1.1 - 0.35 * t)
                picture.streak(curve([(x, y), (x - back * 0.5, y - 5 + wave * 0.5 + t * 6), (x - back, y - 4 + wave + t * 8)], 14), 15, 1, light, 0.5)
            picture.burn(0.7, palette=SILVER, rim=SILVER_RIM)

        x, y = head
        for k in range(4):                                        # beard
            picture.streak(curve([(x + 14 - k * 7, y + 14), (x + 8 - k * 7, y + 26 + k), (x - 4 - k * 8, y + 34 + 3 * math.sin(beat + k))], 12), 10, 1, 0.8, 0.45)
        picture.burn(0.6, palette=SILVER, rim=SILVER_RIM)
        picture.streak(curve([(x - 6, y - 6), (x + 14, y + 4), (x + 27, y + 15)], 16), 40, 19, 0.74, 0)
        picture.streak(curve([(x + 2, y - 18), (x + 18, y - 6), (x + 29, y + 8)], 16), 7, 6, 0.95, 0)
        picture.burn(0.6, palette=SILVER, rim=SILVER_RIM)
        turns = np.linspace(-0.85, -6.5, 90)                      # up from the brow, back, down and forward again
        horn = [(x - 9 + math.cos(a) * (21 + (a + 0.85) * 2.3), y - 2 + math.sin(a) * (21 + (a + 0.85) * 2.3)) for a in turns]
        picture.streak(horn, 14, 3, 1.1, 0.2)
        picture.burn(0, palette=SILVER, rim=SILVER_RIM)
        for k in range(8, 72, 8):                                 # its ridges
            (hx, hy), a, half = horn[k], turns[k], 6 * (1 - k / 115)
            picture.shapes(lambda polygon: polygon([(hx + math.cos(a) * half * d - math.sin(a) * w * 9, hy + math.sin(a) * half * d + math.cos(a) * w * 9)
                                                    for w, d in ((0.02, 1), (0.2, 0.95), (0.06, -0.8), (-0.06, -0.8))], SILVER[1][1]), None)

        def face(polygon):
            polygon([(x + 13, y + 1), (x + 22, y + 5), (x + 19, y + 8.6), (x + 14, y + 7)], SILVER_RIM)
            polygon([(x + 15, y + 3), (x + 19.4, y + 5), (x + 18, y + 7), (x + 15.4, y + 6)], (255, 255, 255))
            polygon([(x + 30, y + 13), (x + 33, y + 14), (x + 31, y + 17)], SILVER_RIM)
            polygon([(x + 20, y + 21), (x + 31, y + 21), (x + 31, y + 22.4), (x + 20, y + 22.4)], SILVER_RIM)
        picture.shapes(face, None)

        for k, (sx, sy) in enumerate(((22, 30), (58, 24), (96, 10), (12, 112))):
            star(picture, sx - (phase * 4) % 12, sy + phase % 2 * 2, 5.5 if (k + phase) % 2 else 3.6, SILVER, SILVER_RIM)
        pictures.append(picture.image)
    save("fx-brass-elephant", pictures)


def effects():
    quick_bolt()
    ride()
    slow_bolt()
    daze()
    shield()
    beast()


if __name__ == "__main__":
    effects()

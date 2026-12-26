#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 OpenLF2 contributors
"""The effects and sounds of Tolliver's moves (echo-ringer) and of the beast he becomes. All of it is original.
make_placeholders.py runs it with the rest; alone, it draws only this. The two of them are not here: they have art of their own, which
a stand-in must not replace.

    python3 tools/multiverse-pack/echo_ringer.py
"""
import math
import wave

import numpy as np

from make_placeholders import INK, OUT
from newcomers import WHITE, Cell, save

SCALE_LIGHT = (216, 170, 116)
SKIN = (240, 216, 184)
MINT, MINT_DARK = (124, 230, 198), (58, 164, 142)
BRASS, BRASS_DARK, BRASS_LIGHT = (232, 184, 84), (172, 122, 48), (255, 232, 160)
HIDE_DARK = (38, 48, 78)


# ---- Effects -----------------------------------------------------------------------------------------------------

NIGHT, DUSK, GLOW = (34, 40, 78), (74, 96, 168), (190, 250, 228)


def ring(cell, x, y, rx, ry, thick, color, gaps=0, turn=0.0):
    points = [(x + math.cos(k * math.tau / 60 + turn) * rx, y + math.sin(k * math.tau / 60 + turn) * ry) for k in range(61)]
    for start in range(60):
        if not gaps or start % (60 // gaps) < 60 // gaps * 0.7:
            cell.line(points[start:start + 2], thick, color)


def bell(cell, x, y, size, turn=0.0, body_color=BRASS, dark=BRASS_DARK, light=BRASS_LIGHT):
    """A bell whose middle is at x, y."""
    def at(px, py):
        c, n = math.cos(turn), math.sin(turn)
        return x + (px * c - py * n) * size, y + (px * n + py * c) * size
    cell.oval(*at(0, 0.98), size * 0.17, size * 0.17, dark)
    cell.poly([at(*p) for p in ((-0.95, 0.8), (-0.62, 0.3), (-0.52, -0.45), (-0.3, -0.8), (0.3, -0.8), (0.52, -0.45), (0.62, 0.3), (0.95, 0.8))], body_color)
    cell.poly([at(*p) for p in ((-0.95, 0.8), (-0.62, 0.3), (-0.52, -0.45), (-0.3, -0.8), (-0.14, -0.8), (-0.3, 0.3), (-0.5, 0.8))], dark)
    cell.poly([at(*p) for p in ((0.2, -0.66), (0.34, -0.6), (0.44, 0.3), (0.3, 0.36))], light)
    cell.line([at(-0.95, 0.8), at(0.95, 0.8)], size * 0.16, dark)
    cell.oval(*at(0, -0.92), size * 0.14, size * 0.14, dark)


def spark(cell, x, y, size, color, turn=0.0):
    cell.poly([(x + math.cos(turn + k * math.pi / 4) * size * (1 if k % 2 == 0 else 0.32), y + math.sin(turn + k * math.pi / 4) * size * (1 if k % 2 == 0 else 0.32))
               for k in range(8)], color)


def effects():
    drill = []
    for beat in range(3):                                                                        # a ringing bell, its mouth ahead
        cell = Cell(59, 59)
        for number, x in enumerate((38, 47, 55)):
            high = 12 + number * 6 + (beat + number) % 3 * 2
            cell.line([(x - abs(k) * 0.9, 29.5 + k * high / 6) for k in range(-6, 7)], 3.4 - number * 0.6, MINT if (beat + number) % 2 else BRASS_LIGHT)
        bell(cell, 20, 29.5, 17, -math.pi / 2 + (beat - 1) * 0.16)
        drill.append(cell.finished(0.9))
    save("fx-chime", drill)

    dropped = []
    for turn in (-0.5, 0.6, 2.1):
        cell = Cell(49, 49)
        bell(cell, 24.5, 24.5, 17, turn)
        dropped.append(cell.finished())
    cell = Cell(49, 49)
    bell(cell, 25, 33, 15, 1.35)
    for x, up in ((5, 40), (44, 41)):
        cell.line([(x, up), (x + (-3 if x < 20 else 3), up - 5)], 1.6, WHITE)
    dropped.append(cell.finished())
    save("fx-dropbell", dropped)

    rings = []
    for beat, far in enumerate((0.36, 0.64, 0.86, 0.97)):                                        # sound that goes round about
        cell = Cell(219, 109)
        ring(cell, 109.5, 60, 106 * far, 46 * far, 9 - beat * 1.8, DUSK, 0 if beat < 3 else 10)
        ring(cell, 109.5, 60, 101 * far, 43 * far, 5 - beat, MINT, 0 if beat < 2 else 10)
        if beat < 3:
            ring(cell, 109.5, 60, 70 * far, 29 * far, 3, BRASS, 10, beat * 0.3)
        for k in range(9):
            a = k * math.tau / 9 + beat * 0.2
            spark(cell, 109.5 + math.cos(a) * 88 * far, 58 + math.sin(a) * 36 * far - 6, 7 - beat, GLOW, a)
        rings.append(cell.finished(0.8))
    save("fx-tollring", rings)

    glows = []
    for beat in range(4):                                                                        # light that leaks from the beast
        cell = Cell(109, 109)
        for k in range(7):
            a = k * math.tau / 7 + beat * 0.45
            x, y = 54.5 + math.cos(a) * 42, 58 + math.sin(a) * 42
            bend = [(x, y), (x + math.cos(a + 1.1) * 6, y + math.sin(a + 1.1) * 6 - 4), (x + math.cos(a + 0.2) * 9, y + math.sin(a + 0.2) * 6 - 9)]
            cell.line(bend, 3.4, MINT if (k + beat) % 2 else BRASS, 0.8)
        glows.append(cell.finished(0.7))
    save("fx-tollglow", glows)

    marks = []
    for beat in range(3):                                                                        # two bright marks a blow leaves
        cell = Cell(69, 59)
        for number, color in enumerate((BRASS, MINT)):
            arc = [(16 + math.cos(-1.1 + k * 0.17) * (42 - number * 11), 30 + number * 3 + math.sin(-1.1 + k * 0.17) * (26 - number * 4)) for k in range(5 + beat * 4)]
            cell.line(arc, 1.2, color, 6.4 - beat * 1.4)
        marks.append(cell.finished(0.8))
    save("fx-hornmark", marks)

    chain = []
    for third in (1, 2, 3):                                                                      # a clapper on a chain
        cell, end = Cell(249, 39), 247 * third / 3
        for link in range(int((end - 30) // 11)):
            x = 6 + link * 11
            if link % 2:
                cell.line([(x - 5, 19.5), (x + 5, 19.5)], 3.2, BRASS_DARK)
            else:
                cell.oval(x, 19.5, 6.6, 4.6, BRASS)
                cell.oval(x, 19.5, 3.4, 1.8, BRASS_DARK)
        cell.line([(end - 34, 19.5), (end - 22, 19.5)], 5, BRASS_DARK, 9)
        cell.oval(end - 17, 19.5, 15, 15, HIDE_DARK)
        cell.oval(end - 18, 18, 12.4, 12, DUSK)
        cell.oval(end - 21, 13, 4.4, 3, GLOW)
        chain.append(cell.finished(1.1))
    save("fx-clapper", chain)

    fall = []
    for beat, (up, wide) in enumerate(((62, 0), (26, 0.4), (0, 1), (0, 1.25), (6, 1.4))):          # a bell as large as a cart
        cell = Cell(159, 139)
        if beat < 4:
            bell(cell, 79.5, 84 - up, 48 if beat < 4 else 40, 0, DUSK, NIGHT, GLOW)
            cell.line([(79.5, 70 - up), (84, 84 - up), (76, 96 - up), (83, 112 - up)], 3, MINT, 1.4)
        if beat < 2:
            for x in (44, 79, 114):
                cell.line([(x, 6), (x, 28 - beat * 10)], 1, WHITE, 3)
        if wide:
            for k in range(-4, 5):
                r = (8 if beat < 4 else 6) + 2 * math.sin(k * 2 + beat)
                cell.oval(79.5 + k * 13 * wide, 131 - (beat - 1) * abs(k) * 0.8, r, r * 0.66, SCALE_LIGHT if k % 2 else SKIN)
        fall.append(cell.finished())
    save("fx-greatbell", fall)

    bolts = []
    for beat in range(3):
        cell = Cell(169, 59)
        points = [(8 + k * 19, 30 + (12 - beat * 2) * (1 if (k + beat) % 2 else -1)) for k in range(9)]
        cell.line(points, 9 - beat * 2.6, BRASS, 2)
        cell.line(points, 4.6 - beat * 1.4, MINT, 1)
        for k in range(5):
            spark(cell, 18 + k * 33, 12 + (k * 17 + beat * 9) % 36, 5 - beat, GLOW, beat * 0.4)
        bolts.append(cell.finished(0.7))
    save("fx-boltmark", bolts)

    def heart(cell, x, y, r, beat):
        """The black bell of the last stroke, turning over as it rolls."""
        turn = beat * 0.9
        bell(cell, x, y, r, turn, NIGHT, INK, DUSK)
        c, n = math.cos(turn), math.sin(turn)
        crack = [(0, -0.6), (0.12, -0.3), (-0.12, 0), (0.14, 0.3), (0, 0.66)]
        cell.line([(x + (px * c - py * n) * r, y + (px * n + py * c) * r) for px, py in crack], r * 0.16, MINT, r * 0.08)

    seeds = []
    for beat, r in enumerate((8, 16, 24, 32)):
        cell = Cell(89, 89)
        for k in range(8):                                                                       # drawn in from around it
            a = k * math.tau / 8 + beat * 0.35
            cell.line([(44.5 + math.cos(a) * 42, 44.5 + math.sin(a) * 42), (44.5 + math.cos(a + 0.25) * (r + 4), 44.5 + math.sin(a + 0.25) * (r + 4))], 0.8, MINT if k % 2 else BRASS, 3)
        heart(cell, 44.5, 44.5, r, beat)
        seeds.append(cell.finished(0.8))
    save("fx-lastseed", seeds)
    strokes = []
    for beat in range(3):
        cell = Cell(99, 99)
        for k in range(5):
            cell.line([(46, 22 + k * 14), (4 + (k * 7 + beat * 9) % 18, 20 + k * 15)], 10, DUSK, 1.4)
        heart(cell, 54, 50, 40, beat)
        ring(cell, 54, 50, 43, 43, 2.4, BRASS, 6, beat * 0.5)
        strokes.append(cell.finished(0.9))
    save("fx-laststroke", strokes)
    bursts = []
    for beat, far in enumerate((0.5, 0.82, 1, 1, 0.9)):
        cell = Cell(219, 159)
        if beat < 4:
            for k in range(14):
                a = k * math.tau / 14 + 0.1
                out = far * (1 if k % 2 else 0.8)
                cell.line([(109.5, 96), (109.5 + math.cos(a) * 104 * out, 92 + math.sin(a) * 62 * out)], 26 - beat * 5, DUSK if k % 2 else NIGHT, 3)
        if beat < 3:
            cell.oval(109.5, 94, 62 * far, 46 * far, NIGHT)
            cell.oval(109.5, 94, 48 * far, 36 * far, MINT_DARK if beat else MINT)
            cell.oval(109.5, 94, 30 * far, 22 * far, GLOW)
        ring(cell, 109.5, 94, 100 * far, 58 * far, 6 - beat, BRASS, 0 if beat < 2 else 10, beat * 0.2)
        for k in range(10):
            a = k * math.tau / 10 + beat * 0.25
            spark(cell, 109.5 + math.cos(a) * 86 * far, 90 + math.sin(a) * 52 * far, 9 - beat * 1.4, GLOW if k % 2 else BRASS_LIGHT, a)
        bursts.append(cell.finished(0.9))
    save("fx-lastburst", bursts)


# ---- Sounds ------------------------------------------------------------------------------------------------------

def sounds():
    rate, random = 22050, np.random.default_rng(411)

    def write(name, seconds, peak, make):
        t = np.arange(int(rate * seconds)) / rate
        sound = make(t, random.standard_normal(t.size))
        sound = sound * np.minimum(1, t * 500) * np.minimum(1, (t[-1] - t) * 60)
        sound = (sound - sound.mean()) * peak / np.abs(sound - sound.mean()).max()
        with wave.open(str(OUT / f"{name}.wav"), "wb") as file:
            file.setparams((1, 2, rate, 0, "NONE", ""))
            file.writeframes((sound * 32767).astype("<i2").tobytes())

    def soft(hiss, n):
        return np.convolve(hiss, np.ones(n) / n, "same") * math.sqrt(n)

    def tone(t, start, slope=0.0):
        return np.sin(2 * np.pi * (start * t + slope * t * t))

    def struck(t, base, fade):                                                                  # the partials of a bell
        return sum(tone(t, base * part) * loud * np.exp(-t * fade * speed)
                   for part, loud, speed in ((0.5, 0.5, 0.7), (1, 1, 1), (1.19, 0.6, 1.3), (1.5, 0.4, 1.6), (2, 0.5, 2), (2.74, 0.25, 3)))

    write("fx-hum", 0.5, 0.34, lambda t, h: (tone(t, 210, 260) + tone(t, 316, 390) * 0.5) * (0.7 + 0.3 * tone(t, 22)) * np.minimum(1, t * 4))
    write("fx-clatter", 0.4, 0.4, lambda t, h: struck(t, 640, 12) + np.roll(struck(t, 880, 20), 1500) * 0.6 + soft(h, 4) * 0.3 * np.exp(-t * 40))
    write("fx-toll", 1.2, 0.62, lambda t, h: struck(t, 130, 2.6) + soft(h, 20) * 0.2 * np.exp(-t * 24))
    write("fx-bellow", 1.0, 0.6, lambda t, h: np.tanh((tone(t, 92, -22) + tone(t, 61, -12) + soft(h, 12) * 0.5) * 2.4) * (0.75 + 0.25 * tone(t, 31))
          * np.sin(np.pi * np.minimum(1, t / t[-1]) ** 0.6))
    write("fx-crackle", 0.36, 0.2, lambda t, h: h * (np.abs(soft(h, 90)) > 0.9) * np.exp(-t * 5) + soft(h, 60) * 0.1)
    write("fx-swell", 1.5, 0.6, lambda t, h: (tone(t, 34, 12) + tone(t, 51, 18) * 0.6 + tone(t, 68, 60) * 0.4 + soft(h, 40) * 0.16) * (t / t[-1]) ** 1.3)


def make():
    effects()
    sounds()


if __name__ == "__main__":
    make()

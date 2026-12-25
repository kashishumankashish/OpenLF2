#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 OpenLF2 contributors
"""The effects and sounds of off-duty-hero's moves: fists, moved air, moved ground. All of it is original.
make_placeholders.py runs it with the rest; alone, it draws only this. He himself and the close-up of his face are not here:
they have art of their own, which a stand-in must not replace.

    python3 tools/multiverse-pack/off_duty_hero.py
"""
import math
import wave

import numpy as np

from make_placeholders import OUT
from newcomers import WHITE, Cell, save

# ---- Effects -----------------------------------------------------------------------------------------------------

AIR, AIR_LIGHT, AIR_DARK = (196, 224, 236), (240, 250, 255), (128, 172, 196)
STONE, STONE_LIGHT, STONE_DARK = (150, 138, 128), (200, 188, 172), (98, 88, 86)
DUST, DUST_LIGHT = (206, 188, 160), (236, 224, 202)


def rock(cell, x, y, size, turn):
    corners = [(math.cos(turn + k * 1.05) * size * (1 + 0.24 * math.sin(k * 2.3 + turn)),
                math.sin(turn + k * 1.05) * size * (0.82 + 0.2 * math.cos(k * 1.7 + turn))) for k in range(6)]
    cell.poly([(x + a, y + b) for a, b in corners], STONE)
    cell.poly([(x + corners[k][0] * 0.96, y + corners[k][1] * 0.96) for k in (3, 4, 5)] + [(x, y)], STONE_LIGHT)
    cell.poly([(x + corners[k][0] * 0.96, y + corners[k][1] * 0.96) for k in (0, 1, 2)] + [(x, y)], STONE_DARK)


def effects():
    def bow(cell, x, y, high, deep, thick, color, shift=0.0):
        """A crescent whose back is at x and whose tips are thin."""
        front = [(x + shift + math.cos(k * math.pi / 24 - math.pi / 2) * deep, y + math.sin(k * math.pi / 24 - math.pi / 2) * high) for k in range(25)]
        back = [(x + shift + math.cos(k * math.pi / 24 - math.pi / 2) * (deep - thick), y + math.sin(k * math.pi / 24 - math.pi / 2) * high) for k in range(25)]
        cell.poly(front + back[::-1], color)

    fists = []
    for beat in range(3):                                                                        # knuckles that are gone at once
        cell = Cell(119, 69)
        for number in range(7):
            x, y = 40 + (number * 31 + beat * 23) % 70, 10 + (number * 8 + beat * 5) % 50
            cell.poly([(x - 36, y), (x, y - 6), (x, y + 6)], AIR)
            cell.oval(x, y, 8, 6.8, WHITE)
            for k in range(3):
                cell.line([(x + 2, y - 3.6 + k * 3.4), (x + 6.6, y - 3.6 + k * 3.4)], 0.8, AIR_DARK)
        fists.append(cell.finished())
    save("fx-knuckles", fists)

    gusts = []
    for beat in range(2):                                                                        # a bow of air
        cell = Cell(59, 59)
        bow(cell, 20, 29, 27, 34, 20, AIR_DARK)
        bow(cell, 20, 29, 25, 32, 14, AIR)
        bow(cell, 20, 29, 21, 30, 6, AIR_LIGHT)
        for y, start in ((17, 4), (29, 0), (41, 7)):
            cell.line([(start + beat * 6, y), (start + 20 + beat * 6, y)], 0.8, AIR_LIGHT, 3)
        gusts.append(cell.finished(0.8))
    cell = Cell(59, 59)
    for k in range(8):
        a = k * math.tau / 8 + 0.2
        cell.line([(29 + math.cos(a) * 12, 29 + math.sin(a) * 12), (29 + math.cos(a) * 24, 29 + math.sin(a) * 24)], 6, AIR, 1.4)
    gusts.append(cell.finished(0.8))
    save("fx-gust", gusts)

    slabs = []
    for beat, (high, wide) in enumerate(((0.45, 0.7), (1, 0.9), (0.86, 1.1), (0.4, 1.25))):           # the floor bursts up
        cell = Cell(99, 119)
        ground = 113
        for number, (x, tall, size) in enumerate(((-26, 0.5, 9), (-12, 0.86, 12), (4, 1, 14), (18, 0.72, 11), (30, 0.42, 8), (-2, 0.5, 9))):
            up = tall * high * 92
            if beat < 3:
                cell.line([(49 + x * wide * 0.7, ground), (49 + x * wide, ground - up * 0.8)], 9 - beat * 2.4, DUST, 4)
            rock(cell, 49 + x * wide, ground - up - 6, size * (0.86 if beat == 3 else 1), number * 1.3 + beat * 0.7)
        for x in range(-36, 37, 12):
            r = 7 + 3 * math.sin(x * 0.9 + beat) + beat
            cell.oval(49 + x * min(1, 0.7 + beat * 0.12), ground - 3, r, r * 0.6, DUST_LIGHT if x % 24 else DUST)
        slabs.append(cell.finished())
    save("fx-upheaval", slabs)

    fronts = []
    for beat in range(3):                                                                        # a wall of air on the move
        cell = Cell(119, 149)
        bow(cell, 40, 76, 72, 70, 40, AIR_DARK)
        bow(cell, 40, 76, 69, 67, 28, AIR)
        bow(cell, 40, 76, 62, 64, 11, AIR_LIGHT)
        bow(cell, 22 - beat * 4, 76, 50, 46, 9, AIR_LIGHT)
        for number, y in enumerate((28, 50, 74, 98, 122)):
            start = 6 + (number * 17 + beat * 15) % 30
            cell.line([(start, y), (start + 38, y)], 1.2, AIR if number % 2 else AIR_LIGHT, 5)
        for number in range(6):
            r = 8 + 3 * math.sin(number * 2 + beat * 2)
            cell.oval(24 + number * 15, 141, r, r * 0.6, DUST if (number + beat) % 2 else DUST_LIGHT)
        fronts.append(cell.finished())
    save("fx-airwall", fronts)

    clouds = []
    for beat, (r, up) in enumerate(((9, 0), (15, 6), (19, 14), (13, 24))):
        cell = Cell(119, 79)
        for number, x in enumerate((-34, -18, 0, 17, 33)):
            size = r * (0.8 + 0.3 * math.sin(number * 2.1 + 1))
            cell.oval(59 + x * (0.7 + beat * 0.14), 72 - size * 0.7 - up * (0.6 + 0.4 * math.cos(number * 1.9)), size, size * 0.8, DUST)
            cell.oval(57 + x * (0.7 + beat * 0.14), 70 - size * 0.9 - up * (0.6 + 0.4 * math.cos(number * 1.9)), size * 0.6, size * 0.45, DUST_LIGHT)
        clouds.append(cell.finished())
    save("fx-dustcloud", clouds)


# ---- Sounds ------------------------------------------------------------------------------------------------------

def sounds():
    rate, random = 22050, np.random.default_rng(77)

    def write(name, seconds, peak, make):
        """peak: the loudest it gets, 1 would be all there is; nothing is cut off."""
        t = np.arange(int(rate * seconds)) / rate
        sound = make(t, random.standard_normal(t.size))
        sound = sound * np.minimum(1, t * 900) * np.minimum(1, (t[-1] - t) * 90)
        sound = sound - sound.mean()
        sound = sound * peak / np.abs(sound).max()
        with wave.open(str(OUT / f"{name}.wav"), "wb") as file:
            file.setparams((1, 2, rate, 0, "NONE", ""))
            file.writeframes((sound * 32767).astype("<i2").tobytes())

    def low(hiss, n):
        return np.convolve(hiss, np.ones(n) / n, "same") * math.sqrt(n)

    def tone(t, start, slope):
        return np.sin(2 * np.pi * (start * t + slope * t * t))

    write("fx-slap", 0.1, 0.5, lambda t, h: (h - low(h, 3) * 0.5) * np.exp(-t * 95) + tone(t, 320, -700) * 0.5 * np.exp(-t * 60))
    write("fx-thud", 0.2, 0.5, lambda t, h: tone(t, 84, -90) * np.exp(-t * 26) + low(h, 30) * 0.2 * np.exp(-t * 50))
    write("fx-flick", 0.24, 0.45, lambda t, h: low(h, 5) * np.sin(np.pi * np.minimum(1, t / t[-1]) ** 0.5) ** 2 + tone(t, 150, -180) * 0.7 * np.exp(-t * 24))
    write("fx-sonic", 1.1, 0.78, lambda t, h: tone(t, 58, -14) * np.exp(-t * 3.4) + tone(t, 116, -40) * 0.45 * np.exp(-t * 7)
          + low(h, 40) * 0.3 * np.exp(-t * 3) + low(h, 8) * 0.25 * np.exp(-t * 30))
    write("fx-rumble", 0.7, 0.62, lambda t, h: tone(t, 66, -20) * np.exp(-t * 5) + low(h, 26) * 0.5 * np.exp(-t * 4.4))
    write("fx-yawn", 0.9, 0.3, lambda t, h: (tone(t, 250, -80) + tone(t, 500, -160) * 0.3 + low(h, 8) * 0.12) * np.sin(np.pi * t / t[-1]))
    write("fx-gasp", 0.34, 0.42, lambda t, h: (tone(t, 380, 520) + tone(t, 760, 1040) * 0.3) * np.sin(np.pi * t / t[-1]) + low(h, 4) * 0.2 * np.exp(-t * 9))


def make():
    effects()
    sounds()


if __name__ == "__main__":
    make()

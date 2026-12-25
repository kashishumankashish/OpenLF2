#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 OpenLF2 contributors
"""Everything of the off-duty hero that is a picture or a sound: a capybara in a plum dressing gown who was about to have a
bath. All of it is original. make_placeholders.py runs it with the rest; alone, it draws only this:

    python3 tools/multiverse-pack/off_duty_hero.py            the fighter, his effects and his sounds
    python3 tools/multiverse-pack/off_duty_hero.py effects    not the fighter: once he has art of his own
"""
import math
import sys
import wave

import numpy as np

import full_poses
from full_poses import pose
from make_placeholders import INK, OUT, body, hands, legs, pack, point, turned, with_angles
from newcomers import WHITE, Cell, along, save

FUR, FUR_DARK, FUR_LIGHT = (176, 122, 74), (130, 86, 56), (214, 164, 110)
GOWN, GOWN_DARK, GOWN_LIGHT = (120, 62, 128), (82, 40, 94), (164, 100, 170)
MINT, SLIPPER, SLIPPER_DARK, NOSE = (150, 230, 200), (240, 150, 120), (196, 106, 84), (74, 48, 44)


def head(s, neck, tilt, look):
    """A long square muzzle and small ears. look: calm, serious, panic, yawn, shut."""
    skull = along(neck, tilt, 5, 1)
    s.dot(along(skull, tilt, 6.6, -5), 5, FUR_DARK)                                          # ears
    s.dot(along(skull, tilt, 7.2, -1.4), 4.6, FUR)
    s.dot(skull, 14.4, FUR, 14)
    s.shape(skull, tilt, [(0, 6.4), (11, 4.2), (13.2, 2.4), (13.4, -5.4), (11.4, -7.2), (-1, -7)], FUR)   # muzzle: a box
    s.shape(skull, tilt, [(9.4, -3.6), (13.4, -2.8), (13.4, -5.4), (11.4, -7.2), (8, -7)], FUR_LIGHT)
    if look == "serious":
        s.shape(skull, tilt, [(-7, -3), (12, -5.4), (9, -6.4), (-3, -7.2)], FUR_DARK)            # shade under the jaw
        s.shape(skull, tilt, [(-4, 5.6), (3, 6.4), (10, 2.4), (11, 1), (2, 3.4)], FUR_LIGHT)
    s.shape(skull, tilt, [(10.6, 3.8), (13.4, 2.4), (13.6, -0.8), (11.6, 0.2)], NOSE)
    eye = along(skull, tilt, 2.6, 3.4)
    if look == "calm":                                                                       # half shut, a dot: "hm."
        s.dot(eye, 4, WHITE)
        s.dot(along(eye, tilt, -0.3, 0.3), 1.6, INK)
        s.shape(eye, tilt, [(-2.4, 0.4), (2.4, 0.4), (2, 2.6), (-2, 2.6)], FUR)
        s.limb(along(skull, tilt, -3.4, 8), along(skull, tilt, -3.4, 11.6), 0.9, NOSE)
    elif look == "serious":
        s.shape(eye, tilt, [(-2.8, 0.2), (2.8, -1.4), (2.2, -2.2), (-1.8, -1.8)], WHITE)
        s.dot(along(eye, tilt, -1.2, 0.8), 1.5, INK)
        s.limb(along(eye, tilt, 1.6, -3.2), along(eye, tilt, -0.6, 3.6), 1.8, NOSE, 1.2)
        s.limb(along(skull, tilt, -4, 6.6), along(skull, tilt, -3, 12), 1.1, NOSE)
    elif look == "panic":
        s.dot(eye, 6.4, WHITE)
        s.dot(eye, 1.4, INK)
        s.dot(along(skull, tilt, -4, 8.4), 4.6, NOSE, 5.2)
        for side, up in ((-9, 7), (-10.4, 2.6)):
            s.limb(along(skull, tilt, up, side), along(skull, tilt, up + 1.4, side - 3), 1.6, (120, 200, 250), 0.6)
    else:                                                                                    # shut, and for a yawn a wide mouth
        s.limb(along(eye, tilt, -0.4, -2), along(eye, tilt, -0.4, 2), 1, NOSE)
        if look == "yawn":
            s.dot(along(skull, tilt, -3.8, 9), 7, NOSE, 7.6)
            s.dot(along(skull, tilt, -5.6, 9), 4, (236, 120, 130), 3)
        else:
            s.limb(along(skull, tilt, -3.6, 8), along(skull, tilt, -3, 11.6), 0.9, NOSE)
    mask = along(skull, tilt, 3 if look == "serious" else 5.6, -1)                                # sleeping mask: pushed up
    if look != "serious":
        s.limb(along(mask, tilt, 0, -5.4), along(mask, tilt, -0.4, 6.4), 1.2, GOWN_DARK)
        s.dot(along(mask, tilt, 0.4, 2.8), 5.2, MINT, 3.8)


def off_duty_hero(p):
    look = p.get("look", "calm")
    serious = look == "serious"
    s, j = body(6.1, p, {"leg": 7, "arm": 8, "torso": 17, "shoulder": 3.6})
    with_angles(j, p)
    hip, neck, up = j["hip"], j["neck"], j["up"]
    hands(s, j, "far", GOWN_DARK, 6, FUR_DARK, 5.8)
    legs(s, j, "leg2", FUR_DARK, 5.6, SLIPPER_DARK)
    legs(s, j, "leg", FUR, 6, SLIPPER)
    s.dot(along(hip, up, 8, 0), 18.6, GOWN, 22)
    knee = j["leg"][0]
    s.limb(hip, along(knee, up, 0, 0), 10, GOWN, 8.6)                                         # the skirt goes with the near leg
    s.limb(hip, j["leg2"][0], 9.4, GOWN, 7.6)
    if serious:
        s.shape(hip, up, [(-8.6, -2), (-5, -3), (-3.6, 17), (-8.4, 13)], GOWN_DARK)
        s.shape(hip, up, [(6.4, 5.6), (8.6, 7), (7.4, 15), (4.6, 17)], GOWN_LIGHT)
    s.shape(hip, up, [(1.4, 6.4), (7.4, 17), (2, 18.4), (-1, 17)], FUR_LIGHT)                    # chest between the lapels
    s.limb(along(hip, up, 6, 1.4), along(hip, up, 17.6, -2.4), 1.9, MINT)
    s.limb(along(hip, up, 6, 1.4), along(hip, up, 16.6, 7.4), 1.9, MINT)
    s.limb(along(hip, up, 4.6, -8.4), along(hip, up, 4.6, 8.4), 2.6, MINT)                       # belt with its loose end
    s.limb(along(hip, up, 4.4, 4), point(along(hip, up, 4.4, 4), -10 - p["lean"] * 0.6, 6.4), 1.9, MINT)
    head(s, neck, j["head_up"], look)
    hands(s, j, "near", GOWN, 6.4, FUR, 6.4)
    if serious:
        shoulder, elbow, _ = j["near"]
        s.limb(point(shoulder, up, 1.6), point(elbow, up, 1.6), 1.6, GOWN_LIGHT)
    return turned(s, p)


SIT = dict(lean=3, near=(20, 66), far=(30, 72), leg=(104, -96), leg2=(70, -100))                     # legs crossed
POSES = {
    "cells_0-3": [pose(1, (6, 14), (12, 22), (8, -4), (-10, -14)), pose(2, (7, 16), (13, 24), (9, -5), (-10, -15)),
                  pose(4, (9, 19), (15, 27), (11, -7), (-9, -17)), pose(2, (7, 16), (13, 24), (9, -5), (-10, -15))],
    "cells_4-7": [pose(3, (-14, 0), (24, 36), (28, 8), (-22, -34)), pose(2, (-4, 8), (12, 24), (10, 2), (-4, -40)),
                  pose(2, (10, 22), (-4, 8), (-8, -18), (20, -20)), pose(3, (24, 36), (-14, 0), (-22, -34), (28, 8))],
    "cells_8-13": [
        pose(-3, (-54, 62), (58, -56), (12, 2), (-14, -8)),                                       # guard: hands on his hips
        pose(-12, (40, 20), (-30, -10), (20, 0), (-14, -30), look="shut"),
        pose(18, (-40, 10), (44, 92), (60, -2), (-38, -82)), pose(16, (2, 60), (8, 70), (18, -50), (4, -30)),
        pose(18, (44, 92), (-40, 10), (-38, -82), (60, -2)), pose(-12, (30, 60), (-30, -10), (46, 24), (12, -46))],
    "cells_14-19": [
        pose(28, (40, 20), (46, 30), (74, -34), (18, -74))] + full_poses.STRIPS["cells_14-19"][1:],    # dusts his gown off
    "cells_30-33": [                                                                             # slaps, hardly looking
        pose(-3, (-30, 30), (14, 30), (12, -6), (-14, -20)), pose(4, (78, 96), (10, 20), (20, -2), (-20, -28)),
        pose(1, (16, 34), (-26, 30), (14, -8), (-16, -22)), pose(6, (4, 14), (84, 92), (-18, -30), (24, 0))],
    "cells_34-39": [
        pose(-2, (16, 30), (20, 36), (70, -30), (-6, -10)), pose(-10, (4, 16), (24, 40), (84, 88), (2, -4)),
        pose(2, (10, 24), (20, 36), (36, 4), (-18, -28)), pose(22, (-50, 20), (30, 60), (50, -16), (-38, -78)),
        pose(26, (88, 92), (-30, 0), (34, -30), (-46, -66)), pose(18, (62, 58), (-20, 10), (34, 0), (-28, -36))],
    "cells_40-44": [
        pose(8, (90, 90), (-20, 80), (28, 0), (-26, -34)), pose(8, (-20, 80), (90, 90), (28, 0), (-26, -34)),   # quick punches
        pose(-4, (-34, 66), (20, 40), (16, -4), (-18, -26)), pose(12, (88, 90), (-20, 10), (30, 0), (-28, -36)),  # flick
        pose(-16, (164, 186), (150, 176), (22, -2), (-22, -30), look="serious")],                    # arms up
    "cells_45-50": [
        pose(50, (30, 14), (44, 26), (80, -40), (-30, -74), look="serious"),                        # both fists into the ground
        pose(40, (-70, -50), (-50, -30), (56, -20), (-50, -84), look="serious"),                    # hop
        pose(-20, (-96, -112), (66, 96), (40, 4), (-34, -46), look="serious", head=-18),             # wound up
        pose(30, (90, 90), (-80, -60), (62, 0), (-46, -54), look="serious", head=14),                # punch
        pose(-8, (150, 214), (-150, -196), (12, -4), (-14, -20), look="yawn", head=-14),             # yawn and stretch
        pose(-6, (140, 204), (100, 160), (14, 6), (-14, -6), look="panic", head=-6)],                # paws on his head
    "cells_51-55": [
        pose(30, (-70, 10), (80, 150), (80, -10), (-50, -96), look="panic"),                        # sprint: two
        pose(30, (80, 150), (-70, 10), (-50, -96), (80, -10), look="panic")] + full_poses.STRIPS["cells_51-55"][2:],
    "cells_56-59": [                                                                             # pushed a little, not impressed
        pose(-7, (12, 14), (-8, 2), (16, 0), (-10, -20), head=-4), pose(-12, (24, 20), (-14, 0), (24, 6), (-10, -26), head=-6),
        pose(12, (-10, 0), (14, 24), (22, 0), (-12, -30), head=8), pose(12, (8, 2), (-4, -10), (16, -10), (-12, -24), head=20, look="shut")],
    "cells_66-69": [dict(SIT), dict(SIT, near=(30, 150), lean=0)]                                    # sits, chin in his paw
    + [dict(p) for p in full_poses.STRIPS["cells_66-69"][2:]],
}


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
    save("off-duty-hero-cutin", [cut_in(part) for part in (0.4, 0.8, 1)])


def cut_in(part):
    """His eyes, for once wide awake: a band that opens, shaded in four tones with light from the front."""
    cell = Cell(219, 79)
    middle, half = 39, 36 * part

    def y(value):
        return middle + (value - middle) * part

    band = [(4, y(9)), (215, y(3)), (215, y(69)), (4, y(75))]
    cell.poly(band, (38, 22, 52))
    for number in range(16):                                                                     # lines rush in from the edges
        at = 8 + number * 4.2
        if abs(at - middle) < half - 2:
            cell.line([(8, at), (44 + 20 * math.sin(number * 2.7), at + (middle - at) * 0.2)], 2, (120, 62, 128), 0.6)
            cell.line([(211, at), (186 - 16 * math.sin(number * 1.9), at + (middle - at) * 0.2)], 2, (120, 62, 128), 0.6)
    brow = [(34, 9), (92, 7), (150, 12), (190, 26), (202, 44), (196, 70), (34, 73)]
    cell.poly([(a, y(b)) for a, b in brow], FUR)
    cell.poly([(a, y(b)) for a, b in ((34, 9), (76, 8), (60, 34), (66, 72), (34, 73))], FUR_DARK)
    cell.poly([(a, y(b)) for a, b in ((34, 9), (50, 9), (42, 40), (46, 73), (34, 73))], (92, 58, 44))
    cell.poly([(a, y(b)) for a, b in ((104, 9), (150, 12), (190, 26), (198, 38), (150, 22), (110, 17))], FUR_LIGHT)
    cell.poly([(a, y(b)) for a, b in ((84, 60), (150, 52), (197, 60), (196, 70), (80, 72))], FUR_DARK)
    for number in range(22):                                                                     # strokes of fur
        x = 60 + number * 6.2
        cell.line([(x, y(60 + 5 * math.sin(number * 1.7))), (x + 7, y(66 + 4 * math.sin(number * 1.7)))], 1.4, (92, 58, 44) if number % 3 else FUR_LIGHT, 0.4)
    cell.poly([(a, y(b)) for a, b in ((92, 38), (150, 42), (146, 51), (118, 54), (98, 49))], WHITE)     # the eye
    cell.poly([(a, y(b)) for a, b in ((92, 38), (150, 42), (149, 45), (96, 43))], (150, 160, 190))
    cell.oval(128, y(46.5), 7.6, 7 * part, (72, 160, 130))
    cell.oval(129, y(46.5), 3.8, 4.6 * part, INK)
    cell.oval(132, y(43.6), 1.9, 1.6 * part, WHITE)
    cell.poly([(a, y(b)) for a, b in ((82, 27), (120, 32), (160, 42), (158, 46), (118, 39), (84, 37))], (58, 36, 32))   # heavy brow
    cell.line([(88, y(57)), (116, y(60)), (140, y(57))], 1.8, (92, 58, 44), 0.8)
    cell.oval(194, y(47), 8, 9 * part, NOSE)
    cell.oval(196, y(43), 2.6, 2 * part, (150, 110, 104))
    return cell.finished()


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


def make(fighter=True):
    if fighter:
        pack(full_poses.write_strips("off-duty-hero", off_duty_hero, POSES), "--fighter", "off-duty-hero")
    effects()
    sounds()


if __name__ == "__main__":
    make("effects" not in sys.argv[1:])

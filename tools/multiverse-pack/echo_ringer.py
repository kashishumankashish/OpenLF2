#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 OpenLF2 contributors
"""Everything of Tolliver (echo-ringer) that is a picture or a sound: a pangolin who rings bells, the horned bell beast he
becomes, and what his moves throw and leave behind. All of it is original. make_placeholders.py runs it with the rest; alone, it
draws only this:

    python3 tools/multiverse-pack/echo_ringer.py            both sheets, the effects and the sounds
    python3 tools/multiverse-pack/echo_ringer.py effects    not the sheets: once he has art of his own
"""
import math
import sys
import wave

import numpy as np

import full_poses
from full_poses import pose
from make_placeholders import INK, OUT, body, hands, legs, pack, point, turned, with_angles
from newcomers import WHITE, Cell, along, save

SCALE, SCALE_DARK, SCALE_LIGHT = (178, 126, 82), (124, 82, 60), (216, 170, 116)
SKIN, SKIN_DARK = (240, 216, 184), (204, 170, 142)
PLUM, PLUM_DARK, MINT, MINT_DARK = (116, 66, 136), (78, 42, 98), (124, 230, 198), (58, 164, 142)
BRASS, BRASS_DARK, BRASS_LIGHT = (232, 184, 84), (172, 122, 48), (255, 232, 160)
HIDE, HIDE_DARK, HIDE_LIGHT = (62, 78, 112), (38, 48, 78), (98, 122, 160)


def scales(s, base, up, size, color, edge):
    """One plate, pointing away from `up`."""
    s.shape(base, up, [(-size, 0), (0, size * 0.9), (size, 0), (size * 0.5, -size), (0, -size * 1.4), (-size * 0.5, -size)], edge)
    s.shape(base, up, [(-size * 0.7, 0.2), (0, size * 0.7), (size * 0.7, 0.2), (0, -size * 0.9)], color)


def tail(s, hip, up, lean, long, first, second, bell=False):
    """A heavy tail in rings, down behind him and up again at its end."""
    spot, angle = along(hip, up, 1, -4), -62 - lean * 0.4
    for ring in range(8):
        following = point(spot, angle, long)
        s.limb(spot, following, 9.4 - ring * 0.85, second if ring % 2 else first, 8.6 - ring * 0.85)
        spot, angle = following, angle - 9
    if bell:
        s.shape(spot, 180, [(-4.6, -6), (4.6, -6), (3, 1), (1.4, 3), (-1.4, 3), (-3, 1)], BRASS)
        s.limb((spot[0] - 4.6, spot[1] + 6), (spot[0] + 4.6, spot[1] + 6), 1.6, BRASS_DARK)


def tolliver(p):
    """A pangolin: a cap and a back of bronze plates, a long narrow snout, a plum waistcoat, a mint scarf, a small handbell on
    his belt."""
    look = p.get("look", "calm")
    s, j = body(6.0, p, {"leg": 8.6, "arm": 8.4, "torso": 15.6, "shoulder": 3})
    with_angles(j, p)
    hip, neck, up = j["hip"], j["neck"], j["up"]
    tail(s, hip, up, p["lean"], 3.4, SCALE, SCALE_DARK)
    hands(s, j, "far", SCALE_DARK, 5, SKIN_DARK, 5)
    legs(s, j, "leg2", SCALE_DARK, 5.8, PLUM_DARK)
    legs(s, j, "leg", SCALE, 6.2, PLUM)
    for name in ("leg",):
        scales(s, j[name][0], 180, 2.6, SCALE_LIGHT, SCALE_DARK)
    s.dot(along(hip, up, 8, 0), 15.6, PLUM, 19)
    s.shape(hip, up, [(1, -1), (7, 1), (7.8, 10), (5, 16.4), (1.6, 15)], SKIN)                         # his front
    s.shape(hip, up, [(-7.4, -2), (2.4, -2), (3.4, 6), (2, 16), (-6, 16), (-8, 8)], PLUM)
    for height, across in ((15, -6), (10, -8), (5, -8.2), (0, -7)):                                 # plates down his back
        scales(s, along(hip, up, height, across), up + 24, 4, SCALE, SCALE_DARK)
    for button in (3, 7.4, 11.8):
        s.dot(along(hip, up, button, 2.2), 1.6, BRASS)
    s.limb(along(hip, up, 0.4, -7), along(hip, up, 0.4, 7), 2.2, PLUM_DARK)
    bell = along(hip, up, -2.4, 3.4)
    s.shape(bell, 180, [(-3, -4), (3, -4), (2, 1), (0, 2.6), (-2, 1)], BRASS)
    s.dot((bell[0], bell[1] + 4.6), 1.6, BRASS_DARK)
    tilt = j["head_up"]
    skull = along(neck, tilt, 5.6, 0.6)
    s.limb(along(neck, tilt, -1.4, -5), along(neck, tilt, -1.8, 5), 4.6, MINT)                       # the scarf, its end flying
    s.limb(along(neck, tilt, -1.4, -5), point(along(neck, tilt, -1.4, -5), -66 - p["lean"], 8.4), 3.2, MINT_DARK, 4.6)
    s.dot(skull, 11.6, SKIN, 11)
    s.limb(along(skull, tilt, -0.6, 3), along(skull, tilt, -2.6, 13), 7.4, SKIN, 2.6)                 # the snout
    s.dot(along(skull, tilt, -2.7, 13.6), 2.2, INK)
    s.shape(skull, tilt, [(-7.4, -4), (-7.6, 3), (-4, 7.6), (1.4, 8), (6.4, 3.6), (2.4, 3), (-1, 1.6), (-3, -4)], SCALE_DARK)
    for height, across, size in ((6, 1.4, 2.8), (5.2, -2.6, 3), (1.4, -5.4, 3)):
        scales(s, along(skull, tilt, height, across), tilt + 30, size, SCALE, SCALE_DARK)
    eye = along(skull, tilt, 1, 3.6)
    if look == "shut":
        s.limb(along(eye, tilt, 0.2, -1.6), along(eye, tilt, 0.2, 1.8), 1, INK)
    else:
        s.dot(eye, 3.4, WHITE, 4)
        s.dot(along(eye, tilt, -0.2, 0.6), 1.9, INK)
        if look == "hard":
            s.limb(along(eye, tilt, 2.4, -2), along(eye, tilt, 1, 2.4), 1.4, SCALE_DARK)
    hand, angle = hands(s, j, "near", SCALE, 5.6, SKIN, 5.6)
    for claw in (-24, 0, 24):
        s.limb(hand, point(hand, angle + claw, 4.4), 1.5, SKIN_DARK, 0.8)
    return turned(s, p)


def beast(p):
    """The Great Toll: slate blue hide, two curled brass horns, brass plates on the shoulder and a cracked bell for a chest with
    mint light inside, hooves, a tail that ends in a bell."""
    s, j = body(5.8, p, {"leg": 8.2, "arm": 9.6, "torso": 14.6, "shoulder": 4})
    with_angles(j, p)
    hip, neck, up = j["hip"], j["neck"], j["up"]
    tail(s, hip, up, p["lean"], 3.6, HIDE, HIDE_DARK, True)

    def arm(name, color, plate):
        hand, angle = hands(s, j, name, color, 7, plate, 7.4)
        s.limb(along(hand, angle, -3), hand, 8, plate)
        for claw in (-30, 0, 30):
            s.limb(hand, point(hand, angle + claw, 6.6), 2.4, BRASS_LIGHT, 0.9)

    arm("far", HIDE_DARK, BRASS_DARK)
    for name, color, hoof in (("leg2", HIDE_DARK, BRASS_DARK), ("leg", HIDE, BRASS)):
        knee, foot, angle = j[name]
        s.limb(hip, knee, 8.6, color, 6.4)
        s.limb(knee, foot, 5.4, color)
        s.limb(foot, point(foot, angle + 60, 3.2), 5.4, hoof, 6.4)
    s.dot(along(hip, up, 8.6, 0), 19, HIDE, 20)
    s.shape(hip, up, [(-1.4, 0), (8.4, 0.6), (7.4, 9), (4.4, 15), (0.4, 15)], BRASS)                    # the bell in its chest
    s.limb(along(hip, up, 0.4, -1.8), along(hip, up, 1, 8.8), 2, BRASS_DARK)
    for a, b in (((13, 2.6), (9, 4.4)), ((9, 4.4), (6, 2.4)), ((6, 2.4), (2.4, 4.6))):                  # its crack
        s.limb(along(hip, up, *a), along(hip, up, *b), 1.6, MINT)
    for height, across in ((16, -5), (10, -8.6), (4, -8.8)):
        s.shape(along(hip, up, height, across), up + 50, [(-3.4, -1), (0, 7.4), (3.4, -1)], HIDE_LIGHT)
    tilt = j["head_up"] - 10
    skull = along(neck, tilt, 4, 3)
    s.dot(skull, 12.6, HIDE, 11.6)
    s.limb(along(skull, tilt, -1, 3), along(skull, tilt, -3.6, 9.6), 8.4, HIDE, 6.6)
    s.dot(along(skull, tilt, -3, 12), 3, HIDE_DARK)
    if p.get("look") == "roar":
        s.shape(skull, tilt, [(3, -5), (13, -4.6), (11, -10), (4, -9)], INK)
        for tooth in (5.4, 8.6, 11.4):
            s.shape(along(skull, tilt, -4.8, tooth), tilt, [(-1, 0), (1, 0), (0, -2.8)], WHITE)
    else:
        s.limb(along(skull, tilt, -6, 5.4), along(skull, tilt, -5.8, 11.6), 1.1, HIDE_DARK)
    s.dot(along(skull, tilt, 1.2, 4.4), 3.4, MINT, 2.6)
    s.dot(along(skull, tilt, 1.2, 5), 1.2, WHITE)
    spot, angle = along(skull, tilt, 4.6, -3.4), tilt - 170                                               # the horn: a curl
    for ring in range(11):
        following = point(spot, angle + 90, 2.7 - ring * 0.1)
        s.limb(spot, following, 5.6 - ring * 0.42, BRASS_DARK if ring % 3 == 2 else BRASS, 5.2 - ring * 0.42)
        spot, angle = following, angle - 34
    arm("near", HIDE, BRASS)
    shoulder = j["near"][0]
    s.dot(shoulder, 9, BRASS_DARK, 8.4)
    s.dot(along(shoulder, up, 0.8, 0.6), 6.6, BRASS, 6)
    return turned(s, p)


def pick(name, *numbers):
    return [dict(full_poses.STRIPS[name][number]) for number in numbers]


POSES = {
    "cells_40-44": [
        pose(-8, (64, 118), (72, 112), (20, -8), (-20, -30), look="hard"),                       # Ringing Drill: ready, held out, on the way
        pose(2, (74, 92), (68, 98), (28, -2), (-24, -36), look="hard"),
        pose(40, (90, 90), (84, 96), (34, -30), (-50, -76), look="hard", head=26),
        pose(-6, (166, 178), (-40, -10), (28, 4), (-18, -34), look="hard", head=-16),             # Change Ringing: uppercut, heel
        pose(-18, (-60, -20), (70, 120), (72, 40), (6, -60), look="hard")],
    "cells_45-50": [
        pose(6, (52, 150), (60, 146), (26, -10), (-20, -30), look="shut"),                       # Two Echoes: hands together, thrown wide
        pose(-6, (108, 120), (-108, -120), (28, 2), (-26, -8), look="hard"),
        pose(30, (60, 150), (50, 160), (70, -40), (20, -76), look="shut"),                       # Dropped Bell: ducks, lands
        pose(18, (-50, -20), (60, 40), (62, -30), (-30, -70)),
        pose(20, (30, 140), (24, 150), (24, -10), (-20, -34), look="shut", head=14),              # The Great Toll: clutches his chest, bends, bursts open
        pose(46, (20, 60), (34, 70), (50, -30), (-10, -60), look="hard", head=6)],
    "cells_51-55": [
        pose(-20, (130, 160), (-130, -160), (30, 6), (-28, -6), look="hard", head=-22),
        pose(44, (24, 4), (40, 14), (84, -60), (6, -88), look="shut", head=26)] + pick("cells_51-55", 2, 3, 4),   # worn out, on one knee
}


def low(poses, lean=16, bend=12):
    """The same poses, for something that carries its head low."""
    changed = []
    for one in poses:
        one = dict(one)
        if "turn" not in one:
            one["lean"], one["head"] = one["lean"] + lean, one.get("head", 0) - lean * 0.4
            one["leg"], one["leg2"] = (one["leg"][0] + bend, one["leg"][1] - bend), (one["leg2"][0] + bend * 0.4, one["leg2"][1] - bend)
        changed.append(one)
    return changed


BEAST_POSES = {name: low(poses) for name, poses in full_poses.STRIPS.items() if name not in ("cells_66-69", "cells_60-65")}
BEAST_POSES.update({
    "cells_40-44": [
        pose(56, (30, 10), (44, 20), (84, -56), (10, -84), head=10),                              # rises: three
        pose(34, (30, 50), (-20, 20), (60, -36), (-6, -56)),
        pose(4, (126, 150), (-126, -150), (32, 0), (-26, -14), head=-20, look="roar"),
        pose(6, (-70, -30), (60, 100), (40, -10), (-24, -44)),                                   # Chain Clapper: back, out
        pose(34, (88, 90), (-60, -30), (54, -6), (-34, -46), look="roar")],
    "cells_45-50": [
        pose(40, (20, 50), (-30, -60), (50, -30), (-10, -56), head=14),                           # Bellow: breath, out
        pose(12, (100, 70), (-100, -70), (44, -10), (-30, -30), head=-34, look="roar"),
        pose(-4, (164, 186), (150, 176), (32, -10), (-20, -40), head=-14),                        # Falling Bell: up, down
        pose(44, (54, 40), (66, 50), (64, -24), (-26, -56), look="roar"),
        pose(60, (-20, 20), (40, 60), (86, -50), (0, -90), head=20),                              # Horn Bolt: low, lands
        pose(38, (-70, -40), (60, 30), (66, -30), (-44, -76))],
    "cells_51-55": [
        pose(18, (74, 84), (66, 92), (44, -20), (-30, -46), head=-16, look="roar"),               # Last Stroke: held in front, let go
        pose(38, (92, 92), (86, 96), (58, -10), (-40, -54), look="roar")] + low(pick("cells_51-55", 2, 3, 4), 8, 6),
})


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


def make(only_effects=False):
    if not only_effects:
        pack(full_poses.write_strips("echo-ringer", tolliver, POSES), "--fighter", "echo-ringer")
        pack(full_poses.write_strips("echo-ringer-beast", beast, BEAST_POSES), "--fighter", "echo-ringer", "--form", "beast")
    effects()
    sounds()


if __name__ == "__main__":
    make("effects" in sys.argv[1:])

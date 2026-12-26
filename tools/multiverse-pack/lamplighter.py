#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 OpenLF2 contributors
"""Everything of the lamplighter that is a picture or a sound: a pine marten with a lantern of four panes, the four who live
in its light, what their moves throw, and how they sound. All of it is original. make_placeholders.py runs it with the rest;
alone, it draws only this:

    python3 tools/multiverse-pack/lamplighter.py            the five figures, the effects and the sounds
    python3 tools/multiverse-pack/lamplighter.py effects    not the figures: once they have art of their own
"""
import math
import sys
import wave

import numpy as np
from PIL import Image

import full_poses
from full_poses import pose
from make_placeholders import INK, OUT, body, hands, legs, pack, point, turned, with_angles
from newcomers import WHITE, Cell, along, save

BRASS, BRASS_DARK, BRASS_LIGHT = (222, 168, 66), (150, 100, 40), (255, 222, 140)
FIRE, FIRE_LIGHT, FIRE_DARK = (255, 122, 36), (255, 214, 96), (206, 52, 34)
VIOLET = (170, 104, 255)
GREEN, GREEN_LIGHT = (44, 222, 70), (176, 255, 150)
ROSE, ROSE_LIGHT, ROSE_DARK = (240, 126, 172), (255, 208, 226), (176, 62, 122)
PANES = {"fire": FIRE, "speed": (236, 224, 190), "heavy": (72, 150, 164), "crystal": ROSE, "all": VIOLET, "out": (70, 60, 74)}


# ---- The five ----------------------------------------------------------------------------------------------------

def tobin(p):
    """A pine marten in a teal waistcoat and a plum cap, a bushy tail, the lantern on his back or in his hand."""
    fur, dark, throat = (156, 94, 52), (88, 54, 42), (248, 216, 150)
    coat, coat_dark, cap = (34, 128, 132), (22, 88, 98), (122, 52, 100)
    s, j = body(6.1, p, {"leg": 8.4, "arm": 8.4, "torso": 15.6, "shoulder": 3})
    with_angles(j, p)
    hip, neck, up = j["hip"], j["neck"], j["up"]
    swing = p.get("tail", 0)
    root, bend, tip = along(hip, up, 1, -3), along(hip, up, 1 + swing * 0.4, -14), along(hip, up, 11 + swing, -20)
    s.limb(root, bend, 5, fur, 8)
    s.limb(bend, tip, 8, fur, 5.4)
    s.limb(point(tip, up, -2), point(tip, up, 3), 5, dark, 2.6)
    if "lamp" not in p:
        lantern(s, along(hip, up, 9, -8.4), up, "all", 0.8)
    hands(s, j, "far", dark, 4.6, dark, 5)
    legs(s, j, "leg2", dark, 5.2, dark)
    legs(s, j, "leg", fur, 5.8, dark)
    s.dot(along(hip, up, 3, 0), 12.6, fur, 12)
    s.shape(hip, up, [(-6.4, 1), (5.6, 1), (6.8, 9), (5.4, 16.4), (-5.4, 16.4), (-7, 9)], coat)
    s.shape(hip, up, [(-6.4, 1), (-3.4, 1), (-3.6, 16.4), (-5.4, 16.4), (-7, 9)], coat_dark)
    s.shape(hip, up, [(1, 8), (6.4, 12), (5.4, 17.4), (-0.6, 17.4)], throat)
    for button in (3, 6):
        s.dot(along(hip, up, button, 3.4), 1.7, BRASS)
    tilt = j["head_up"]
    skull = along(neck, tilt, 6.4, 1)
    s.dot(along(skull, tilt, 6.2, -5.6), 5.6, dark)
    s.dot(skull, 14.6, fur, 13)
    s.shape(skull, tilt, [(3, 3.6), (12.4, -0.6), (12.6, -3), (3, -6)], fur)
    s.shape(skull, tilt, [(2, -1.6), (11.6, -2.4), (9, -5.2), (1, -6.4)], throat)
    s.dot(along(skull, tilt, -1, 12.4), 2.6, INK)
    s.dot(along(skull, tilt, 6.4, -1.6), 6, fur)
    s.dot(along(skull, tilt, 6.4, -1.4), 3, throat)
    s.shape(skull, tilt, [(-7, 4.6), (6.6, 4.6), (5.4, 8.6), (0, 10), (-6, 8.4)], cap)
    s.limb(along(skull, tilt, 4.6, 4), along(skull, tilt, 4.2, 10), 1.8, cap)
    if p.get("shut"):
        s.limb(along(skull, tilt, 1, 3), along(skull, tilt, 1, 6.4), 1.1, INK)
    else:
        s.dot(along(skull, tilt, 1.4, 5), 3.8, WHITE, 4.2)
        s.dot(along(skull, tilt, 1.4, 5.8), 2, INK, 2.8)
    hand, _ = hands(s, j, "near", fur, 5, dark, 5.4)
    if "lamp" in p:
        lantern(s, point(hand, 0, 6.4), 180, p["lamp"], 1.15)
    return turned(s, p)


def lantern(s, middle, up, pane, size):
    s.limb(along(middle, up, 5 * size), along(middle, up, 7 * size), 1.6 * size, BRASS_DARK)
    s.shape(middle, up, [(a * size, b * size) for a, b in ((-4.4, -4.6), (4.4, -4.6), (3.6, 3.6), (-3.6, 3.6))], BRASS)
    s.shape(middle, up, [(a * size, b * size) for a, b in ((-2.8, -3.2), (2.8, -3.2), (2.2, 2.4), (-2.2, 2.4))], PANES[pane])
    if pane != "out":
        s.dot(along(middle, up, -0.6), 2.4 * size, WHITE)
    s.shape(middle, up, [(a * size, b * size) for a, b in ((-4.6, 3.4), (4.6, 3.4), (0, 6.6))], BRASS_DARK)


def calder(p):
    """An upright fire salamander: night black with ember spots, a frill of flames, a fat tail that burns at its tip."""
    black, soft, spot, belly = (52, 44, 66), (84, 70, 100), (255, 150, 44), (216, 88, 48)
    s, j = body(6.1, p, {"leg": 7, "arm": 8.6, "torso": 17, "shoulder": 3.4})
    with_angles(j, p)
    hip, neck, up = j["hip"], j["neck"], j["up"]
    hot = p.get("hot", 1)
    root, bend, tip = along(hip, up, 0, -4), along(hip, up, -3, -13), along(hip, up, 4, -21)
    for size, color in ((9, FIRE_DARK), (6.4, FIRE), (3.4, FIRE_LIGHT)):
        s.limb(tip, along(tip, up, 8 * hot, -2.4), size * hot, color, size * 0.2)
    s.limb(root, bend, 9, black, 6.4)
    s.limb(bend, tip, 6.4, black, 3.4)
    for q in (along(bend, up, 1, 3), along(bend, up, 2.4, -3)):
        s.dot(q, 2.6, spot)
    hands(s, j, "far", soft, 5, FIRE_DARK, 5.6)
    legs(s, j, "leg2", soft, 6.2, soft)
    legs(s, j, "leg", black, 7, black)
    s.dot(along(hip, up, 4), 15, black, 15)
    s.dot(along(hip, up, 12), 14.4, black, 15)
    s.shape(hip, up, [(2, -1), (7, 3), (7.4, 14), (3, 18), (1, 10)], belly)
    for a, b, r in ((14, -3.6, 4), (7, -4.6, 3.4), (3, -1.4, 2.6), (10, -0.6, 2.4)):
        s.dot(along(hip, up, a, b), r, spot)
    tilt = j["head_up"]
    skull = along(neck, tilt, 6, 2)
    for turn, long in ((62, 13), (36, 15), (10, 14), (-16, 11)):                                        # the frill
        for size, color, part in ((6.6, FIRE_DARK, 1), (4.6, FIRE, 0.86), (2.4, FIRE_LIGHT, 0.6)):
            base = along(skull, tilt, 1.6, -2)
            s.limb(base, point(base, tilt + turn, long * part * hot + 3), size, color, 0.8)
    s.dot(skull, 16.4, black, 13)
    s.shape(skull, tilt, [(0, 5.4), (9, 4), (12.6, 0.4), (12, -4.4), (0, -6)], black)
    s.shape(skull, tilt, [(1, -3.4), (12.2, -2), (11.6, -4.8), (1, -6.2)], belly)
    if p.get("open"):
        s.shape(skull, tilt, [(4, -1), (13, 2), (13, -6), (5, -5)], FIRE_LIGHT)
    s.dot(along(skull, tilt, 5.2, 4), 6.4, black)
    if p.get("shut"):
        s.limb(along(skull, tilt, 4.6, 2.6), along(skull, tilt, 4.6, 6.4), 1.2, spot)
    else:
        s.dot(along(skull, tilt, 5.2, 4.6), 4.6, FIRE_LIGHT)
        s.limb(along(skull, tilt, 3.6, 5), along(skull, tilt, 6.8, 5), 1.4, INK)
    s.dot(along(skull, tilt, 4, -4), 2.6, spot)
    hand, _ = hands(s, j, "near", black, 5.4, FIRE, 6.2)
    s.dot(hand, 3.4, FIRE_LIGHT)
    return turned(s, p)


def whisk(p):
    """A jerboa: ears like two sails, legs all spring, claws, a tail far longer than itself with a banded tuft."""
    cream, shade, inner, band = (248, 230, 196), (206, 172, 136), (244, 150, 158), (130, 98, 214)
    s, j = body(6.4, p, {"leg": 9.6, "arm": 6.6, "torso": 10.6, "shoulder": 2.4})
    with_angles(j, p)
    hip, neck, up = j["hip"], j["neck"], j["up"]
    if "whip" in p:                                                                                     # the tail in front of it
        spots = [along(hip, 180, 1, -3), (4, 7), (16, 8.4), (28, 7), (36, 4)]
    elif p.get("wound"):
        spots = [along(hip, 180, 1, -3), (-13, 4), (-18, -8), (-10, -18), (0, -20)]
    else:
        spots = [along(hip, up, 1, -4), along(hip, up, -4, -13), along(hip, up, 0, -23), along(hip, up, 10, -28), along(hip, up, 18, -26)]
    for number, (a, b) in enumerate(zip(spots, spots[1:])):
        s.limb(a, b, 2.8 - number * 0.3, shade)
    end, before = spots[-1], spots[-2]
    turn = math.degrees(math.atan2(end[0] - before[0], end[1] - before[1]))
    s.limb(end, point(end, turn, 5), 5, band, 5.6)
    s.limb(point(end, turn, 5), point(end, turn, 10), 5.6, WHITE, 1.6)

    def claw(name, color):
        shoulder, elbow, hand = j[name]
        s.limb(shoulder, elbow, 3.4, color)
        s.limb(elbow, hand, 3, color)
        for side in (-26, 0, 26):
            s.limb(hand, point(hand, p[name][1] + side, 4.6), 1.6, WHITE if side else band, 0.8)

    claw("far", shade)
    for name, color, width in (("leg2", shade, 6), ("leg", cream, 6.8)):
        knee, foot, angle = j[name]
        s.limb(hip, knee, width + 1, color, 4)
        s.limb(knee, foot, 3.4, color)
        s.limb(foot, point(foot, angle + 84, 7), 3, color, 2)
    s.dot(along(hip, up, 4), 13.4, cream, 14.6)
    s.dot(along(hip, up, 3, -3), 7, shade, 9)
    s.dot(along(hip, up, 4.4, 3), 8, WHITE, 10)
    s.limb(along(hip, up, 10.4, -4.6), along(hip, up, 9.4, 5), 3.2, band)
    tilt = j["head_up"]
    skull = along(neck, tilt, 5.6, 1)
    blown = p.get("ears", 0)
    for side, color, inside in ((-1.6, shade, None), (0.6, cream, inner)):
        root = along(skull, tilt, 4, -2 + side)
        for size, paint, part in ((8, color, 1), (4.4, inside, 0.86)):
            if paint:
                middle = point(root, tilt + 22 + blown, 9)
                s.limb(root, middle, size * 0.55, paint, size)
                s.limb(middle, point(root, tilt + 30 + blown * 1.2, 18 * part), size, paint, size * 0.3)
    s.dot(skull, 14, cream, 12.4)
    s.shape(skull, tilt, [(3, 2.6), (10.4, -1.4), (10, -3.6), (2, -5.6)], cream)
    s.dot(along(skull, tilt, -2, 10.2), 2.4, inner)
    s.limb(along(skull, tilt, -2, 8), along(skull, tilt, -4, 13), 0.7, INK)
    s.limb(along(skull, tilt, -2, 8), along(skull, tilt, -0.6, 13.6), 0.7, INK)
    if p.get("shut"):
        s.limb(along(skull, tilt, 0.4, 2.4), along(skull, tilt, 0.4, 6.6), 1.2, INK)
    else:
        s.dot(along(skull, tilt, 1, 4.4), 5.4, INK, 6)
        s.dot(along(skull, tilt, 2.2, 5.2), 1.8, WHITE)
    claw("near", cream)
    return turned(s, p)


def dunmore(p):
    """A stag beetle on two legs: petrol blue shell with a gold seam, two great branched horns, four heavy arms."""
    shell, dark, shine, gold, skin = (40, 96, 116), (26, 60, 82), (104, 172, 184), (224, 172, 74), (74, 62, 82)
    s, j = body(6.0, p, {"leg": 7.2, "arm": 9.8, "torso": 18, "shoulder": 5})
    with_angles(j, p)
    hip, neck, up = j["hip"], j["neck"], j["up"]
    apart = p.get("apart", 24)

    def arm(name, color, low):
        """The second pair sits lower and does the same a little later."""
        shoulder = along(j[name][0], up, -8 if low else 0, -1 if low else 0)
        a, b = p[name][0] - (apart if low else 0), p[name][1] - (apart * 0.8 if low else 0)
        elbow = point(shoulder, a, 9.4)
        hand = point(elbow, b, 9)
        s.limb(shoulder, elbow, 6.6, color, 5.6)
        s.limb(elbow, hand, 6, color, 7.6)
        s.dot(hand, 8.6, gold if name == "near" else BRASS_DARK)
        s.dot(along(hand, 180, 0.6, 1), 5, color)

    arm("far", dark, True)
    arm("far", dark, False)
    legs(s, j, "leg2", skin, 7.4, dark)
    legs(s, j, "leg", (98, 84, 106), 8.2, shell)
    s.dot(along(hip, up, 8, -3), 25, shell, 30)                                                        # wing cases
    s.shape(hip, up, [(-12, -4), (-7, -7), (-6, 20), (-11, 18), (-15, 8)], dark)
    s.limb(along(hip, up, -5, -5), along(hip, up, 21, -5), 1.7, gold)
    s.limb(along(hip, up, 4, -11), along(hip, up, 15, -11), 2.4, shine, 1.2)
    s.dot(along(hip, up, 6, 5.4), 13, skin, 20)
    for height in (1, 6, 11):
        s.limb(along(hip, up, height, 1), along(hip, up, height, 10), 1.3, dark)
    s.limb(along(hip, up, 17.6, -9), along(hip, up, 17, 8.4), 6, shell)
    tilt = j["head_up"]
    skull = along(neck, tilt, 3.6, 5)
    for color, back in ((dark, -2), (shell, 1.4)):                                                      # the horns
        root = along(skull, tilt, 3, back)
        middle, end = along(root, tilt, 9, 7), along(root, tilt, 17, 5)
        s.limb(root, middle, 4.6, color, 3.8)
        s.limb(middle, end, 3.8, color, 1.6)
        s.limb(along(root, tilt, 7, 5.6), along(root, tilt, 8, 11.4), 2.8, gold if back > 0 else color, 1)
    s.dot(skull, 12.6, skin, 10.4)
    s.shape(skull, tilt, [(-6, 1), (6.4, 1), (4.6, 5.4), (-4, 5.6)], shell)
    if p.get("shut"):
        s.limb(along(skull, tilt, -0.6, 1.6), along(skull, tilt, -0.6, 5.4), 1.3, gold)
    else:
        s.dot(along(skull, tilt, -0.6, 3.6), 3.8, BRASS_LIGHT)
        s.dot(along(skull, tilt, -0.6, 4.2), 1.7, INK)
    arm("near", shell, True)
    arm("near", shell, False)
    return turned(s, p)


def shard(s, base, turn, long, wide, light=True):
    side = [(-wide / 2, 0), (-wide * 0.42, long * 0.66), (0, long), (wide * 0.42, long * 0.72), (wide / 2, 0)]
    s.shape(base, turn, side, ROSE)
    s.shape(base, turn, [(-wide / 2, 0), (-wide * 0.42, long * 0.66), (0, long), (-wide * 0.06, 0)], ROSE_DARK)
    if light:
        s.shape(base, turn, [(wide * 0.08, 0), (0.02 * wide, long * 0.94), (wide * 0.3, long * 0.66), (wide * 0.3, 0)], ROSE_LIGHT)


def agate(p):
    """A tortoise with a cracked stone shell full of rose quartz. Its right forearm has grown into a blade of it."""
    skin, skin_dark, stone, stone_dark, stone_light = (204, 176, 126), (150, 122, 88), (134, 124, 130), (88, 80, 92), (180, 170, 170)
    s, j = body(6.1, p, {"leg": 7, "arm": 8.8, "torso": 17, "shoulder": 3.6})
    with_angles(j, p)
    hip, neck, up = j["hip"], j["neck"], j["up"]
    hands(s, j, "far", skin_dark, 5.6, stone_dark, 6.4)
    legs(s, j, "leg2", skin_dark, 6.8, stone_dark)
    for height, turn, long, wide in ((17, 24, 13, 6), (12, 52, 16, 7), (5, 82, 14, 6.4), (0, 108, 9, 5), (15, 42, 9, 4.6), (8, 68, 10, 4.6)):
        shard(s, along(hip, up, height, -6), up + turn, long, wide)
    s.dot(along(hip, up, 8.6, -4.4), 19.6, stone, 24)
    s.shape(hip, up, [(-13, 2), (-8, -3), (-6, 6), (-9, 12), (-14, 10)], stone_dark)
    s.shape(hip, up, [(-11, 13), (-6, 19), (-2, 18), (-6, 12)], stone_light)
    for a, b in (((4, -11), (9, -4)), ((9, -4), (15, -8)), ((9, -4), (6, 0))):
        s.limb(along(hip, up, *a), along(hip, up, *b), 1.4, ROSE)
    legs(s, j, "leg", skin, 7.6, stone)
    s.dot(along(hip, up, 8, 2.6), 11.6, skin, 19)
    s.shape(hip, up, [(1, 0), (7.4, 2), (8.4, 13), (2, 17)], stone_light)
    for height in (4.4, 9.4):
        s.limb(along(hip, up, height, 1.6), along(hip, up, height, 7.6), 1.1, stone)
    tilt = j["head_up"]
    skull = along(neck, tilt, 6.4, 3)
    s.limb(along(neck, tilt, -3, 0), skull, 6.6, skin_dark, 7)
    s.dot(skull, 13, skin, 11.4)
    s.shape(skull, tilt, [(3, 3.8), (9.6, 0.4), (9.4, -3.4), (2, -5)], skin)
    s.shape(skull, tilt, [(7, 1.6), (10.6, -0.4), (9.4, -3.8), (6.6, -2)], stone_dark)
    s.shape(skull, tilt, [(-6, 2), (4, 5), (2, 7), (-4, 6.4)], stone)
    shard(s, along(skull, tilt, 5, -1.6), tilt + 14, 6.4, 3.6)
    if p.get("shut"):
        s.limb(along(skull, tilt, 0.6, 2.2), along(skull, tilt, 0.6, 5.8), 1.2, INK)
    else:
        s.dot(along(skull, tilt, 1, 4), 3.6, WHITE)
        s.dot(along(skull, tilt, 1, 4.7), 1.8, INK)
    shoulder, elbow, hand = j["near"]
    angle = p["near"][1]
    long = p.get("blade", 9)
    s.limb(shoulder, elbow, 6.4, skin)
    s.limb(elbow, hand, 6, skin, 5)
    shard(s, point(hand, angle, -3), angle, long + 5, 6.4)
    shard(s, point(hand, angle, -4), angle + 34, 7, 4.2)
    s.limb(point(hand, angle, -4), point(hand, angle, -1.6), 7.6, stone)
    return turned(s, p)


# ---- Their poses 40 to 52; the others are those of full_poses.py ----------------------------------------------------

HOLD = [pose(8, (66, 88), (58, 80), (22, 0), (-22, -30)), pose(4, (70, 92), (-40, 70), (86, -20), (-8, -14)),
        pose(-8, (-24, -40), (20, -10), (12, -16), (-6, -30), head=-10, shut=True)]
ARRIVE = [pose(20, (30, 110), (40, 120), (54, -20), (6, -60), head=16, shut=True), pose(-14, (126, 150), (-120, -150), (28, 4), (-28, -10), head=-12)]
TURN = pose(2, (60, 176), (80, 168), (26, 0), (-24, -28), head=8)
FLICKER = pose(14, (24, 8), (-20, -36), (30, -16), (-10, -44), head=20, shut=True)


def strips(own):
    """own: the poses of the cells 42 to 50; the ones around them are the same for all four forms."""
    cells = ARRIVE + own + [TURN, FLICKER]
    return {"cells_40-44": cells[:5], "cells_45-50": cells[5:11], "cells_51-55": cells[11:] + HOLD}


TOBIN = {
    "cells_40-44": [pose(44, (-60, -20), (70, 60), (86, -10), (-20, -84), tail=-6),                       # Cobble Skid: down, along, up
                    pose(-52, (-70, -96), (130, 150), (82, 84), (40, 74), tail=-10, head=-34),
                    pose(20, (-30, 20), (40, 70), (70, -40), (10, -60)),
                    pose(-6, (84, 160), (60, 120), (18, -4), (-18, -26), lamp="all", head=-6),             # the lantern: up, its dial
                    pose(6, (76, 102), (70, 96), (24, -2), (-20, -30), lamp="all", head=14)],
    "cells_45-50": [pose(12, (92, 96), (-50, -10), (34, 0), (-26, -34), lamp="fire"),                     # the four panes
                    pose(26, (100, 110), (-70, -90), (50, -10), (-34, -66), lamp="speed"),
                    pose(-14, (150, 178), (130, 166), (30, 6), (-26, -24), lamp="heavy", head=-12),
                    pose(2, (120, 150), (30, 100), (26, 0), (-22, -28), lamp="crystal"),
                    pose(40, (20, 60), (40, 70), (92, -40), (40, -90), tail=8, head=20),                   # into and out of the roll
                    pose(24, (-30, 0), (60, 80), (66, -34), (20, -70), tail=4)],
    "cells_51-55": [pose(38, (24, 6), (40, 16), (74, -30), (-6, -88), head=24, shut=True),                # tired: down on a knee
                    pose(30, (36, 20), (50, 24), (70, -30), (-4, -86), head=14, shut=True)] + HOLD,
}
CALDER = strips([
    pose(46, (-56, -20), (74, 60), (88, -14), (-18, -84), hot=1.3), pose(38, (-80, -100), (84, 98), (74, -30), (-40, -90), hot=1.5),    # Coal Slide
    pose(-16, (-30, 50), (-50, 20), (20, -2), (-20, -30), head=-14, hot=1.3), pose(20, (-40, -10), (-60, -30), (36, 0), (-30, -38), open=True, hot=1.2),  # Spit Sparks
    pose(-12, (150, 176), (140, 168), (22, 0), (-20, -26), head=-10, hot=1.4), pose(46, (50, 24), (60, 34), (72, -36), (-10, -76), hot=0.9),  # Chimney
    pose(28, (40, 130), (50, 140), (50, -30), (0, -60), head=20, shut=True, hot=0.8), pose(10, (60, 170), (70, 176), (34, -14), (-14, -40), hot=1.7),  # Kiln Break
    pose(-12, (118, 104), (-118, -104), (34, 10), (-34, -12), head=-12, open=True, hot=2)])
WHISK = strips([
    pose(30, (-40, 10), (30, 70), (60, -36), (10, -70), wound=True, ears=20), pose(-34, (-70, -100), (110, 130), (76, 40), (10, -60), whip=True, ears=-10, head=-20),
    pose(-10, (60, 40), (-60, -30), (50, 10), (-20, -60), ears=10),                                      # Long Tail
    pose(42, (-70, -40), (60, 90), (80, -44), (-10, -84), ears=26), pose(64, (-84, -96), (96, 100), (30, -30), (-60, -96), ears=34),  # set, blur
    pose(4, (100, 90), (-100, -90), (16, -30), (-10, -30), wound=True, ears=-20), pose(-4, (130, 150), (-130, -150), (30, -20), (6, -40), ears=30),  # Dust Devil
    pose(2, (-100, -90), (100, 90), (-10, -30), (16, -30), wound=True, ears=10),
    pose(56, (100, 96), (-80, -60), (70, -10), (-50, -70), ears=30)])                                    # Nine Places at Once
DUNMORE = strips([
    pose(24, (-30, 30), (30, 60), (40, -20), (-24, -50), head=26), pose(56, (-50, -10), (40, 70), (54, -10), (-44, -76), head=30),      # Horn First
    pose(-14, (110, 96), (-116, -100), (26, 4), (-26, -26), head=-10), pose(16, (84, 92), (78, 88), (38, 2), (-30, -38), apart=14),     # Double Applause
    pose(-12, (156, 178), (146, 170), (24, 0), (-22, -26), head=-8, apart=20), pose(52, (46, 20), (56, 30), (76, -36), (-10, -76), apart=12),  # Knock on the Floor
    pose(-6, (130, 172), (124, 166), (34, -8), (-24, -40), apart=16), pose(-24, (178, 196), (168, 186), (30, 10), (-20, -20), head=-20, apart=18),  # The Anvil
    pose(60, (54, 30), (64, 40), (84, -34), (-16, -80), apart=10)])
AGATE = strips([
    pose(-10, (-60, 60), (50, 110), (20, -4), (-24, -34)), pose(26, (90, 90), (-60, -20), (52, 0), (-40, -46), blade=17),              # Lance Step
    pose(-10, (30, 150), (60, 120), (22, 0), (-20, -28)), pose(12, (92, 94), (76, 92), (34, 0), (-28, -34), blade=6),                  # Splinter Volley
    pose(10, (40, 110), (60, 120), (40, -20), (-10, -40)), pose(14, (76, 160), (84, 96), (44, -6), (-32, -40), blade=11),              # Return to Sender
    pose(-12, (150, 176), (40, 100), (24, 0), (-22, -26), head=-8, blade=13), pose(54, (40, 14), (60, 40), (78, -36), (-10, -78), blade=8),  # Quartz Hedge
    pose(-10, (164, 180), (-150, -178), (26, 4), (-26, -8), head=-14, blade=14)])                       # Cathedral
FIGURES = {None: (tobin, TOBIN), "calder": (calder, CALDER), "whisk": (whisk, WHISK), "dunmore": (dunmore, DUNMORE), "agate": (agate, AGATE)}


# ---- Effects -----------------------------------------------------------------------------------------------------

def star(cell, x, y, tips, long, short, color, turn=0.0, flat=1.0):
    cell.poly([(x + math.cos(turn + k * math.pi / tips) * (long if k % 2 == 0 else short),
                y + math.sin(turn + k * math.pi / tips) * (long if k % 2 == 0 else short) * flat) for k in range(tips * 2)], color)


def tongue(cell, x, low, wide, high, colors, sway=0.0):
    """One flame that stands on `low`."""
    for part, color in zip((1, 0.72, 0.42), colors):
        cell.poly([(x - wide * part, low), (x - wide * 0.9 * part, low - high * 0.36 * part), (x - wide * 0.16 * part + sway * 0.6, low - high * 0.62 * part),
                   (x + sway * part, low - high * part), (x + wide * 0.44 * part, low - high * 0.5 * part), (x + wide * 0.94 * part, low - high * 0.3 * part), (x + wide * part, low)], color)


def quartz(cell, x, low, wide, high, turn=0.0, part=1.0):
    def at(a, b):
        return x + a * math.cos(turn) + b * math.sin(turn), low - b * math.cos(turn) + a * math.sin(turn)
    high *= part
    outline = [(-wide / 2, 0), (-wide * 0.46, high * 0.68), (-wide * 0.04, high), (wide * 0.46, high * 0.76), (wide / 2, 0)]
    cell.poly([at(*q) for q in outline], ROSE)
    cell.poly([at(*q) for q in (outline[0], outline[1], outline[2], (-wide * 0.1, 0))], ROSE_DARK)
    cell.poly([at(*q) for q in ((wide * 0.12, 0), (-wide * 0.02, high * 0.97), (wide * 0.3, high * 0.76), (wide * 0.28, 0))], ROSE_LIGHT)


FLAMES = (FIRE_DARK, FIRE, FIRE_LIGHT)
DUST, DUST_LIGHT, DUST_DARK = (200, 180, 150), (236, 222, 196), (146, 124, 104)
STONE, STONE_LIGHT, STONE_DARK = (150, 140, 134), (204, 194, 180), (96, 88, 92)


def flash(size, colors, turn, width=139, height=119):
    cell = Cell(width, height)
    x, y = width / 2, height - 59
    for tips, long, short, color in ((9, 1, 0.5, colors[0]), (9, 0.8, 0.42, colors[1]), (7, 0.5, 0.26, colors[2])):
        star(cell, x, y, tips, long * size, short * size, color, turn)
    return cell


def effects():
    save("fx-lamp-on", [flash(size, (GREEN, GREEN_LIGHT, WHITE), turn).finished() for size, turn in ((32, 0), (57, 0.3), (50, 0.5))]
         + [ring_star(54, GREEN, GREEN_LIGHT)])
    red = ((214, 40, 44), (255, 120, 96), (255, 226, 210))
    dim = ((110, 26, 36), (170, 44, 48), (230, 110, 96))
    save("fx-lamp-off", [flash(size, colors, 0.2).finished() for size, colors in ((48, red), (30, dim), (44, red), (26, dim), (36, red), (16, dim))])

    embers = []
    for beat, (high, wide) in enumerate(((24, 1), (30, 1), (22, 1.06), (10, 0.8))):
        cell = Cell(49, 39)
        for number, x in enumerate((-13, 0, 12)):
            tongue(cell, 24 + x * wide, 35, 8 * wide, high * (0.7 + 0.3 * math.cos(number * 2 + beat * 1.7)), FLAMES, 3 * math.sin(beat * 2 + number))
        embers.append(cell.finished(0.9))
    save("fx-lamp-ember", embers)

    sparks = []
    for beat in range(2):
        cell = Cell(49, 33)
        for size, long, color in ((13, 31, FIRE_DARK), (10, 25, FIRE), (6, 15, FIRE_LIGHT)):
            wave_ = 3 * (1 if beat else -1)
            cell.poly([(32, 16 - size), (22, 16 - size * 0.7 + wave_ * 0.5), (32 - long, 16 + wave_), (22, 16 + size * 0.7 + wave_ * 0.5), (32, 16 + size)], color)
            cell.oval(33, 16, size, size, color)
        cell.oval(36, 14, 3.4, 3, WHITE)
        sparks.append(cell.finished(0.9))
    cell = Cell(49, 33)
    for tips, long, color in ((8, 16, FIRE_DARK), (8, 12, FIRE), (6, 7, FIRE_LIGHT)):
        star(cell, 24, 16, tips, long, long * 0.5, color, 0.2)
    save("fx-lamp-spark", sparks + [cell.finished(0.9)])

    pillars = []
    for beat, (high, wide) in enumerate(((0.36, 0.9), (0.86, 1), (1, 0.92), (0.8, 0.7), (0.34, 0.5))):          # a chimney of fire
        cell = Cell(99, 169)
        for x in (-34, -20, 20, 34):
            tongue(cell, 49 + x * wide, 163, 13 * wide, 46 * high + 8, FLAMES, x * 0.14)
        for part, color in ((1, FIRE_DARK), (0.72, FIRE), (0.42, FIRE_LIGHT), (0.18, WHITE)):
            r, top = 25 * wide * part, 163 - 152 * high * (0.86 + 0.14 * part)
            side = [(49 + r * (1 + 0.18 * math.sin(k * 1.1 + beat * 2)) * (1 - 0.34 * k / 10), 163 - (163 - top) * k / 10) for k in range(11)]
            other = [(49 - r * (1 + 0.18 * math.sin(k * 1.3 + beat * 2 + 1)) * (1 - 0.34 * k / 10), 163 - (163 - top) * k / 10) for k in range(11)]
            cell.poly(side + [(49 + 5 * math.sin(beat * 2), top - 12 * part)] + other[::-1], color)
        for x, r in ((-24, 7), (0, 9), (24, 7)):
            cell.oval(49 + x * wide, 163, r, r * 0.5, STONE_DARK)
        pillars.append(cell.finished())
    save("fx-lamp-magma", pillars)

    novas = []
    for beat, (rx, high) in enumerate(((50, 40), (104, 74), (146, 92), (168, 62), (174, 26))):                    # a ring of fire running outwards
        cell = Cell(359, 139)
        for back in (True, False):
            for k in range(30):
                a = k * math.tau / 30
                if (math.sin(a) < 0) == back:
                    x, low = 179 + math.cos(a) * rx, 112 + math.sin(a) * rx * 0.13
                    tall = high * (0.62 + 0.38 * math.cos(k * 2.4 + beat)) * (0.8 if back else 1)
                    tongue(cell, x, low, 10 + rx * 0.05, tall, FLAMES, math.cos(a) * 8)
            if back and beat < 2:
                star(cell, 179, 84, 11, 56 - beat * 14, 26, FIRE, 0.2)
                star(cell, 179, 84, 9, 38 - beat * 10, 18, FIRE_LIGHT, 0.4)
                cell.oval(179, 84, 13, 13, WHITE)
        novas.append(cell.finished())
    save("fx-lamp-nova", novas)

    air, air_light, air_dark = (222, 208, 178), (250, 242, 222), (170, 146, 176)
    whirls = []
    for beat in range(4):                                                                               # a dust devil: bands round a funnel
        cell = Cell(119, 139)
        for number in range(9):
            y = 132 - number * 14
            r = 12 + number * 4.6
            shift = 5 * math.sin(number * 0.8 + beat * math.pi / 2)
            cell.oval(59 + shift, y, r, 6.4 + number * 0.4, air_dark)
            cell.oval(59 + shift, y - 1.6, r * 0.92, 4.6 + number * 0.3, air)
            at = (beat * 0.25 + number * 0.31) % 1 * 2 - 1
            cell.oval(59 + shift + at * r * 0.6, y, r * 0.3, 2.4, air_light)
        for number in range(6):
            a = beat * math.pi / 2 + number * 1.05
            cell.oval(59 + math.cos(a) * (26 + number * 4), 126 - number * 20, 2.6, 2.2, DUST_DARK)
        whirls.append(cell.finished())
    save("fx-lamp-gale", whirls)
    gusts = []
    for beat, r in enumerate((44, 76, 94)):
        cell = Cell(199, 99)
        for side in (-1, 1):
            for number in range(4):
                x, y = 99 + side * r * (0.5 + number * 0.16), 88 - number * 20
                cell.line([(99 + side * r * 0.24, y + 4), (x, y), (x + side * 14, y - 12)], 8 - beat * 1.6, air if number % 2 else air_light, 1.4)
            cell.line([(99 + side * r * 0.2, 92), (99 + side * r, 92)], 7 - beat, DUST, 2)
        gusts.append(cell.finished())
    save("fx-lamp-gust", gusts)

    claps = []
    for beat in range(3):                                                                               # three bows of pressed air
        cell = Cell(89, 129)
        for number, (x, high, color) in enumerate(((58, 60, (72, 150, 164)), (40, 47, (150, 210, 214)), (24, 34, (226, 246, 244)))):
            x += beat * 4 - 4
            bow = [(x + math.cos(k * math.pi / 20 - math.pi / 2) * high * 0.4, 65 + math.sin(k * math.pi / 20 - math.pi / 2) * high) for k in range(21)]
            thick = 11 - number * 2
            cell.poly(bow + [(a - thick * math.sin(k * math.pi / 20), b) for k, (a, b) in enumerate(bow)][::-1], color)
        claps.append(cell.finished())
    save("fx-lamp-clap", claps)

    def boulder(cell, x, y, r, turn):
        corners = [(x + math.cos(turn + k) * r * (1 + 0.2 * math.sin(k * 2.3)), y + math.sin(turn + k) * r * (0.84 + 0.16 * math.cos(k * 1.7))) for k in (0, 1.05, 2.1, 3.15, 4.2, 5.25)]
        cell.poly(corners, STONE)
        cell.poly([corners[3], corners[4], corners[5], (x, y)], STONE_LIGHT)
        cell.poly([corners[0], corners[1], corners[2], (x, y)], STONE_DARK)

    quakes = []
    for beat, high in enumerate((20, 52, 40, 16)):
        cell = Cell(109, 79)
        for number, x in enumerate((-38, -20, 0, 19, 37)):
            up = high * (0.6 + 0.4 * math.cos(x * 0.05)) * (0.8 + 0.2 * math.sin(number * 2.2))
            cell.poly([(54 + x - 12, 74), (54 + x - 3, 74 - up), (54 + x + 8, 74 - up * 0.8), (54 + x + 13, 74)], STONE_DARK if number % 2 else STONE)
            if beat:
                boulder(cell, 54 + x * 1.1, 74 - up - 8 * beat + 4, 6 - beat * 0.6, number + beat)
        for x in range(-45, 46, 15):
            cell.oval(54 + x, 73, 9 + beat, 5, DUST if (x // 15) % 2 else DUST_LIGHT)
        quakes.append(cell.finished())
    save("fx-lamp-quake", quakes)

    slabs = []
    for beat in range(3):
        cell = Cell(119, 89)
        for number, (x, high) in enumerate(((20, 28), (42, 50), (66, 74), (88, 52), (104, 26))):
            high *= 0.86 + 0.14 * math.sin(number * 2 + beat * 2)
            cell.poly([(x - 15, 84), (x + 2, 84 - high), (x + 14, 84 - high * 0.7), (x + 16, 84)], STONE_DARK if number % 2 else STONE)
            cell.poly([(x - 6, 80), (x + 2, 84 - high), (x + 9, 84 - high * 0.8), (x + 4, 80)], STONE_LIGHT)
        for x in range(8, 116, 13):
            cell.oval(x, 82, 10, 5 + 2 * math.sin(x + beat), DUST if x % 2 else DUST_LIGHT)
        slabs.append(cell.finished())
    save("fx-lamp-slab", slabs)

    splinters = []
    for beat in range(2):
        cell = Cell(39, 19)
        cell.poly([(2, 9), (22, 3 + beat), (37, 9), (22, 15 - beat)], ROSE)
        cell.poly([(2, 9), (22, 15 - beat), (37, 9), (20, 10)], ROSE_DARK)
        cell.poly([(10, 7.6), (22, 4 + beat), (33, 8)], ROSE_LIGHT)
        splinters.append(cell.finished(0.9))
    cell = Cell(39, 19)
    for k in range(7):
        a = k * 0.9
        cell.poly([(19 + math.cos(a) * 3, 9 + math.sin(a) * 3), (19 + math.cos(a - 0.2) * 10, 9 + math.sin(a - 0.2) * 6), (19 + math.cos(a) * 17, 9 + math.sin(a) * 8.6)], ROSE if k % 2 else ROSE_LIGHT)
    save("fx-lamp-splinter", splinters + [cell.finished(0.8)])

    prisms = []
    for beat in range(3):                                                                               # a pane as high as he is; a glint runs over it
        cell = Cell(59, 99)
        corners = [(16, 96), (6, 60), (14, 22), (32, 2), (50, 24), (54, 62), (42, 96)]
        cell.poly(corners, ROSE)
        cell.poly([corners[0], corners[1], corners[2], (28, 50)], ROSE_DARK)
        cell.poly([corners[2], corners[3], (28, 50)], ROSE_LIGHT)
        cell.poly([corners[4], corners[5], (28, 50)], ROSE_LIGHT if beat != 1 else WHITE)
        cell.poly([corners[5], corners[6], (28, 50)], ROSE_DARK)
        y = 76 - beat * 24
        cell.poly([(12, y + 10), (46, y - 14), (46, y - 6), (12, y + 18)], WHITE)
        prisms.append(cell.finished())
    save("fx-lamp-prism", prisms)

    hedges, spires = [], []
    for part in (0.5, 1, 0.94, 0.4):
        cell = Cell(79, 99)
        for x, wide, high, turn in ((-22, 13, 46, -0.42), (22, 13, 50, 0.42), (-10, 17, 74, -0.16), (12, 16, 66, 0.2), (0, 18, 90, 0.02)):
            quartz(cell, 39 + x * 0.8, 95, wide, high, turn, part)
        for x in (-26, -9, 9, 26):
            cell.oval(39 + x, 94, 10, 4.4, STONE if x % 2 else STONE_DARK)
        hedges.append(cell.finished())
        cell = Cell(139, 159)
        for x, wide, high, turn in ((-46, 20, 70, -0.5), (46, 20, 74, 0.5), (-26, 24, 108, -0.24), (28, 23, 100, 0.26), (-9, 26, 130, -0.07), (10, 28, 148, 0.05), (-36, 15, 44, -0.2), (37, 15, 42, 0.2)):
            quartz(cell, 69 + x * 0.8, 154, wide, high, turn, part)
        for x in range(-52, 53, 15):
            cell.oval(69 + x, 153, 12, 5, STONE if (x // 15) % 2 else STONE_DARK)
        spires.append(cell.finished())
    save("fx-lamp-hedge", hedges)
    save("fx-lamp-spire", spires)


def ring_star(size, color, light):
    cell = Cell(139, 119)
    for k in range(12):
        a = k * math.tau / 12 + 0.2
        cell.line([(69 + math.cos(a) * size * 0.6, 71 + math.sin(a) * size * 0.5), (69 + math.cos(a) * size * 1.14, 71 + math.sin(a) * size * 0.86)], 5, color if k % 2 else light, 1)
    return cell.finished()


def shades():
    """What the speed form leaves behind: himself, once all blue and once all black. Taken from his sheet, so it has to be made again
    when he gets other pictures: lamplighter.py effects."""
    sheet, pictures = Image.open(OUT / "lamplighter-whisk.bmp").convert("RGB"), []
    for cell in (46, 50):                                                                               # blur, everywhere
        left, top = cell % 10 * 120, cell // 10 * 120
        him = np.asarray(sheet.crop((left, top, left + 119, top + 119))).astype(np.float32)
        light = him.max(axis=2, keepdims=True) / 255
        for low, high in (((16, 40, 130), (96, 184, 255)), ((12, 12, 18), (66, 74, 104))):
            color = np.array(low, np.float32) * (1 - light) + np.array(high, np.float32) * light
            solid = (him.sum(axis=2, keepdims=True) > 0) * 255
            pictures.append(Image.fromarray(np.dstack([color, solid]).round().astype(np.uint8), "RGBA"))
    save("fx-lamp-shade", pictures)


# ---- Sounds ------------------------------------------------------------------------------------------------------

def sounds():
    rate, random = 22050, np.random.default_rng(404)

    def write(name, seconds, peak, make):
        t = np.arange(int(rate * seconds)) / rate
        sound = make(t, random.standard_normal(t.size))
        sound = sound * np.minimum(1, t * 900) * np.minimum(1, (t[-1] - t) * 90)
        sound = sound - sound.mean()
        sound = sound * peak / np.abs(sound).max()
        with wave.open(str(OUT / f"fx-lamp-{name}.wav"), "wb") as file:
            file.setparams((1, 2, rate, 0, "NONE", ""))
            file.writeframes((sound * 32767).astype("<i2").tobytes())

    def low(hiss, n):
        return np.convolve(hiss, np.ones(n) / n, "same") * math.sqrt(n)

    def tone(t, start, slope=0.0):
        return np.sin(2 * np.pi * (start * t + slope * t * t))

    def at(t, start, make):
        """make, begun at `start` seconds."""
        later = np.maximum(0, t - start)
        return np.where(t >= start, make(later), 0)

    def bell(t, pitch, fade):
        return sum(tone(t, pitch * part) * loud * np.exp(-t * fade * (1 + k * 0.5)) for k, (part, loud) in enumerate(((1, 1), (2.76, 0.5), (5.4, 0.25))))

    write("dial", 0.24, 0.42, lambda t, h: h * np.exp(-t * 260) + at(t, 0.05, lambda u: h * np.exp(-u * 240))
          + at(t, 0.1, lambda u: (np.sign(tone(u, 1320)) * 0.4 + tone(u, 1320) * 0.5) * (u < 0.11)))
    write("on", 0.5, 0.42, lambda t, h: (tone(t, 330, 620) + tone(t, 495, 930) * 0.5) * np.sin(np.pi * np.minimum(1, t / t[-1]) ** 0.6) + low(h, 6) * 0.16 * np.exp(-t * 9))
    write("off", 0.86, 0.42, lambda t, h: sum(at(t, start, lambda u: np.sign(tone(u, 880)) * 0.4 * (u < 0.09)) for start in (0, 0.15))
          + at(t, 0.32, lambda u: (tone(u, 520, -440) + np.sign(tone(u, 260, -220)) * 0.24) * np.exp(-u * 3.4)))
    write("flame", 0.36, 0.44, lambda t, h: low(h, 9) * np.sin(np.pi * np.minimum(1, t / t[-1]) ** 0.55) * (0.8 + 0.2 * tone(t, 26)) + tone(t, 90, -60) * 0.5 * np.exp(-t * 12))
    write("magma", 0.7, 0.56, lambda t, h: low(h, 14) * np.exp(-t * 4) * (0.7 + 0.3 * tone(t, 19)) + tone(t, 64, -20) * 0.9 * np.exp(-t * 5))
    write("nova", 1.0, 0.74, lambda t, h: tone(t, 70, -24) * np.exp(-t * 3.6) + low(h, 18) * 0.7 * np.exp(-t * 3.4) + low(h, 4) * 0.3 * np.exp(-t * 14))
    write("zip", 0.2, 0.34, lambda t, h: (tone(t, 900, 5200) + (h - low(h, 4) * 0.4) * 0.35) * np.sin(np.pi * t / t[-1]) ** 1.4)
    write("nick", 0.08, 0.36, lambda t, h: (h - low(h, 3) * 0.5) * np.exp(-t * 90) + tone(t, 1500, -6000) * 0.5 * np.exp(-t * 70))
    write("gale", 0.9, 0.4, lambda t, h: low(h, 7) * np.sin(np.pi * t / t[-1]) * (0.6 + 0.4 * tone(t, 9)) + tone(t, 300, 260) * 0.24 * np.sin(np.pi * t / t[-1]))
    write("bass", 0.32, 0.66, lambda t, h: tone(t, 70, -60) * np.exp(-t * 14) + low(h, 24) * 0.3 * np.exp(-t * 36))
    write("clap", 0.6, 0.74, lambda t, h: (h - low(h, 3) * 0.4) * 0.6 * np.exp(-t * 60) + tone(t, 74, -44) * np.exp(-t * 7) + low(h, 10) * 0.3 * np.exp(-t * 9))
    write("quake", 0.9, 0.76, lambda t, h: tone(t, 52, -14) * np.exp(-t * 4) + low(h, 34) * 0.7 * np.exp(-t * 3.6) * (0.7 + 0.3 * tone(t, 14)))
    write("chime", 0.5, 0.32, lambda t, h: bell(t, 1568, 9) + at(t, 0.04, lambda u: bell(u, 2093, 10) * 0.7))
    write("shatter", 0.56, 0.4, lambda t, h: sum(at(t, k * 0.036, lambda u, k=k: bell(u, 1700 + (k * 797) % 1900, 26) * (0.9 - k * 0.08)) for k in range(9))
          + (h - low(h, 3) * 0.5) * 0.5 * np.exp(-t * 34))


def make(figures=True):
    if figures:
        for form, (draw, poses) in FIGURES.items():
            name = "lamplighter" + (f"-{form}" if form else "")
            pack(full_poses.write_strips(name, draw, poses), "--fighter", "lamplighter", *(["--form", form] if form else []))
    effects()
    shades()
    sounds()


if __name__ == "__main__":
    make("effects" not in sys.argv[1:])

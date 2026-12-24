#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 OpenLF2 contributors
"""Placeholder art of the six fighters that came last, and of what they throw, call and open. Used by
make_placeholders.py. All of it is original."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from make_placeholders import INK, OUT, body, hands, legs, point, turned, with_angles

FINE = 4                                      # effects are drawn this many times as large
WHITE, SILVER, STEEL = (250, 250, 246), (200, 206, 218), (128, 136, 156)


# ---- Fighters ----------------------------------------------------------------------------------------------------

def along(p, up, height, forward=0.0):
    return point(point(p, up, height), up - 90, forward)


def portal_scientist(pose):
    """An alpaca professor: a tall woolly neck, a cloud of light blue curls, round glasses, a white coat with a pen in
    its pocket and a green bow tie."""
    coat, coat_dark, wool, wool_dark = (246, 246, 250), (196, 204, 220), (142, 208, 246), (92, 160, 214)
    face, face_dark, green, trousers = (240, 224, 200), (206, 180, 150), (72, 214, 120), (92, 84, 112)
    s, j = body(6.0, pose, {"leg": 10.5, "arm": 8.8, "torso": 15})
    with_angles(j, pose)
    hip, neck, up, lean = j["hip"], j["neck"], j["up"], j["lean"]
    hands(s, j, "far", coat_dark, 4.8, face_dark, 4.6)
    legs(s, j, "leg2", (66, 60, 84), 4.8, INK)
    for swing, color in ((-26, coat_dark), (-8, coat)):
        s.shape(hip, up + 180 + lean * 0.4 + swing, [(-4, -2), (4, -2), (5.4, 11), (-5, 11)], color)
    legs(s, j, "leg", trousers, 5, (60, 52, 60))
    s.shape(hip, up, [(-5.4, -2), (5.4, -2), (6.4, 14), (3.4, 17), (-4.4, 17), (-6.6, 13)], coat)
    s.shape(hip, up, [(2, 1), (5, 1), (5.8, 13), (3, 16)], (112, 122, 160))
    s.limb(along(hip, up, 9, -3), along(hip, up, 11.6, -3), 1.2, green)
    tilt = j["head_up"]
    top = point(neck, tilt, 9)
    s.limb(neck, top, 6.4, wool, 5.6)
    for height, side in ((1, -2.6), (3.4, 2.4), (5.8, -2.4)):
        s.dot(along(neck, tilt, height, side), 3.8, wool_dark if side < 0 else wool)
    s.limb(along(neck, tilt, 0.4, 1), along(neck, tilt, 1.6, 5), 2.6, green)
    s.dot(along(neck, tilt, 1, 3), 2, (34, 130, 70))
    skull = point(top, tilt, 2.4)
    for side in (-4.2, -1.6):                                                        # ears
        s.limb(along(skull, tilt, 4, side), along(skull, tilt, 10, side - 2.4), 2.6, face_dark if side < -2 else face, 1)
    s.dot(skull, 9.6, face)
    s.limb(along(skull, tilt, -1, 2), along(skull, tilt, -1.8, 7), 5.4, face, 4.4)   # the muzzle
    s.dot(along(skull, tilt, -0.6, 9), 1.8, face_dark)
    for height, side, size in ((5.4, -4, 5), (7.4, -0.6, 6), (5.8, 3.2, 4.8), (2.6, -5.2, 4.6), (9.4, 1.4, 4), (8.8, -3.8, 4.2)):
        s.dot(along(skull, tilt, height, side), size, wool)
    for height, side in ((6, -3), (8.2, 0.4), (3, -4.6)):
        s.dot(along(skull, tilt, height, side), 2, wool_dark)
    s.dot(along(skull, tilt, 1.4, 3.2), 5, INK)
    s.dot(along(skull, tilt, 1.4, 3.2), 3.8, (206, 250, 226))
    s.dot(along(skull, tilt, 1.4, 4), 1.6, INK)
    hand, angle = hands(s, j, "near", coat, 5.2, face, 4.8)
    s.limb(point(hand, angle, -1), point(hand, angle, 5), 3, STEEL, 2)               # the little ray lamp
    s.dot(point(hand, angle, 6), 2.8, green)
    return turned(s, pose)


def jack(pose):
    """A wind-up box on two feet: a blue crate with a crank, a spring neck, a round wooden head in a knitted cap, boxing
    gloves on springs."""
    blue, dark, glove, wood, brass = (62, 124, 232), (38, 78, 168), (104, 190, 255), (236, 196, 146), (232, 184, 76)
    s, j = body(8.0, pose, {"leg": 4.4, "arm": 6.4, "torso": 12, "shoulder": 3})
    with_angles(j, pose)
    hip, up = j["hip"], j["up"]

    def spring(a, b, size, color):
        steps = 7
        for step in range(steps):
            t0, t1 = step / steps, (step + 1) / steps
            turn = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) + 90
            p, q = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (t0, t1)]
            side = size if step % 2 else -size
            s.limb(point(p, turn, -side), point(q, turn, side), 1.2, color)

    def boxer(name, color):
        shoulder, elbow, hand = j[name]
        base = along(shoulder, up, -4)
        end = (hand[0] + base[0] - shoulder[0], hand[1] + base[1] - shoulder[1])
        spring(base, end, 1.6, SILVER)
        s.dot(end, 7, color, 6.4)
        s.dot(point(end, j[name + "_angle"] + 100, 2.4), 3.4, color)

    boxer("far", (66, 138, 214))
    legs(s, j, "leg2", STEEL, 2.6, dark)
    legs(s, j, "leg", SILVER, 2.6, blue)
    s.shape(hip, up, [(-8, -1), (8, -1), (8, 11), (-8, 11)], blue)
    s.shape(hip, up, [(-8, -1), (-4.6, -1), (-4.6, 11), (-8, 11)], dark)
    s.shape(hip, up, [(-8.8, 9.4), (8.8, 9.4), (8.8, 11.6), (-8.8, 11.6)], brass)
    s.shape(hip, up, [(1.8, 1.4), (5, 4.6), (1.8, 7.8), (-1.4, 4.6)], brass)         # a diamond on the front
    s.limb(along(hip, up, 4, -8), along(hip, up, 4, -11), 1.4, brass)
    s.limb(along(hip, up, 4, -11), along(hip, up, 8, -11.4), 1.4, brass)
    s.dot(along(hip, up, 8, -11.4), 2.6, (206, 70, 70))
    tilt = j["head_up"]
    head = point(point(hip, up, 11), tilt, 9)
    spring(point(hip, up, 11.4), head, 2.4, SILVER)
    s.dot(head, 10, wood)
    s.shape(head, tilt, [(-5.4, 1.4), (5.4, 1.4), (3.6, 6), (-1, 8), (-6, 5)], blue)
    s.limb(along(head, tilt, 6.6, -1), along(head, tilt, 3, -8), 3, blue, 1.6)
    s.dot(along(head, tilt, 2, -8.6), 3.4, WHITE)
    for side in (1, 3.8):
        s.dot(along(head, tilt, -0.6, side), 1.8, INK)
    s.dot(along(head, tilt, -2, 5), 2.2, (226, 110, 96))
    boxer("near", glove)
    return turned(s, pose)


def crystal_chemist(pose):
    """A stout toad in a yellow hazard suit: a round window in the hood, a hump of an air tank, orange gloves and a tray
    of blue crystals on the belt."""
    suit, suit_dark, skin, belly = (250, 210, 56), (206, 156, 34), (110, 168, 84), (206, 222, 150)
    glove, boot, glass, crystal, ice = (240, 128, 52), (74, 70, 84), (176, 226, 236), (46, 146, 255), (170, 224, 255)
    s, j = body(6.2, pose, {"leg": 8, "arm": 8.4, "torso": 15, "shoulder": 4})
    with_angles(j, pose)
    hip, up = j["hip"], j["up"]
    s.limb(along(hip, up, 4, -8), along(hip, up, 14, -8.6), 7, STEEL)                 # the tank
    s.dot(along(hip, up, 17, -8.4), 2.6, glove)
    hands(s, j, "far", suit_dark, 6, glove, 6)
    legs(s, j, "leg2", suit_dark, 7, boot)
    legs(s, j, "leg", suit, 7.4, boot)
    s.dot(along(hip, up, 6, 0.6), 20, suit, 19)
    s.dot(along(hip, up, 12, 0), 17, suit, 14)
    s.limb(along(hip, up, 1.6, -9), along(hip, up, 1.6, 10), 3, boot)
    for side, high in ((2, 4.4), (5, 6), (8, 4.4)):
        s.shape(along(hip, up, 1.6, side), up, [(-1.6, 0), (1.6, 0), (1.2, high * 0.7), (0, high), (-1.2, high * 0.7)], crystal)
        s.limb(along(hip, up, 2.4, side - 0.4), along(hip, up, high, side - 0.2), 0.8, ice)
    s.limb(along(hip, up, 6, -2.4), along(hip, up, 13, -2.4), 1.2, suit_dark)
    tilt = j["head_up"]
    skull = along(point(hip, up, 17), tilt, 5, 0.6)
    s.dot(skull, 17, suit, 15.6)
    for side in (-2, 5):                                                             # its eyes push the hood up
        s.dot(along(skull, tilt, 6.4, side), 6, suit)
    s.dot(along(skull, tilt, -0.2, 2.2), 13, boot, 11.6)
    s.dot(along(skull, tilt, -0.2, 2.2), 11.4, glass, 10)
    s.dot(along(skull, tilt, -1.4, 2.4), 9.8, skin, 7.4)
    s.dot(along(skull, tilt, -3, 2.8), 7, belly, 3.6)
    for side in (-0.6, 5):
        s.dot(along(skull, tilt, 2, side), 4, skin)
        s.dot(along(skull, tilt, 2.2, side + 0.4), 2.8, (255, 206, 80))
        s.dot(along(skull, tilt, 2.2, side + 0.8), 1.4, INK)
    s.limb(along(skull, tilt, -2, -0.6), along(skull, tilt, -2, 6), 0.9, INK)
    hands(s, j, "near", suit, 6.4, glove, 6.6)
    return turned(s, pose)


def notebook_strategist(pose):
    """An owl who runs a library: round head with two tufts, amber eyes, a tan blazer, a red tie, a fat ledger under one
    wing."""
    tan, tan_dark, red, feather, dark = (206, 168, 112), (160, 122, 76), (206, 48, 52), (132, 96, 72), (92, 66, 54)
    pale, amber, shirt, trousers = (238, 216, 180), (255, 190, 60), (250, 246, 238), (78, 70, 88)
    s, j = body(6.2, pose, {"leg": 10.6, "arm": 8.6, "torso": 15})
    with_angles(j, pose)
    hip, neck, up, lean = j["hip"], j["neck"], j["up"], j["lean"]
    for swing, long in ((20, 9), (34, 8)):                                           # tail feathers
        s.limb(hip, point(hip, up + 180 - swing + lean * 0.4, long), 4, dark, 2.4)
    hand, _ = hands(s, j, "far", tan_dark, 4.4, feather, 4)
    s.shape(hand, up, [(-4.4, -5.6), (4.4, -5.6), (4.4, 5.6), (-4.4, 5.6)], (62, 42, 70))    # the ledger
    s.shape(hand, up, [(-3.2, -5), (4.8, -5), (4.8, -3.8), (-3.2, -3.8)], shirt)
    s.shape(hand, up, [(-1.6, 0), (2.2, 0), (2.2, 2.6), (-1.6, 2.6)], amber)
    for name, color in (("leg2", (56, 50, 66)), ("leg", trousers)):
        legs(s, j, name, color, 4.6, amber if name == "leg" else (196, 138, 44))
    s.shape(hip, up, [(-5, -2.4), (5, -2.4), (6, 13), (3, 17), (-4, 17), (-6, 12)], tan)
    s.shape(hip, up, [(1.4, 3), (4.4, 6), (5.4, 15), (2, 17)], shirt)
    s.shape(hip, up, [(2.8, 16), (4.4, 15.4), (4.6, 7), (3.2, 4.6), (2.2, 7)], red)
    s.limb(along(hip, up, 2, 1), along(hip, up, 15, 1.4), 1, tan_dark)
    tilt = j["head_up"]
    skull = point(neck, tilt, 5.6)
    s.dot(skull, 14, feather, 13)
    for side, lean_out in ((-4, -4.4), (4, 3)):
        s.limb(along(skull, tilt, 4, side), along(skull, tilt, 10.4, side + lean_out), 3.6, dark, 0.8)
    for side in (-0.6, 5):
        s.dot(along(skull, tilt, 0.6, side), 6.8, pale)
        s.dot(along(skull, tilt, 0.6, side + 0.3), 4.6, amber)
        s.dot(along(skull, tilt, 0.6, side + 0.8), 2.4, INK)
    s.limb(along(skull, tilt, 4.4, -4), along(skull, tilt, 2.8, 2), 1.4, dark)       # a stern brow
    s.limb(along(skull, tilt, 2.8, 2.6), along(skull, tilt, 4.4, 8), 1.4, dark)
    s.shape(skull, tilt, [(1.6, -1), (4.4, -1), (3.6, -4.6)], (236, 150, 60))
    hand, angle = hands(s, j, "near", tan, 4.8, feather, 4.4)
    s.limb(hand, point(hand, angle + 40, 9), 1, shirt)                               # the quill
    s.limb(point(hand, angle + 40, 4), point(hand, angle + 40, 10), 2.8, shirt, 1)
    return turned(s, pose)


def monster_trainer(pose):
    """A beaver ranger: a red knitted cap with a bobble, a blue padded vest, a flat tail, big teeth, striped capsules on
    a shoulder belt."""
    fur, fur_dark, red, red_dark = (166, 110, 70), (120, 76, 50), (222, 50, 48), (160, 32, 40)
    blue, blue_dark, cream, boot = (58, 118, 210), (38, 80, 154), (240, 214, 176), (76, 62, 60)
    s, j = body(6.2, pose, {"leg": 9.4, "arm": 8.4, "torso": 14.5, "shoulder": 3.4})
    with_angles(j, pose)
    hip, neck, up, lean = j["hip"], j["neck"], j["up"], j["lean"]
    root = along(hip, up, 1, -4)                                                     # the tail
    tip = point(root, up + 112, 14)
    s.limb(root, point(root, up + 112, 5), 4, fur_dark, 8)
    s.limb(point(root, up + 112, 6), tip, 9, (92, 62, 48), 7.4)
    for step in (6, 9, 12):
        s.limb(point(point(root, up + 112, step), up + 22, -3), point(point(root, up + 112, step), up + 22, 3), 0.8, fur_dark)
    hands(s, j, "far", fur_dark, 5, fur_dark, 5.6)
    legs(s, j, "leg2", (120, 108, 82), 6, boot)
    legs(s, j, "leg", (152, 138, 104), 6.2, boot)
    s.shape(hip, up, [(-6, -2), (6, -2), (7.4, 6), (6.6, 14), (3, 17), (-4, 17), (-7, 13), (-7, 4)], blue)
    s.shape(hip, up, [(1.6, -2), (6, -2), (7.4, 6), (6.4, 14), (3.4, 15.6)], cream)
    for height in (3, 7, 11):
        s.limb(along(hip, up, height, -6.8), along(hip, up, height, 1.4), 1, blue_dark)
    s.limb(along(hip, up, 15.6, -4.4), along(hip, up, 1, 6), 2.2, boot)
    for part in (0.35, 0.6, 0.85):
        spot = along(hip, up, 15.6 - 14.6 * part, -4.4 + 10.4 * part)
        s.dot(spot, 2.8, red, 3.8)
        s.dot((spot[0], spot[1] + 0.8), 2, WHITE)
    tilt = j["head_up"]
    skull = along(neck, tilt, 5, 0.6)
    s.dot(along(skull, tilt, 2.4, -5.4), 4, fur_dark)
    s.dot(skull, 12.4, fur, 11.6)
    s.dot(along(skull, tilt, -2, 4), 7.6, cream, 5.8)
    s.shape(skull, tilt, [(3.4, -3.6), (6.6, -3.6), (6.4, -7), (3.8, -7)], WHITE)
    s.limb(along(skull, tilt, -3.8, 5), along(skull, tilt, -6.8, 5.1), 0.6, STEEL)
    s.dot(along(skull, tilt, -0.2, 7), 3, INK, 2.2)
    s.dot(along(skull, tilt, 1.6, 3), 2.2, INK)
    s.shape(skull, tilt, [(-7, 2.6), (6.6, 3.4), (5.6, 8), (1, 11.4), (-4.4, 10), (-7, 6)], red)
    s.limb(along(skull, tilt, 3.4, -6.4), along(skull, tilt, 4, 6.2), 3, red_dark)
    s.dot(along(skull, tilt, 12, -2), 5, WHITE)
    hands(s, j, "near", fur, 5.4, fur, 6)
    return turned(s, pose)


def shadow_vigilante(pose):
    """A lamplighter whose head is a street lamp: a black iron frame around yellow glass, a little roof with a knob, a
    long charcoal raincoat and a black scarf that flies behind."""
    coal, coal_dark, black, yellow = (78, 80, 94), (54, 54, 68), (34, 32, 42), (255, 212, 64)
    glow, iron, boot = (255, 244, 176), (46, 44, 56), (40, 36, 46)
    s, j = body(6.3, pose, {"leg": 11, "arm": 9, "torso": 15.6, "shoulder": 3.4})
    with_angles(j, pose)
    hip, neck, up, lean = j["hip"], j["neck"], j["up"], j["lean"]
    for swing, long, width in ((58, 20, 5), (76, 17, 4)):                            # the scarf
        middle, tip = point(neck, up + 180 - swing, long * 0.5), point(neck, up + 180 - swing + 16, long)
        s.limb(neck, middle, 4, black, width)
        s.limb(middle, tip, width, black, 2)
    hands(s, j, "far", coal_dark, 5, yellow, 4.6)
    legs(s, j, "leg2", (40, 40, 52), 5.2, boot)
    for swing, color in ((-24, coal_dark), (-4, coal)):
        s.shape(hip, up + 180 + lean * 0.4 + swing, [(-4.4, -2), (4.4, -2), (5.6, 10), (-5.4, 11)], color)
    legs(s, j, "leg", (52, 52, 66), 5.4, boot)
    s.shape(hip, up, [(-5.2, -2), (5.2, -2), (7.4, 14), (3.6, 17.4), (-4.6, 17.4), (-7.4, 13)], coal)
    s.shape(hip, up, [(-5.4, 1), (5.4, 1), (5.8, 3.6), (-5.6, 3.6)], yellow)
    s.limb(along(hip, up, 4, 3), along(hip, up, 15, 4), 1, coal_dark)
    for height in (6.4, 9.8, 13.2):
        s.dot(along(hip, up, height, 5), 1.7, yellow)
    s.limb(along(neck, up, 1, -4), along(neck, up, 1, 4.6), 4, black)
    tilt = j["head_up"]
    base = point(neck, tilt, 2.4)
    s.shape(base, tilt, [(-3.4, 0), (3.4, 0), (6.4, 9), (-6.4, 9)], yellow)
    s.shape(base, tilt, [(-1.4, 1), (1.6, 1), (2.6, 7.6), (-2.4, 7.6)], glow)
    for x0, x1 in ((-3.6, -6.6), (3.6, 6.6)):
        s.limb(along(base, tilt, 0, x0), along(base, tilt, 9, x1), 1.2, iron)
    s.limb(along(base, tilt, 0, -3.8), along(base, tilt, 0, 3.8), 1.6, iron)
    for side in (0.6, 4):
        s.limb(along(base, tilt, 4.2, side), along(base, tilt, 6.2, side + 0.4), 1.5, INK)
    s.shape(base, tilt, [(-8, 8.6), (8, 8.6), (3, 13.4), (-3, 13.4)], iron)
    s.dot(along(base, tilt, 14.6, 0), 3, yellow)
    hands(s, j, "near", coal, 5.4, yellow, 5)
    return turned(s, pose)


def rubber_pirate(pose):
    """A rubber duck captain: shiny yellow, a fat orange bill, a red coat with brass buttons, a blue two-cornered hat with
    an anchor pin, a beard of soap foam."""
    yellow, shade, shine, orange = (255, 212, 52), (222, 164, 34), (255, 244, 170), (246, 134, 44)
    red, red_dark, blue, blue_dark, brass = (214, 50, 48), (152, 32, 40), (52, 92, 196), (34, 60, 140), (240, 196, 84)
    s, j = body(6.3, pose, {"leg": 8.6, "arm": 9, "torso": 14.5, "shoulder": 3})
    with_angles(j, pose)
    hip, neck, up, lean = j["hip"], j["neck"], j["up"], j["lean"]
    s.shape(hip, up, [(-5, 0), (-13, 8), (-10, 0), (-5, -4)], shade)                 # the tail
    hands(s, j, "far", red_dark, 5, shade, 6)
    for name, color in (("leg2", (198, 100, 34)), ("leg", orange)):
        knee, foot, turn = j[name]
        s.limb(hip, knee, 6 if name == "leg" else 5.6, yellow if name == "leg" else shade, 3.4)
        s.limb(knee, foot, 3, color)
        s.limb(foot, point(foot, turn + 82, 6), 3.4, color, 4.6)
    s.dot(along(hip, up, 4, 0.6), 16.4, yellow, 15)
    s.shape(hip, up, [(-7.4, -3), (2, -3), (4, 6), (3, 16.6), (-5, 16.6), (-8.4, 8)], red)
    s.shape(hip, up, [(-7.4, -3), (-4.4, -3), (-5, 12), (-6.4, 12), (-8.4, 8)], red_dark)
    s.limb(along(hip, up, 1.4, -7.6), along(hip, up, 1.4, 8), 2.4, blue_dark)
    s.dot(along(hip, up, 1.4, 4), 3.4, brass)
    for height in (5.4, 9, 12.6):
        s.dot(along(hip, up, height, 1.8), 1.7, brass)
    tilt = j["head_up"]
    skull = along(neck, tilt, 5.4, 1)
    s.dot(skull, 13.2, yellow, 12.4)
    s.dot(along(skull, tilt, 1.8, -3.4), 2.8, shine)
    for height, side, size in ((-4.6, 2, 4.4), (-6, 5, 4.4), (-7.8, 3, 3.6), (-4.4, 6.6, 3.4)):
        s.dot(along(skull, tilt, height, side), size, WHITE)
    s.limb(along(skull, tilt, -1, 4.6), along(skull, tilt, -0.4, 10.4), 4.4, orange, 3)
    s.limb(along(skull, tilt, -1.6, 5), along(skull, tilt, -1.4, 10), 0.8, (186, 84, 24))
    s.dot(along(skull, tilt, 2, 3.8), 3.6, WHITE)
    s.dot(along(skull, tilt, 2, 4.4), 2, INK)
    s.shape(skull, tilt, [(-10.6, 5.2), (-6, 3.4), (6, 3.8), (10.4, 6.4), (5.6, 9), (0, 13), (-5.4, 9.4)], blue)
    s.limb(along(skull, tilt, 4.4, -7), along(skull, tilt, 5, 7.6), 1.6, brass)
    s.dot(along(skull, tilt, 8.4, 0.6), 3.4, brass)
    hands(s, j, "near", red, 5.4, yellow, 6.4)
    return turned(s, pose)


# ---- Effects -----------------------------------------------------------------------------------------------------

class Cell:
    """One picture of an effect, drawn large in its own pixels."""

    def __init__(self, width, height):
        self.size, self.image = (width, height), Image.new("RGBA", (width * FINE, height * FINE), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.image)

    def oval(self, x, y, rx, ry, color):
        self.draw.ellipse([(x - rx) * FINE, (y - ry) * FINE, (x + rx) * FINE, (y + ry) * FINE], fill=color)

    def poly(self, points, color):
        self.draw.polygon([(x * FINE, y * FINE) for x, y in points], fill=color)

    def line(self, points, width, color, end=None):
        """A round line that may get thinner towards its end."""
        points = [np.array(p, float) for p in points]
        total = sum(np.hypot(*(b - a)) for a, b in zip(points, points[1:])) or 1
        gone = 0.0
        for a, b in zip(points, points[1:]):
            long = np.hypot(*(b - a))
            for step in range(int(long * 2) + 1):
                p = a + (b - a) * min(1, step / max(1, long * 2))
                size = (width + ((end if end is not None else width) - width) * (gone + long * min(1, step / max(1, long * 2))) / total) / 2
                self.oval(p[0], p[1], size, size, color)
            gone += long

    def turned(self, degrees):
        self.image = self.image.rotate(-degrees, Image.Resampling.BICUBIC)
        self.draw = ImageDraw.Draw(self.image)
        return self

    def finished(self, outline=1.1):
        picture = self.image
        if outline:
            size = max(3, int(outline * FINE * 2) | 1)
            around = Image.new("RGBA", picture.size, INK + (255,))
            around.putalpha(picture.getchannel("A").filter(ImageFilter.MaxFilter(size)))
            around.alpha_composite(picture)
            picture = around
        return picture.resize(self.size, Image.Resampling.LANCZOS)


def curve(points, steps=24):
    """A smooth line through the points."""
    points = [np.array(p, float) for p in points]
    padded = [points[0] * 2 - points[1]] + points + [points[-1] * 2 - points[-2]]
    line = []
    for i in range(1, len(padded) - 2):
        a, b, c, d = padded[i - 1:i + 3]
        for step in range(steps):
            t = step / steps
            line.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return line + [tuple(points[-1])]


def save(name, pictures):
    """Pictures below each other with one empty pixel after each; index 0 is the see-through black."""
    width, height = pictures[0].size
    sheet = Image.new("RGBA", (width + 1, (height + 1) * len(pictures)), (0, 0, 0, 0))
    for index, picture in enumerate(pictures):
        sheet.paste(picture, (0, index * (height + 1)))
    pixels = np.array(sheet)
    solid = pixels[..., 3] > 127
    colors = Image.fromarray(np.where(solid[..., None], np.maximum(pixels[..., :3], 10), 10).astype(np.uint8), "RGB")
    reduced = colors.quantize(200, dither=Image.Dither.NONE)
    indexes = np.where(solid, np.array(reduced) + 1, 0).astype(np.uint8)
    image = Image.fromarray(indexes, "P")
    palette = [0, 0, 0] + reduced.getpalette()[:600]
    image.putpalette(palette + [0] * (768 - len(palette)))
    image.save(OUT / f"{name}.bmp")


def effects():
    lime, green, deep, mint = (120, 255, 130), (52, 214, 96), (20, 130, 70), (214, 255, 214)

    def portal(cell, x, y, rx, ry, phase):
        cell.oval(x, y, rx, ry, deep)
        cell.oval(x, y, rx * 0.88, ry * 0.88, green)
        for arm in range(3):
            points = []
            for step in range(16):
                angle, far = phase + arm * 2.094 + step * 0.24, 0.84 - step * 0.05
                points.append((x + math.cos(angle) * rx * far, y + math.sin(angle) * ry * far))
            cell.line(points, min(rx, ry) * 0.22, lime, 1)
        cell.oval(x, y, rx * 0.22, ry * 0.22, mint)

    # Portal Scientist
    bolts = []
    for shift in (0, 3):
        cell = Cell(39, 19)
        cell.line([(5 + shift, 9.5), (32, 9.5)], 6, green)
        cell.line([(9 + shift, 9.5), (31, 9.5)], 2.6, mint)
        bolts.append(cell.finished(0))
    cell = Cell(39, 19)
    for step in range(8):
        cell.line([(20, 9.5), (20 + math.cos(step * 0.785) * 9, 9.5 + math.sin(step * 0.785) * 8)], 3, lime, 1)
    cell.oval(20, 9.5, 4, 4, mint)
    save("fx-laser", bolts + [cell.finished(0)])
    for name, w, h in (("fx-gate", 59, 89), ("fx-hole", 99, 39)):
        pictures = []
        for index, size in enumerate((0.55, 1, 0.96, 0.4)):
            cell = Cell(w, h)
            portal(cell, w / 2, h / 2, (w / 2 - 2) * (size if w < h else 0.5 + size / 2), (h / 2 - 2) * (0.5 + size / 2 if w < h else size), index * 0.9)
            pictures.append(cell.finished(0))
        save(name, pictures)
    cell = Cell(59, 49)
    cell.poly([(4, 6), (52, 6), (56, 12), (40, 19), (37, 30), (48, 40), (48, 46), (11, 46), (11, 40), (22, 30), (19, 19), (6, 14)], (104, 110, 130))
    cell.poly([(4, 6), (52, 6), (54, 10), (5, 10)], SILVER)
    cell.poly([(11, 41), (48, 41), (48, 46), (11, 46)], (74, 78, 96))
    cell.poly([(23, 20), (28, 20), (27, 30), (24, 30)], STEEL)
    save("fx-anvil", [cell.finished()])
    pictures = []
    for phase in range(4):
        cell = Cell(119, 49)
        for side in (-1, 1):
            for blob in range(4):
                size = (9 - blob * 1.4) * (1.1 - phase * 0.2)
                cell.oval(59 + side * (10 + phase * 11 + blob * 8), 44 - blob * 3 - phase * 3 - size * 0.4, size, size,
                          ((206, 200, 196), (176, 168, 170))[blob % 2])
        if phase < 2:
            for step in range(7):
                angle = math.pi + step * math.pi / 6
                cell.line([(59, 45), (59 + math.cos(angle) * (30 + phase * 14), 45 + math.sin(angle) * (22 + phase * 14))], 5 - phase * 2, (255, 236, 150), 1)
        pictures.append(cell.finished(0.6))
    save("fx-dust", pictures)
    pictures = []
    for third in (1, 2, 3):
        cell, end = Cell(379, 69), 378 * third / 3
        rng = np.random.default_rng(third)
        for part, color in ((1, deep), (0.8, green), (0.52, lime), (0.24, mint)):
            top, low = [], []
            for x in range(0, int(end) + 1, 6):
                open_up = min(1, 0.3 + x / 90) * min(1, max(0.1, (end - x) / 14 + 0.5))
                wave = 1 + 0.12 * math.sin(x * 0.11 + third * 2) + 0.08 * math.sin(x * 0.29)
                top.append((x, 34.5 - 32 * part * open_up * wave * 0.83))
                low.append((x, 34.5 + 32 * part * open_up * (2 - wave) * 0.83))
            cell.poly(top + low[::-1], color)
        for _ in range(third * 7):
            x, y = rng.uniform(20, max(30, end - 20)), rng.uniform(14, 55)
            cell.oval(x, y, 3, 2, mint if rng.random() < 0.5 else deep)
        pictures.append(cell.finished(0))
    save("fx-beam", pictures)

    # Crystal Chemist
    blue, azure, ice = (46, 146, 255), (24, 92, 206), (190, 234, 255)
    pictures = []
    for quarter in range(4):
        cell = Cell(25, 25)
        cell.poly([(12.5, 2), (19, 8), (17, 20), (12, 23), (7, 19), (6, 8)], blue)
        cell.poly([(12.5, 2), (12, 23), (7, 19), (6, 8)], azure)
        cell.poly([(12.5, 2), (16, 8), (13, 12), (9, 8)], ice)
        pictures.append(cell.turned(quarter * 90).finished())
    save("fx-crystal", pictures)
    pictures = []
    for phase in range(4):
        cell = Cell(139, 109)
        reach = (30, 50, 58, 56)[phase]
        if phase < 3:
            for part, color in ((1, azure), (0.78, blue), (0.5, ice), (0.24, WHITE)):
                star = [(69.5 + math.cos(a * math.pi / 11) * reach * part * (1 if a % 2 else 0.62) * 1.12,
                         56 + math.sin(a * math.pi / 11) * reach * part * (1 if a % 2 else 0.62) * 0.88) for a in range(22)]
                if part > phase * 0.26:
                    cell.poly(star, color)
        for shard in range(12):
            angle, far = shard * 0.5236 + phase * 0.1, reach * (0.7 + 0.3 * (shard % 3) / 2)
            x, y = 69.5 + math.cos(angle) * far * 1.08, 56 + math.sin(angle) * far * 0.8
            size = 6 - phase
            cell.poly([(x, y - size), (x + size * 0.7, y), (x, y + size), (x - size * 0.7, y)], ice if shard % 2 else blue)
        pictures.append(cell.finished(0.7))
    save("fx-crystal-blast", pictures)
    pictures = []
    for quarter in range(4):
        cell = Cell(49, 49)
        cell.oval(24.5, 24.5, 22, 22, (206, 156, 34))
        cell.oval(24.5, 24.5, 18.6, 18.6, (250, 210, 56))
        for step in range(3):
            angle = step * 2.094
            cell.poly([(24.5 + math.cos(angle) * 5, 24.5 + math.sin(angle) * 5)] +
                      [(24.5 + math.cos(angle + d) * 15, 24.5 + math.sin(angle + d) * 15) for d in (-0.42, -0.2, 0, 0.2, 0.42)], (60, 54, 70))
        cell.oval(24.5, 24.5, 3.4, 3.4, (60, 54, 70))
        cell.oval(24.5, 7, 2.4, 1.6, SILVER)
        pictures.append(cell.turned(quarter * 30).finished())
    save("fx-drum", pictures)
    pictures = []
    for phase in range(4):
        cell, rng = Cell(159, 79), np.random.default_rng(5)
        fade = 0.66 if phase == 3 else 1
        blobs = [(rng.uniform(22, 137), rng.uniform(34, 66), rng.uniform(11, 20)) for _ in range(15)]
        for grow, color in ((1, (150, 140, 24)), (0.86, (206, 196, 40)), (0.56, (240, 232, 104))):
            for number, (x, y, size) in enumerate(blobs):
                x, y = x + math.sin(phase * 1.6 + number) * 5, y + math.cos(phase * 1.6 + number * 2) * 3
                shift = (1 - grow) * size * 0.4
                cell.oval(x - shift, y - shift, size * grow * fade, size * grow * fade * 0.86, color)
        for bubble in range(5):
            cell.oval(24 + bubble * 28, 18 + (bubble * 13 + phase * 5) % 22, 3, 3, (226, 240, 110))
        pictures.append(cell.finished(0.6))
    save("fx-gas", pictures)
    pictures = []
    for quarter in range(4):
        cell = Cell(25, 25)
        cell.poly([(10, 3), (15, 3), (15, 10), (21, 22), (4, 22), (10, 10)], (214, 236, 240))
        cell.poly([(8.4, 14), (16.6, 14), (21, 22), (4, 22)], (222, 212, 50))
        cell.line([(9, 3), (16, 3)], 2.4, (150, 104, 70))
        picture = cell.turned(quarter * 90).finished(0.9)
        pictures.append(picture.crop((3, 0, 22, 25)))
    save("fx-flask", pictures)
    pictures = []
    for phase in range(2):
        cell = Cell(45, 19)
        cell.oval(22.5, 10, 20, 6, (240, 128, 52))
        cell.oval(22.5, 8.4, 15, 3.6, (255, 206, 96))
        cell.oval(22.5 + (7 if phase else -7), 8.2, 4, 1.4, WHITE)
        pictures.append(cell.finished())
    cell = Cell(45, 19)
    for step in range(8):
        cell.line([(22, 9.5), (22 + math.cos(step * 0.785) * 17, 9.5 + math.sin(step * 0.785) * 8)], 3, (255, 206, 96), 1)
    save("fx-disc", pictures + [cell.finished(0)])
    pictures = []
    for phase in range(4):
        cell = Cell(59, 59)
        for foot in (10, 29, 48):
            cell.line([(29, 36), (foot, 55)], 4, STEEL)
        if phase < 3:
            kick = 3 if phase == 2 else 0
            cell.line([(34 - kick, 22), (53 - kick, 22)], 4.6, SILVER)
            cell.line([(34 - kick, 28), (53 - kick, 28)], 4.6, STEEL)
            cell.oval(26, 26, 14, 12.6, (250, 210, 56))
            cell.oval(24, 31, 11, 6, (206, 156, 34))
            cell.oval(31, 23, 4.6, 4.6, INK)
            cell.oval(31, 23, 3, 3, ((46, 146, 255), (120, 200, 255), (255, 120, 80))[phase])
            cell.line([(20, 14), (18, 6)], 1.6, STEEL)
            cell.oval(18, 5, 2.6, 2.6, (240, 80, 60) if phase else (120, 40, 40))
            if phase == 2:
                cell.oval(53, 25, 5, 7, (255, 236, 150))
        else:
            cell.poly([(14, 36), (24, 26), (30, 34), (40, 28), (44, 42), (18, 44)], (206, 156, 34))
            for x, y in ((20, 20), (34, 14), (42, 22)):
                cell.oval(x, y, 5, 5, (120, 112, 120))
        pictures.append(cell.finished())
    save("fx-turret", pictures)

    # Notebook Strategist
    shadow, violet, dusk = (38, 28, 58), (92, 66, 150), (150, 118, 214)
    pictures = []
    for phase in range(4):                                                           # the wave of ink around him
        cell, reach = Cell(219, 79), 36 + phase * 23
        for part, color in ((1, shadow), (0.86, violet), (0.7, shadow)):
            points = []
            for step in range(41):
                angle = math.pi + step * math.pi / 40
                spike = 1 + 0.2 * abs(math.sin(step * 0.9 + phase))
                points.append((109.5 + math.cos(angle) * reach * part * spike * 0.96, 75 + math.sin(angle) * (62 - phase * 9) * part * spike * 0.92))
            cell.poly(points, color)
        inner = reach * (0.3 + phase * 0.17)
        cell.oval(109.5, 77, inner, (40 - phase * 4) * (0.4 + phase * 0.16), (0, 0, 0, 0))
        pictures.append(cell.finished(0.5))
    save("fx-ink", pictures)

    def spirit(cell, rise, claw, far):
        """A tall heron made of ink: a long neck over the fighter's shoulder and one great feathered claw."""
        base, top = (92, 137), 137 - rise
        cell.poly([(66, 137), (118, 137), (106, top + 44), (96, top + 26), (76, top + 28), (62, top + 60)], shadow)
        for feather in range(4):
            cell.poly([(70 + feather * 4, top + 44 + feather * 14), (38 + feather * 6, top + 70 + feather * 18), (76, top + 66 + feather * 15)], shadow)
        neck = curve([(88, top + 34), (74, top + 20), (92, top + 10), (108, top + 14)])
        cell.line(neck, 13, shadow, 9)
        cell.poly([(104, top + 7), (150, top + 21), (106, top + 21)], shadow)
        cell.poly([(108, top + 12), (138, top + 19), (108, top + 18)], violet)
        cell.oval(108, top + 12, 3.4, 2.6, (255, 90, 90))
        for plume in range(3):
            cell.line([(98, top + 9), (72 - plume * 3, top - 1 + plume * 8)], 3, violet, 0.6)
        if claw:
            hand = (base[0] + far, claw)
            cell.line(curve([(94, top + 46), (94 + far * 0.55, claw - 24), hand]), 11, shadow, 8)
            for spread in (-26, -8, 10, 28):
                angle = math.radians(spread + 24)
                cell.line([hand, (hand[0] + math.cos(angle) * 20, hand[1] + math.sin(angle) * 20),
                           (hand[0] + math.cos(angle + 0.6) * 34, hand[1] + math.sin(angle + 0.6) * 34)], 6, shadow, 1)
                cell.line([hand, (hand[0] + math.cos(angle) * 16, hand[1] + math.sin(angle) * 16)], 2, dusk, 1)

    pictures = []
    for rise, claw, far, cut in ((84, None, 0, 0), (126, 30, 30, 0), (130, 74, 106, 1), (112, 96, 70, 0)):
        cell = Cell(259, 139)
        if cut:
            for scratch in range(3):
                cell.line(curve([(150 + scratch * 14, 14 + scratch * 6), (218 + scratch * 12, 48), (222 + scratch * 10, 112)]), 6, dusk, 1)
        spirit(cell, rise, claw, far)
        pictures.append(cell.finished(0))
    # A thin violet edge instead of the dark outline, so that it shows on dark ground.
    edged = []
    for picture in pictures:
        rim = Image.new("RGBA", picture.size, dusk + (255,))
        rim.putalpha(picture.getchannel("A").filter(ImageFilter.MaxFilter(3)))
        rim.alpha_composite(picture)
        edged.append(rim)
    save("fx-spirit", edged)
    pictures = []
    for phase in range(2):
        cell = Cell(99, 69)
        for streak in range(6):
            y, long = 8 + streak * 11, 60 - (streak * 17 + phase * 23) % 34
            cell.line([(4 + phase * 5, y), (4 + long, y)], 1, violet if streak % 2 else dusk, 4.4)
        pictures.append(cell.finished(0))
    save("fx-blur", pictures)
    pictures = []
    for phase in range(2):
        cell = Cell(21, 21)
        cell.oval(8, 12, 6, 7, (222, 40, 44)); cell.oval(13, 12, 6, 7, (222, 40, 44))
        cell.oval(7, 9.4, 2, 2.6, (255, 170, 160))
        cell.line([(10.5, 6), (11.4, 2)], 1.6, (110, 74, 50))
        cell.oval(14.4, 3.6, 3, 1.6, (98, 176, 74))
        pictures.append(cell.turned(phase * 40 - 20).finished(0.8))
    cell = Cell(21, 21)
    for x, y in ((5, 6), (15, 5), (10, 11), (4, 15), (16, 15)):
        cell.oval(x, y, 3, 2.4, (250, 236, 190) if x == 10 else (222, 40, 44))
    save("fx-apple", pictures + [cell.finished(0.8)])
    pictures = []
    for phase in range(4):                                                           # a quill that writes above his head
        cell, sway = Cell(39, 49), math.sin(phase * math.pi / 2) * 5
        cell.line(curve([(14 + sway, 40), (20 + sway, 26), (32 + sway * 0.6, 6)]), 2, SILVER, 9)
        cell.line(curve([(14 + sway, 40), (20 + sway, 26), (31 + sway * 0.6, 8)]), 1.4, (206, 48, 52))
        cell.line([(14 + sway, 40), (11 + sway, 45)], 2.4, INK, 1)
        cell.line([(5, 46), (12 + sway, 46)], 1.8, (206, 48, 52))
        pictures.append(cell.finished(0.9))
    save("fx-quill", pictures)
    pictures = []
    for phase in range(4):                                                           # pages circling the fighter
        cell = Cell(99, 89)
        for page in range(6):
            angle = page * math.pi / 3 + phase * math.pi / 12
            x, y = 49.5 + math.cos(angle) * 40, 46 + math.sin(angle) * 34
            tilt = angle * 1.7
            corners = [(x + dx * math.cos(tilt) - dy * math.sin(tilt), y + dx * math.sin(tilt) + dy * math.cos(tilt))
                       for dx, dy in ((-5, -6.4), (5, -6.4), (5, 6.4), (-5, 6.4))]
            cell.poly(corners, (244, 236, 214))
            for line in (-3, 0, 3):
                a, b = [(x + dx * math.cos(tilt) - line * math.sin(tilt), y + dx * math.sin(tilt) + line * math.cos(tilt)) for dx in (-3, 3)]
                cell.line([a, b], 0.9, violet)
        pictures.append(cell.finished(0.7))
    save("fx-pages", pictures)
    pictures = []
    for phase in range(4):                                                           # the blow: a blot bursting
        cell, reach = Cell(99, 99), (24, 40, 45, 40)[phase]
        for part, color in ((1, shadow), (0.74, violet), (0.46, (206, 48, 52)), (0.2, WHITE)):
            if part > phase * 0.24:
                cell.poly([(49.5 + math.cos(a * math.pi / 9) * reach * part * (1.05 if a % 2 else 0.6),
                            50 + math.sin(a * math.pi / 9) * reach * part * (1.05 if a % 2 else 0.6)) for a in range(18)], color)
        for drop in range(9):
            angle = drop * 0.698 + 0.3
            cell.oval(49.5 + math.cos(angle) * reach, 50 + math.sin(angle) * reach, 4 - phase * 0.7, 4 - phase * 0.7, shadow if drop % 2 else violet)
        pictures.append(cell.finished(0))
    save("fx-blot", pictures)

    # Monster Trainer
    red, cream = (222, 50, 48), (250, 244, 232)
    pictures = []
    for quarter in range(4):
        cell = Cell(25, 25)
        cell.oval(12.5, 12.5, 6, 10.6, cream)
        for stripe in range(-2, 3):                                                  # slanting stripes, like a sweet
            for step in range(60):
                x = 6 + step * 0.22
                y = 12.5 + stripe * 7 + (x - 12.5) * 0.8
                if ((x - 12.5) / 5.4) ** 2 + ((y - 12.5) / 10) ** 2 < 1:
                    cell.oval(x, y, 0.9, 1.7, red)
        cell.oval(10.6, 7, 1.2, 2, WHITE)
        pictures.append(cell.turned(quarter * 45).finished(0.9).crop((4, 0, 21, 25)))
    save("fx-capsule", pictures)
    yellow, gold = (255, 224, 60), (222, 160, 30)
    pictures = []
    for phase in range(4):                                                           # an electric eel
        cell = Cell(99, 49)
        spine = [(8 + step * 3, 27 + math.sin(step * 0.42 + phase * math.pi / 2) * 8 * (1 - step / 34)) for step in range(24)]
        cell.line(spine[::-1], 15, yellow, 3)
        for step in (4, 9, 14):
            x, y = spine[step]
            cell.line([(x, y - 5), (x + 2, y + 5)], 2.6, gold)
        cell.poly([(spine[17][0] - 9, spine[17][1] - 6), (spine[17][0] - 2, spine[17][1] - 17), (spine[17][0] + 5, spine[17][1] - 7)], gold)
        x, y = spine[-1]
        cell.oval(x + 4, y, 10.5, 9, yellow)
        cell.oval(x + 8, y - 2.4, 3, 3.2, INK); cell.oval(x + 9, y - 3.4, 1, 1.1, WHITE)
        for spark in range(4):
            sx, sy = 12 + (spark * 23 + phase * 9) % 70, 8 + (spark * 17 + phase * 7) % 34
            cell.line([(sx, sy - 5), (sx + 4, sy - 1), (sx, sy + 1), (sx + 4, sy + 6)], 1.5, (255, 252, 214))
        pictures.append(cell.finished())
    save("fx-eel", pictures)
    pictures = []
    for phase in range(4):                                                           # a snail-shell spinning on its side
        cell = Cell(59, 45)
        cell.oval(29.5, 25, 26, 17, (34, 96, 190))
        cell.oval(29.5, 22, 23, 13.6, (72, 160, 246))
        spiral = [(29.5 + math.cos(phase * math.pi / 2 + step * 0.34) * (20 - step * 0.58), 21.6 + math.sin(phase * math.pi / 2 + step * 0.34) * (11.6 - step * 0.34)) for step in range(33)]
        cell.line(spiral, 3.4, (206, 238, 255), 1.6)
        for side in (-1, 1):
            cell.line([(29.5 + side * 24, 34), (29.5 + side * 28, 40)], 3, WHITE, 1)
        pictures.append(cell.finished())
    save("fx-shell", pictures)
    orange, rust, flame = (246, 140, 50), (190, 84, 34), (255, 206, 72)
    pictures = []
    for phase in range(4):                                                           # a long-necked dragon with moth wings
        cell, flap = Cell(219, 109), math.sin(phase * math.pi / 2)
        for part, color in ((1, (226, 60, 36)), (0.74, orange), (0.46, flame), (0.2, WHITE)):
            rng, top, low = np.random.default_rng(phase + 3), [], []
            for x in range(0, 101, 5):
                wide = (3 + x * 0.27) * part * (1 + rng.uniform(-0.16, 0.16))
                top.append((116 + x * (0.6 + 0.4 * part), 58 + x * 0.16 - wide)); low.append((116 + x * (0.6 + 0.4 * part), 58 + x * 0.16 + wide))
            cell.poly(top + low[::-1], color)
        cell.line(curve([(52, 72), (26, 80), (10, 66), (4, 72)]), 9, rust, 2)
        for wing, color in ((-10, rust), (0, (255, 178, 92))):
            tip = 14 - flap * 12
            cell.poly([(58 + wing, 58), (34 + wing, tip), (60 + wing, tip - 6), (78 + wing, 24), (74 + wing, 58)], color)
            cell.oval(54 + wing, tip + 16, 6, 6, (120, 60, 50)); cell.oval(54 + wing, tip + 16, 3, 3, flame)
        cell.oval(62, 70, 21, 14, orange); cell.oval(66, 75, 14, 8, (255, 220, 160))
        cell.line(curve([(76, 64), (88, 46), (92, 40), (102, 46)]), 12, orange, 10)
        cell.oval(103, 48, 11, 8.6, orange); cell.oval(112, 53, 7, 5, orange)
        cell.line([(98, 41), (90, 30)], 3, (255, 236, 190), 1); cell.line([(103, 40), (98, 28)], 3, (255, 236, 190), 1)
        cell.oval(105, 46, 2.4, 2.6, INK)
        for foot in (54, 70):
            cell.line([(foot, 80), (foot - 4, 90)], 5, rust, 3)
        pictures.append(cell.finished())
    save("fx-dragon", pictures)
    leaf, stem, pale = (98, 186, 74), (48, 122, 56), (196, 236, 130)
    pictures = []
    for phase, tall in enumerate((26, 88, 142, 140, 60)):                            # pea vines out of the ground
        cell = Cell(89, 149)
        for vine, (start, bend) in enumerate(((30, 1), (46, -1), (60, 1))):
            height = tall * (1 - vine % 2 * 0.12)
            line = [(start + math.sin(step * 0.55 + vine * 2 + phase * 0.6) * (5 + step * 0.35) * bend, 146 - height * step / 20) for step in range(21)]
            cell.line(line, 8, stem, 3)
            for step in range(3, 20, 4):
                x, y = line[step]
                side = 1 if (step + vine) % 8 < 4 else -1
                cell.oval(x + side * 7, y, 6.4, 3.6, leaf)
                cell.line([(x + side * 2, y), (x + side * 11, y)], 1, pale)
            x, y = line[-1]
            curl = [(x + math.cos(step * 0.5) * (7 - step * 0.5) * bend, y - 4 + math.sin(step * 0.5) * (7 - step * 0.5)) for step in range(12)]
            cell.line([line[-1]] + curl, 3, leaf, 1.4)
        for clod in range(6):
            cell.oval(18 + clod * 11, 145, 6, 3.6, (128, 88, 62))
        pictures.append(cell.finished(0.9))
    save("fx-vines", pictures)
    pictures = []
    for lying in (0, 1):                                                             # a walrus fast asleep in a nightcap
        cell, squash = Cell(179, 119), lying * 9
        hide, hide_dark, fold = (118, 134, 160), (84, 98, 124), (164, 180, 200)
        cell.line([(24, 96 + squash * 0.6), (8, 84), (4, 96)], 13, hide_dark, 7)
        cell.oval(82, 72 + squash, 70, 44 - squash, hide)
        cell.oval(90, 90 + squash * 0.6, 54, 22, fold)
        cell.oval(134, 58 + squash, 32, 30, hide)
        cell.oval(150, 68 + squash, 14, 11, fold); cell.oval(130, 70 + squash, 13, 11, fold)
        for tusk in (136, 146):
            cell.line([(tusk, 76 + squash), (tusk + 1, 97 + squash)], 6, (250, 244, 226), 2)
        cell.oval(141, 61 + squash, 6, 4, INK)
        for eye in (128, 152):
            cell.line(curve([(eye - 5, 51 + squash), (eye, 54 + squash), (eye + 5, 51 + squash)]), 2, INK)
        for spot in range(5):
            cell.oval(146 + spot * 3.4, 69 + (spot % 2) * 4 + squash, 0.9, 0.9, INK)
        cell.poly([(108, 38 + squash), (160, 36 + squash), (148, 16 + squash), (120, 10 + squash), (92, 22 + squash)], (232, 84, 96))
        for stripe in (114, 130, 146):
            cell.line([(stripe, 36 + squash), (stripe - 6, 18 + squash)], 4, (250, 232, 226))
        cell.line([(108, 39 + squash), (160, 37 + squash)], 6, (250, 232, 226))
        cell.oval(88, 24 + squash, 7, 7, (250, 232, 226))
        cell.line([(74, 106), (100, 112)], 13, hide_dark, 9)
        cell.line([(112, 104), (134, 112)], 12, hide_dark, 8)
        pictures.append(cell.finished(1.2))
    save("fx-walrus", pictures)

    # Shadow Vigilante
    amber, lamp, night = (255, 212, 64), (255, 244, 176), (46, 44, 58)
    pictures = []
    for quarter in range(4):
        cell = Cell(39, 39)
        cell.oval(18, 19.5, 16, 16, night)
        cell.oval(18, 19.5, 14, 14, amber)
        cell.oval(25.5, 19.5, 13.6, 13.6, (0, 0, 0, 0))
        cell.line(curve([(14, 8), (6, 19.5), (14, 31)]), 2.4, lamp)
        pictures.append(cell.turned(quarter * 90).finished(0.8))
    save("fx-moon", pictures)
    pictures = []
    for third in (1, 2, 3):
        cell, end = Cell(319, 19), 317 * third / 3
        cell.line([(0, 9.5), (end - 12, 9.5)], 2.6, SILVER)
        for link in range(4, int(end) - 14, 9):
            cell.oval(link, 9.5, 2.6, 1.8, STEEL)
        cell.line([(end - 14, 9.5), (end - 4, 9.5)], 3.4, amber)
        for side in (-1, 1):
            cell.line(curve([(end - 4, 9.5), (end - 3, 9.5 + side * 6), (end - 10, 9.5 + side * 7)]), 2.6, amber, 1)
        pictures.append(cell.finished(0.8))
    save("fx-line", pictures)
    pictures = []
    for phase in range(2):
        cell = Cell(79, 99)
        cell.line(curve([(22, 92), (58, 70), (62, 34), (44, 8)]), 3, amber, 13 - phase * 5)
        cell.line(curve([(26, 90), (57, 68), (60, 34), (45, 12)]), 1, lamp, 5)
        for zig in range(4):
            x, y = 34 + (zig * 19 + phase * 11) % 34, 14 + zig * 20
            cell.line([(x, y - 9), (x + 7, y - 2), (x - 1, y + 1), (x + 8, y + 10)], 2.2, lamp)
        pictures.append(cell.finished(0.7))
    save("fx-volt", pictures)
    pictures = []
    for phase in range(2):                                                           # the scarf spread out behind him
        cell = Cell(99, 79)
        if phase == 0:
            cell.poly(curve([(48, 26), (30, 38), (18, 60), (24, 74), (36, 60), (46, 64), (54, 40)], 8), night)
        else:
            cell.poly(curve([(52, 26), (30, 10), (6, 6), (12, 18), (4, 28), (18, 34), (14, 46), (34, 42), (52, 40)], 8), night)
            cell.line(curve([(48, 30), (28, 18), (10, 11)]), 1.6, amber)
        pictures.append(cell.finished(0.8))
    save("fx-cape", pictures)

    # Rubber Pirate
    duck, shade, shine, bill = (255, 212, 52), (222, 164, 34), (255, 244, 170), (246, 134, 44)
    pictures = []
    for third in (1, 2, 3):
        cell, end = Cell(379, 29), 377 * third / 3
        cell.line([(0, 14.5), (26, 14.5)], 13, (214, 50, 48))
        cell.line([(26, 14.5), (end - 16, 14.5)], 10, duck)
        cell.line([(28, 12), (end - 20, 12)], 2, shine)
        cell.line([(28, 18.4), (end - 20, 18.4)], 1.6, shade)
        cell.oval(end - 14, 14.5, 13, 12, duck)
        cell.oval(end - 17, 10, 4, 3, shine)
        cell.line([(end - 24, 6), (end - 24, 23)], 3, (240, 196, 84))
        pictures.append(cell.finished())
    save("fx-wing", pictures)
    pictures = []
    for phase in range(3):
        cell = Cell(119, 59)
        for streak in range(5):
            y = 9 + streak * 10
            cell.line([(2 + (streak * 13 + phase * 9) % 26, y), (54 - abs(streak - 2) * 6, y)], 1, (shine, duck, WHITE)[(streak + phase) % 3], 5)
        ring = 68 + phase * 5
        for part in range(26):
            angle = part * math.pi / 13
            cell.oval(ring + math.cos(angle) * (6 + phase), 29.5 + math.sin(angle) * (20 + phase * 3), 1.6, 1.6, WHITE)
        pictures.append(cell.finished(0))
    save("fx-snap", pictures)
    pictures = []
    for phase in range(3):
        cell = Cell(219, 69)
        for fist in range(5):
            x, y = 146 + (fist * 29 + phase * 21) % 66, 10 + (fist * 17 + phase * 13) % 50
            cell.line([(118, 34), (x - 8, y)], 4, shade, 7)
            cell.line([(x - 30, y + (34 - y) * 0.3), (x - 8, y)], 2, shine)
        for fist in range(5):
            x, y = 146 + (fist * 29 + phase * 21) % 66, 10 + (fist * 17 + phase * 13) % 50
            cell.oval(min(x, 208), y, 9, 8, duck); cell.oval(min(x, 208) - 2, y - 3, 3, 2, shine)
        pictures.append(cell.finished(0.8))
    save("fx-fists", pictures)

    def leg(points, foot, flat):
        cell = Cell(279, 189)
        line = curve(points)
        cell.line(line, 13, bill, 11)
        cell.line([(x - 2, y - 2) for x, y in line[4:-4]], 2, (255, 190, 110))
        x, y = foot
        if flat:
            cell.poly([(x - 16, y - 9), (x + 14, y - 11), (x + 36, y + 4), (x + 30, y + 9), (x - 14, y + 9)], bill)
            for toe in (4, 16):
                cell.line([(x - 6, y + 3), (x + toe + 10, y + 3)], 1.4, (186, 84, 24))
        else:
            cell.poly([(x - 10, y + 12), (x + 9, y + 10), (x + 15, y - 14), (x + 5, y - 9), (x - 1, y - 18), (x - 7, y - 9), (x - 16, y - 13)], bill)
        return cell

    # The middle of the picture is 90 above his feet, so the ground is at 184.
    pictures = [leg([(146, 156), (158, 130), (156, 96)], (156, 84), False), leg([(146, 156), (164, 100), (156, 36)], (156, 22), False)]
    cell = leg([(146, 156), (176, 90), (232, 100)], (240, 108), True)
    for blur in range(3):
        cell.line(curve([(166 + blur * 9, 14 + blur * 8), (222 + blur * 6, 34 + blur * 6), (256 + blur * 3, 84)]), 1, shine, 5 - blur)
    pictures.append(cell)
    cell = leg([(146, 156), (186, 144), (228, 170)], (234, 174), True)
    for burst in range(7):
        angle = math.pi + burst * math.pi / 6
        cell.line([(238 + math.cos(angle) * 20, 182 + math.sin(angle) * 10), (238 + math.cos(angle) * 40, 182 + math.sin(angle) * 34)], 4, shine, 1)
    pictures.append(cell)
    save("fx-leg", [cell.finished() for cell in pictures])
    pictures = []
    for third in (1, 2, 3):
        cell, end = Cell(299, 99), 297 * third / 3
        cell.line([(0, 49.5), (18, 49.5)], 18, (214, 50, 48))
        cell.line([(18, 49.5), (max(20, end - 70), 49.5)], 17, duck, 30)
        cell.line([(22, 44), (max(24, end - 74), 41)], 3, shine)
        cx = end - 50
        cell.oval(cx, 49.5, 47, 46, shade)
        cell.oval(cx - 1, 47, 45, 43, duck)
        for knuckle in range(4):
            cell.oval(cx + 31, 16 + knuckle * 21, 14, 11.5, duck)
            cell.line([(cx + 18, 26 + knuckle * 21), (cx + 40, 26 + knuckle * 21)], 2, shade) if knuckle < 3 else None
        cell.oval(cx - 14, 24, 14, 8, shine)
        cell.line(curve([(cx - 20, 74), (cx + 4, 64), (cx + 26, 72)]), 13, duck)
        cell.line(curve([(cx - 18, 81), (cx + 4, 71), (cx + 26, 79)]), 2, shade)
        pictures.append(cell.finished(1.3))
    save("fx-fist", pictures)


FIGHTERS = {"portal-scientist": portal_scientist, "jack-box": jack, "crystal-chemist": crystal_chemist, "notebook-strategist": notebook_strategist,
            "monster-trainer": monster_trainer, "shadow-vigilante": shadow_vigilante, "rubber-pirate": rubber_pirate}

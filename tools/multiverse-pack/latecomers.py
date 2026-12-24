#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 OpenLF2 contributors
"""Placeholder art of Hellfire Rider, Feral Claws, Star Sentinel, Wand Duelist, Mystic Sorcerer and Chaos Mage, and of what
their moves show. All of it is original. make_placeholders.py runs it with the rest; alone, it draws only these:

    python3 tools/multiverse-pack/latecomers.py
"""
import math

import numpy as np

import full_poses
from make_placeholders import INK, body, hands, legs, pack, point, turned, with_angles, write_strips
from newcomers import SILVER, STEEL, WHITE, Cell, along, curve, save


# ---- Fighters ----------------------------------------------------------------------------------------------------

def hellfire_rider(pose):
    """A round cast-iron stove in teal enamel: a grate with embers in its belly, a bent chimney under a tall cream cook's
    hat, oven mitts, and a string of hot sausages over the shoulder."""
    teal, teal_dark, iron, cream = (38, 156, 150), (22, 104, 106), (62, 60, 74), (252, 240, 214)
    ember, glow, brass, link, mitt = (244, 112, 44), (255, 214, 92), (226, 176, 74), (190, 74, 60), (238, 98, 116)
    s, j = body(6.0, pose, {"leg": 7.4, "arm": 9, "torso": 18, "shoulder": 4})
    with_angles(j, pose)
    hip, up = j["hip"], j["up"]
    hands(s, j, "far", iron, 4, mitt, 7)
    legs(s, j, "leg2", iron, 4.6, iron)
    legs(s, j, "leg", (88, 86, 102), 4.8, brass)
    s.dot(along(hip, up, 8, 0), 25, teal, 24)
    s.shape(hip, up, [(-12, 5), (-7, 5), (-5, 16), (-9, 16)], teal_dark)
    s.shape(hip, up, [(-10, 17), (10, 17), (8.4, 20.4), (-8.4, 20.4)], brass)
    door = along(hip, up, 7, 3.4)
    s.dot(door, 13.4, iron)
    s.dot(door, 10.4, ember)
    s.dot(along(door, up, -1.6, 0), 6.6, glow, 5)
    for bar in (-3, 0, 3):
        s.limb(along(door, up, -4.4, bar), along(door, up, 4.4, bar), 1.1, iron)
    tilt = j["head_up"]
    top = along(hip, up, 20, 0)
    s.limb(top, point(top, tilt, 5), 9, teal, 8.4)                                   # the neck of the chimney is the face
    for side in (0.6, 4):
        s.dot(along(top, tilt, 3.2, side), 2.9, WHITE)
        s.dot(along(top, tilt, 3.2, side + 0.5), 1.5, INK)
    hat = point(top, tilt, 7.4)
    s.shape(hat, tilt, [(-6, 0), (6, 0), (6.4, 5), (-6.4, 5)], cream)
    for side, high, size in ((-4.4, 7.4, 7), (0.4, 9.4, 8.4), (5, 7.4, 6.6)):
        s.dot(along(hat, tilt, high, side), size, cream)
    s.limb(along(hat, tilt, 1, -6), along(hat, tilt, 1, 6), 1.6, ember)
    for step in range(6):                                                            # sausages across the body
        spot = along(hip, up, 18 - step * 3.4, -8 + step * 1.2)
        s.dot(spot, 4.4, link, 3.6)
        s.dot(along(spot, up, 0.5, 0.5), 1.4, glow, 1)
    hands(s, j, "near", (88, 86, 102), 4.4, mitt, 7.6)
    return turned(s, pose)


def feral_claws(pose):
    """A stout mole in mint gardening overalls: plum velvet fur, a pink star of a nose, a straw hat, and two copper
    garden rakes strapped on for hands."""
    plum, plum_dark, mint, mint_dark = (112, 74, 126), (76, 50, 92), (136, 222, 182), (84, 168, 138)
    pink, straw, straw_dark, copper, boot = (255, 142, 166), (238, 204, 120), (190, 150, 74), (222, 134, 80), (92, 72, 66)
    s, j = body(6.3, pose, {"leg": 7.4, "arm": 8, "torso": 15, "shoulder": 3.4})
    with_angles(j, pose)
    hip, neck, up = j["hip"], j["neck"], j["up"]

    def rake(name, fur, metal):
        hand, angle = hands(s, j, name, fur, 5.8, fur, 5.6)
        end = point(hand, angle, 5)
        s.limb(hand, end, 2.2, straw_dark)
        s.limb(point(end, angle + 90, -5), point(end, angle + 90, 5), 2, metal)
        for tooth in (-4.6, -1.6, 1.6, 4.6):
            root = point(end, angle + 90, tooth)
            tip = point(root, angle - 14, 5.4)
            s.limb(root, tip, 1.6, metal)
            s.limb(tip, point(tip, angle - 62, 1.8), 1.4, metal, 0.8)

    rake("far", plum_dark, (170, 96, 58))
    legs(s, j, "leg2", mint_dark, 6.4, boot)
    legs(s, j, "leg", mint, 6.8, boot)
    s.dot(along(hip, up, 7, 0), 18, plum, 21)
    s.shape(hip, up, [(-8, -3), (8, -3), (9, 6), (6.6, 12), (-3, 12), (-8.8, 6)], mint)
    s.shape(hip, up, [(0, 4), (6, 4), (6, 9), (0, 9)], mint_dark)
    s.limb(along(hip, up, 11, -4), along(hip, up, 17, -3), 2, mint)
    s.dot(along(hip, up, 11, 5.4), 2, straw)
    tilt = j["head_up"]
    skull = along(neck, tilt, 3.4, 1)
    s.dot(skull, 13.4, plum, 12)
    s.limb(along(skull, tilt, -1, 3), along(skull, tilt, -1.6, 9.4), 7, plum, 4.4)
    nose = along(skull, tilt, -1.6, 11.4)
    for ray in range(8):
        s.limb(nose, point(nose, ray * 45, 2.8), 1.3, pink, 0.9)
    s.dot(nose, 2.6, (226, 92, 124))
    s.dot(along(skull, tilt, 1.6, 4.4), 1.6, INK)
    s.shape(skull, tilt, [(-11, 3), (10, 4.4), (10, 6), (-11, 5)], straw_dark)
    s.shape(skull, tilt, [(-6, 5), (6, 5.6), (4.4, 11), (-4.6, 10.6)], straw)
    s.limb(along(skull, tilt, 6.2, -5.4), along(skull, tilt, 6.8, 5.4), 1.8, mint_dark)
    rake("near", plum, copper)
    return turned(s, pose)


def panel(s, middle, up, half_width, half_height, green, dark, brass):
    """A front door, held in the hand: four panels, a letter slot, a round knob."""
    s.shape(middle, up, [(-half_width, -half_height), (half_width, -half_height), (half_width, half_height), (-half_width, half_height)], green)
    for x0, x1 in ((-0.78, -0.1), (0.1, 0.78)):
        for y0, y1 in ((-0.84, -0.16), (0.2, 0.84)):
            s.shape(middle, up, [(half_width * x0, half_height * y0), (half_width * x1, half_height * y0),
                                 (half_width * x1, half_height * y1), (half_width * x0, half_height * y1)], dark)
    s.limb(along(middle, up, half_height * 0.02, -half_width * 0.4), along(middle, up, half_height * 0.02, half_width * 0.4), 1.2, brass)
    s.dot(along(middle, up, 0, half_width * 0.74), 2.4, brass)


def star_sentinel(pose):
    """A hermit crab doorman: coral claws and stalk eyes, a small brick house with a chimney for a shell, and its own green
    front door carried as a guard."""
    coral, coral_dark, brick, brick_dark = (250, 128, 98), (198, 84, 72), (196, 112, 84), (150, 78, 64)
    green, green_dark, brass, roof, mortar = (58, 148, 82), (36, 104, 58), (244, 200, 84), (104, 92, 128), (232, 208, 184)
    s, j = body(6.0, pose, {"leg": 8.4, "arm": 9, "torso": 15.5, "shoulder": 3})
    with_angles(j, pose)
    hip, neck, up = j["hip"], j["neck"], j["up"]
    s.shape(hip, up, [(-18, 0), (-3, 0), (-3, 14), (-18, 14)], brick)                 # the house on its back
    for row in range(4):
        s.limb(along(hip, up, 1.6 + row * 3.6, -17.4), along(hip, up, 1.6 + row * 3.6, -4), 0.6, mortar)
        s.limb(along(hip, up, 1.6 + row * 3.6, -14 + row % 2 * 3), along(hip, up, 5 + row * 3.4, -14 + row % 2 * 3), 0.6, mortar)
    s.shape(hip, up, [(-14, 4), (-9, 4), (-9, 9.4), (-14, 9.4)], (255, 232, 150))
    s.shape(hip, up, [(-20, 13), (-1, 13), (-7, 21), (-14, 21)], roof)
    s.shape(hip, up, [(-16, 18), (-13, 18), (-13, 24), (-16, 24)], brick_dark)
    hands(s, j, "far", coral_dark, 4.4, coral_dark, 7)
    for name, color, back in (("leg2", coral_dark, -3), ("leg", coral, 0)):
        legs(s, j, name, color, 4.4, color)
        knee, foot, turn = j[name]
        side = along(hip, up, 0, back - 3)
        mid = (side[0] + (knee[0] - hip[0]) * 0.8 - 3, side[1] + (knee[1] - hip[1]) * 0.8)
        s.limb(side, mid, 3, color)
        s.limb(mid, (foot[0] - 6, foot[1]), 3, color, 1.6)
    s.dot(along(hip, up, 7, 0.6), 14.4, coral, 19)
    for height in (3, 7, 11):
        s.limb(along(hip, up, height, -1), along(hip, up, height, 6), 1, coral_dark)
    tilt = j["head_up"]
    skull = point(neck, tilt, 2.6)
    s.dot(skull, 12, coral, 9)
    for side in (0, 5):
        eye = along(skull, tilt, 9.4, side + 0.6)
        s.limb(along(skull, tilt, 2, side), eye, 2, coral_dark if side == 0 else coral)
        s.dot(eye, 4.6, WHITE)
        s.dot(along(eye, tilt, 0, 0.8), 2.2, INK)
    s.limb(along(skull, tilt, -1.4, 2), along(skull, tilt, -1.8, 5.6), 1, INK)
    s.shape(skull, tilt, [(-6.4, 3), (-1.4, 4), (-2, 8.4), (-6.4, 7.4)], (64, 74, 140))    # a doorman's cap, tipped back
    s.limb(along(skull, tilt, 3.4, -6.6), along(skull, tilt, 4.4, -1), 1.4, brass)
    hand, angle = hands(s, j, "near", coral, 4.8, coral, 7)
    flat = pose["near"][0] > 100 or pose["lean"] > 40
    panel(s, point(hand, angle, 2.4), up if not flat else angle + 90, 7, 11.4, green, green_dark, brass)
    s.limb(point(hand, angle + 60, 1), point(hand, angle + 60, 5), 2.6, coral, 1.4)
    return turned(s, pose)


def wand_duelist(pose):
    """A cricket who conducts the meadow orchestra: lime green, long feelers, a white tailcoat with violet lapels, a big
    violet bow, a baton with a pearl on it."""
    lime, lime_dark, white, shade = (164, 216, 62), (106, 158, 40), (250, 248, 252), (206, 202, 226)
    violet, violet_dark, pearl, wood = (142, 82, 204), (96, 52, 150), (255, 236, 250), (214, 170, 110)
    s, j = body(6.1, pose, {"leg": 11, "arm": 8.8, "torso": 14.5})
    with_angles(j, pose)
    hip, neck, up, lean = j["hip"], j["neck"], j["up"], j["lean"]
    hands(s, j, "far", shade, 4, lime_dark, 4.4)
    for swing, color, long in ((-34, shade, 15), (-20, white, 17)):                   # the tails of the coat
        s.shape(hip, up + 180 + lean * 0.4 + swing, [(-3.4, -3), (3, -3), (3.6, long * 0.7), (0, long), (-3, long * 0.6)], color)
    for name, color in (("leg2", lime_dark), ("leg", lime)):
        knee, foot, turn = j[name]
        s.limb(hip, knee, 7.4, color, 3)
        s.limb(knee, foot, 2.4, color)
        s.limb(foot, point(foot, turn + 82, 4.6), 2.6, violet_dark)
    s.limb(point(hip, up, 1), point(hip, up, 13), 9.4, white, 11.6)
    s.shape(hip, up, [(1.6, 1), (5, 3), (6, 12), (2.6, 14.4)], lime)
    s.shape(hip, up, [(0.8, 2), (2.6, 2.4), (4, 14), (0.4, 14)], violet)
    tilt = j["head_up"]
    bow = along(neck, tilt, 0.6, 3)
    for side in (-1, 1):
        s.shape(bow, tilt, [(0, 0), (side * 5, 2.8), (side * 5, -2.8)], violet)
    s.dot(bow, 2.4, violet_dark)
    skull = along(neck, tilt, 7.4, 0.8)
    s.dot(skull, 10.6, lime, 12.4)
    s.dot(along(skull, tilt, 1.4, 2.6), 5, WHITE, 6)
    s.dot(along(skull, tilt, 1.2, 3.6), 2.4, INK, 3)
    s.limb(along(skull, tilt, 5, 1), along(skull, tilt, 5.8, 5), 1.2, lime_dark)
    s.limb(along(skull, tilt, -3.8, 2), along(skull, tilt, -3.4, 5), 0.9, INK)
    for side, reach in ((-1, 13), (1.6, 11)):                                        # the feelers
        root = along(skull, tilt, 5.4, side)
        middle = point(root, tilt - 14 + side * 8, 8)
        s.limb(root, middle, 1.3, lime_dark)
        s.limb(middle, point(middle, tilt + 62, reach * 0.8), 1.3, lime_dark, 0.7)
    hand, angle = hands(s, j, "near", white, 4.4, lime, 4.8)
    s.limb(point(hand, angle + 24, -2), point(hand, angle + 24, 12), 1.5, wood, 0.9)
    s.dot(point(hand, angle + 24, -2.4), 3, violet)
    s.dot(point(hand, angle + 24, 12), 2.4, pearl)
    return turned(s, pose)


def mystic_sorcerer(pose):
    """A jellyfish who draws sea charts and floats a hand above the ground: a pink see-through bell with a brass compass
    set in its brow, an aqua collar of foam, frilled tentacles for legs."""
    rose, rose_dark, pale, aqua = (250, 150, 186), (208, 100, 150), (255, 214, 230), (80, 208, 212)
    aqua_dark, brass, navy, pearl = (42, 146, 164), (232, 184, 82), (46, 62, 120), (240, 252, 252)
    s, j = body(6.1, pose, {"leg": 9.4, "arm": 9, "torso": 14, "shoulder": 2})
    with_angles(j, pose)
    hip, neck, up, lean = j["hip"], j["neck"], j["up"], j["lean"]
    s.origin = (s.origin[0], s.origin[1] - 3 * s.unit)

    def tentacle(root, swing, long, color, tip, width):
        previous = root
        for step in range(7):
            angle = up + 180 + swing + lean * 0.5 + math.sin(step * 1.25 + swing) * 24
            following = point(previous, angle, long / 7)
            s.limb(previous, following, width * (1 - step * 0.1), color, width * (0.9 - step * 0.1))
            previous = following
        s.dot(previous, width * 0.7, tip)

    back = -pose["leg"][0] * 0.35
    for side, swing, long, color in ((-4, -26, 19, rose_dark), (4, 12, 18, rose_dark), (-1.6, -10, 22, aqua_dark), (1.4, 4, 21, rose), (3, 20, 17, aqua)):
        tentacle(along(hip, up, 1, side), swing + back, long, color, pale, 4)
    hands(s, j, "far", rose_dark, 3.4, aqua_dark, 4)
    s.shape(hip, up, [(-4, -1), (4, -1), (6.4, 13), (-6, 13)], navy)                 # a chart rolled around its middle
    s.shape(hip, up, [(-1, 1), (4.2, 1), (5.4, 10), (-0.6, 10)], (244, 232, 196))
    s.limb(along(hip, up, 3, 0.4), along(hip, up, 6, 3), 0.8, rose_dark)
    s.limb(along(hip, up, 6, 3), along(hip, up, 8.6, 1), 0.8, rose_dark)
    tilt = j["head_up"]
    base = point(neck, tilt, 1)
    for side in range(-8, 9, 4):
        s.dot(along(base, tilt, 0.4, side), 5.4, aqua if side % 8 else pearl)
    s.shape(base, tilt, [(-10.4, 1), (10.4, 1), (10, 6), (7, 11), (0, 13.6), (-7, 11), (-10, 6)], rose)
    s.dot(along(base, tilt, 6.4, 0), 19, rose, 13)
    s.dot(along(base, tilt, 9.6, -4), 5, pale, 3)
    for side in (1, 5.4):
        s.dot(along(base, tilt, 4, side), 3.2, INK, 3.8)
        s.dot(along(base, tilt, 4.8, side + 0.4), 1.2, WHITE)
    s.dot(along(base, tilt, 9.8, 3.4), 5.6, brass)                                   # the compass
    s.dot(along(base, tilt, 9.8, 3.4), 4, pearl)
    s.limb(along(base, tilt, 8.6, 2.4), along(base, tilt, 11, 4.4), 0.9, (214, 60, 70))
    hands(s, j, "near", rose, 3.8, aqua, 4.6)
    return turned(s, pose)


def chaos_mage(pose):
    """A moth who tailors by moonlight, half carried by her wings: cream fluff, wings of indigo patchwork, yellow thread
    around her middle, comb feelers and a silver needle as long as an arm."""
    cream, cream_dark, indigo, indigo_dark = (248, 234, 204), (208, 184, 146), (74, 84, 172), (48, 54, 122)
    patch, thread, wood, needle = (142, 170, 232), (255, 206, 72), (168, 116, 78), (222, 228, 240)
    s, j = body(6.2, pose, {"leg": 8.6, "arm": 8.4, "torso": 14.5, "shoulder": 3})
    with_angles(j, pose)
    hip, neck, up, lean = j["hip"], j["neck"], j["up"], j["lean"]
    s.origin = (s.origin[0], s.origin[1] - 2 * s.unit)
    flap = (pose["leg"][0] - 20) * 0.25

    def wing(shift, turn, main, mark):
        root = along(hip, up, 12, -1 + shift)
        for swing, long, wide in ((-52 + turn - flap, 21, 13), (-104 + turn + flap, 15, 10)):
            direction = up - swing
            middle, tip = point(root, direction, long * 0.55), point(root, direction, long)
            s.limb(root, middle, 4, main, wide)
            s.limb(middle, tip, wide, main, wide * 0.6)
            s.shape(middle, direction, [(-2.6, -2.6), (2.6, -2.6), (2.6, 2.6), (-2.6, 2.6)], mark)
            s.dot(tip, 3, mark)

    wing(3, 14, indigo_dark, indigo)
    hands(s, j, "far", cream_dark, 3.6, cream_dark, 4)
    legs(s, j, "leg2", cream_dark, 3.4, indigo_dark)
    wing(0, 0, indigo, patch)
    legs(s, j, "leg", cream, 3.8, indigo_dark)
    s.dot(along(hip, up, 4, 0), 11, cream, 13)
    for row in range(4):                                                             # wound with thread
        s.limb(along(hip, up, 1 + row * 2, -4.8), along(hip, up, 1.6 + row * 2, 5), 1.3, thread if row % 2 == 0 else (226, 160, 40))
    for side, high in ((-4, 11), (0, 12.4), (4, 11), (-2, 14), (3, 14)):              # a ruff of fluff
        s.dot(along(hip, up, high, side), 6.4, cream)
    tilt = j["head_up"]
    skull = along(neck, tilt, 5.4, 0.8)
    s.dot(skull, 11.6, cream)
    s.dot(along(skull, tilt, 0.4, 3.4), 4.8, indigo_dark, 5.6)
    s.dot(along(skull, tilt, 1.8, 4.2), 1.6, WHITE)
    for side, turn in ((-2, 34), (2, -30)):                                          # feelers like combs
        root = along(skull, tilt, 4.8, side)
        end = point(root, tilt + turn, 9.4)
        s.limb(root, end, 1.4, wood, 1)
        for tooth in range(1, 5):
            spot = point(root, tilt + turn, tooth * 2.2)
            s.limb(point(spot, tilt + turn + 90, -2.4 + tooth * 0.3), point(spot, tilt + turn + 90, 2.4 - tooth * 0.3), 0.9, wood)
    hand, angle = hands(s, j, "near", cream, 4, cream, 4.8)
    s.limb(point(hand, angle + 14, -4), point(hand, angle + 14, 12), 1.9, needle, 0.7)
    s.dot(point(hand, angle + 14, -4), 3, needle)
    s.dot(point(hand, angle + 14, -4), 1.4, thread)
    return turned(s, pose)


# ---- Effects -----------------------------------------------------------------------------------------------------

def flame(cell, x, y, tall, wide, colors, sway=0.0):
    for part, color in zip((1, 0.68, 0.36), colors):
        high, half = tall * part, wide * part / 2
        cell.poly(curve([(x - half, y), (x - half * 0.9, y - high * 0.4), (x + sway * part, y - high), (x + half * 0.9, y - high * 0.42), (x + half, y)], 8), color)


def star(cell, x, y, outer, inner, points, color, turn=0.0):
    cell.poly([(x + math.cos(turn + k * math.pi / points) * (inner if k % 2 else outer),
                y + math.sin(turn + k * math.pi / points) * (inner if k % 2 else outer)) for k in range(points * 2)], color)


def effects():
    # Hellfire Rider: everything of his is food or kitchen, and too hot
    teal, cream, iron, link = (38, 156, 150), (252, 240, 214), (62, 60, 74), (190, 74, 60)
    fire = ((226, 72, 36), (250, 146, 46), (255, 226, 120))
    pictures = []
    for third in (1, 2, 3):                                                          # sausages on a string
        cell, end = Cell(379, 45), 376 * third / 3
        spots = [(x, 24 + math.sin(x * 0.035 + third) * 7) for x in range(10, int(end) - 8, 19)]
        for number, (x, y) in enumerate(spots):
            if number % 2 == third % 2:
                flame(cell, x, y - 2, 17, 13, fire, 4)
        cell.line(spots, 2, cream)
        for x, y in spots:
            cell.line([(x - 6, y - 1), (x + 6, y + 1)], 9, link)
            cell.line([(x - 5, y - 3), (x + 2, y - 2)], 1.8, (246, 150, 116))
        flame(cell, end - 10, 38, 32, 18, fire, 3)
        pictures.append(cell.finished(0.9))
    save("fx-links", pictures)
    pictures = []
    for phase in range(3):                                                           # a serving trolley on fire
        cell = Cell(119, 79)
        for lick in range(5):
            flame(cell, 14 + lick * 15, 40, 22 + (lick * 7 + phase * 9) % 18, 18, fire, -9)
        cell.poly([(12, 38), (100, 38), (97, 45), (15, 45)], teal)
        cell.poly([(18, 58), (96, 58), (94, 64), (20, 64)], teal)
        for x in (18, 94):
            cell.line([(x, 42), (x, 66)], 3, SILVER)
        cell.line([(16, 40), (4, 24)], 3, SILVER)
        cell.oval(62, 38, 19, 13, SILVER); cell.poly([(42, 38), (82, 38), (82, 52), (42, 52)], (38, 156, 150))
        cell.oval(62, 24, 3, 3, cream)
        for x in (24, 90):
            cell.oval(x, 70, 7, 7, iron)
            turn = phase * 0.7
            for spoke in range(3):
                a = turn + spoke * 1.047
                cell.line([(x - math.cos(a) * 5, 70 - math.sin(a) * 5), (x + math.cos(a) * 5, 70 + math.sin(a) * 5)], 1.2, SILVER)
        pictures.append(cell.finished(1))
    save("fx-trolley", pictures)
    for name, width, height, count in (("fx-grease", 79, 39, 5), ("fx-burner", 219, 45, 13)):
        pictures = []
        for phase in range(4):
            cell, size = Cell(width, height), 0.4 if phase == 3 else 1
            cell.oval(width / 2, height - 6, width * 0.46, 5, (120, 60, 40))
            for lick in range(count):
                x = 10 + lick * (width - 20) / (count - 1)
                flame(cell, x, height - 4, (height * 0.6 + (lick * 11 + phase * 7) % (height * 0.3)) * size, 17, fire, math.sin(phase * 2 + lick) * 5)
            pictures.append(cell.finished(0.8))
        save(name, pictures)
    pictures = []
    for phase in range(4):                                                           # the string swung overhead
        cell = Cell(159, 99)
        for part in range(14):
            angle = phase * 0.45 + part * math.tau / 14
            x, y = 79 + math.cos(angle) * 66, 36 + math.sin(angle) * 20
            if part % 2:
                flame(cell, x, y, 24, 14, fire, -math.sin(angle) * 8)
            cell.line([(x - math.sin(angle) * 6, y + math.cos(angle) * 2.4), (x + math.sin(angle) * 6, y - math.cos(angle) * 2.4)], 8.4, link)
        cell.line([(79, 88), (79 + math.cos(phase * 0.45) * 60, 38 + math.sin(phase * 0.45) * 18)], 2, cream)
        pictures.append(cell.finished(0.9))
    save("fx-lasso", pictures)
    pictures = []
    for phase in range(3):                                                           # a pot clapped over someone, boiling
        cell = Cell(79, 99)
        for puff in range(4):
            cell.oval(18 + puff * 14, 16 - (puff * 5 + phase * 4) % 9 + 4, 6, 5, (236, 240, 244))
        cell.line([(12, 30), (12, 90)], 4, teal); cell.line([(66, 30), (66, 90)], 4, teal)
        cell.line([(8, 28 + phase % 2), (70, 28 - phase % 2)], 7, SILVER)
        cell.oval(39, 21 + phase % 2, 5, 4, iron)
        cell.line([(12, 92), (66, 92)], 7, SILVER)
        for lick in range(4):
            flame(cell, 16 + lick * 15, 97, 14 + (lick + phase) % 3 * 4, 12, fire)
        pictures.append(cell.finished(0.9))
    save("fx-pot", pictures)
    pictures = []
    for phase in range(4):
        cell, far = Cell(139, 119), (30, 50, 56, 50)[phase]
        if phase < 3:
            star(cell, 69, 70, far, far * 0.6, 11, fire[0], phase)
            star(cell, 69, 70, far * 0.72, far * 0.42, 11, fire[1], phase + 0.2)
            cell.oval(69, 70, far * (0.4 - phase * 0.1), far * (0.4 - phase * 0.1), fire[2])
        for lid in range(5):
            angle = lid * 1.257 + phase * 0.2
            cell.oval(69 + math.cos(angle) * far, 66 + math.sin(angle) * far * 0.8, 6 - phase, 5 - phase, cream if lid % 2 else (236, 240, 244))
        pictures.append(cell.finished(0.8))
    save("fx-boilover", pictures)

    # Feral Claws: copper furrows and thrown earth
    copper, shine, mint, soil, soil_dark = (240, 150, 88), (255, 224, 180), (136, 222, 182), (140, 98, 70), (98, 66, 52)
    pictures = []
    for phase in range(3):
        cell = Cell(79, 79)
        for tine in (-13, -4.5, 4.5, 13):
            for flip in (-1, 1):
                line = [(8 + phase * 2 + step * 5.6, 39.5 + flip * (step * 5.6 - 31) + tine * (0.8 if flip > 0 else -0.8)) for step in range(12)]
                cell.line(line, 4.4 - phase * 0.7, copper if flip > 0 else mint, 1)
        cell.oval(39, 39, 6, 6, shine)
        pictures.append(cell.finished(0.7))
    save("fx-crossrake", pictures)
    pictures = []
    for phase in range(3):
        cell = Cell(139, 69)
        for tine in range(4):
            y = 14 + tine * 13 + math.sin(phase * 2 + tine) * 4
            cell.line(curve([(28 + phase * 8, y + 14), (76, y - 4), (128, y + 5 - phase * 5)]), 1, copper if (tine + phase) % 2 else shine, 6)
        for clod in range(7):
            cell.oval(12 + (clod * 17 + phase * 13) % 70, 20 + (clod * 23) % 40, 4, 3, soil if clod % 2 else soil_dark)
        pictures.append(cell.finished(0.7))
    save("fx-furrows", pictures)
    pictures = []
    for phase in range(2):
        cell = Cell(89, 109)
        for ring in range(6):
            y, wide = 100 - ring * 16, 37 - ring * 3.4
            cell.line(curve([(44 - wide, y - 5 * (1 - phase * 2)), (44, y + 6), (44 + wide, y - 4 + 8 * phase)]), 2, copper if ring % 2 else shine, 6)
        for clod in range(8):
            cell.oval(10 + (clod * 29 + phase * 11) % 70, 20 + clod * 10, 4, 3.4, soil)
        pictures.append(cell.finished(0.7))
    save("fx-corkscrew", pictures)
    pictures = []
    for phase in range(3):
        cell = Cell(89, 99)
        for sprout in range(9):
            angle = sprout * 0.698 + phase * 0.5
            x, y = 44 + math.cos(angle) * 36, 58 + math.sin(angle) * 32
            cell.line([(x, y + 7), (x + math.cos(angle) * 4, y - 6)], 3, mint, 1)
            cell.oval(x + 3, y - 4, 4, 2.4, (190, 246, 214))
            cell.oval(x - 2, y + 8, 3, 2, copper)
        pictures.append(cell.finished(0.7))
    save("fx-sprouts", pictures)

    # Star Sentinel: his door, flat, on edge and slammed
    green, green_dark, brass, frame = (58, 148, 82), (36, 104, 58), (244, 200, 84), (238, 230, 214)

    def door(cell, x, y, half_width, half_height):
        cell.poly([(x - half_width, y - half_height), (x + half_width, y - half_height), (x + half_width, y + half_height), (x - half_width, y + half_height)], green)
        for x0, x1 in ((-0.78, -0.1), (0.1, 0.78)):
            for y0, y1 in ((-0.84, -0.16), (0.2, 0.84)):
                cell.poly([(x + half_width * x0, y + half_height * y0), (x + half_width * x1, y + half_height * y0),
                           (x + half_width * x1, y + half_height * y1), (x + half_width * x0, y + half_height * y1)], green_dark)
        cell.line([(x - half_width * 0.4, y), (x + half_width * 0.4, y)], 2, brass)
        cell.oval(x + half_width * 0.76, y, 2.6, 2.6, brass)

    pictures = []
    for quarter in range(4):
        cell = Cell(69, 69)
        door(cell, 34.5, 34.5, 14, 25)
        pictures.append(cell.turned(quarter * 45).finished(1))
    save("fx-door", pictures)
    pictures = []
    for phase in range(2):
        cell = Cell(119, 89)
        for streak in range(6):
            y = 12 + streak * 13
            cell.line([(4 + (streak * 11 + phase * 9) % 26, y), (78, y)], 1, frame if streak % 2 else brass, 5)
        door(cell, 94, 46, 13, 36)
        pictures.append(cell.finished(1))
    save("fx-doorfront", pictures)
    pictures = []
    for phase in range(3):
        cell = Cell(159, 109)
        if phase == 0:
            door(cell, 100, 40, 16, 34); cell.turned(-20)
        else:
            star(cell, 112, 66, 40 - phase * 5, 22, 9, brass, phase * 0.3)
            star(cell, 112, 66, 26 - phase * 5, 14, 9, frame, phase * 0.3 + 0.2)
            door(cell, 100, 64, 17, 36)
        pictures.append(cell.finished(1))
    save("fx-doorslam", pictures)
    pictures = []
    for phase in range(2):
        cell = Cell(99, 119)
        for ring in range(4):
            cell.line(curve([(14 + ring * 5, 108 - ring * 22), (50, 116 - ring * 24), (86 - ring * 5, 100 - ring * 22)]), 1, brass if ring % 2 else frame, 5)
        door(cell, 50, 40, 26 if phase == 0 else 9, 32)
        pictures.append(cell.finished(1))
    save("fx-doorspin", pictures)
    pictures = []
    for phase in range(4):
        cell, wide = Cell(219, 89), (0.5, 0.86, 1, 0.94)[phase]
        for burst in range(11):
            angle = math.pi + burst * math.pi / 10
            cell.line([(109 + math.cos(angle) * 30 * wide, 82 + math.sin(angle) * 16), (109 + math.cos(angle) * 104 * wide, 82 + math.sin(angle) * 72 * wide)],
                      9 - phase * 2, brass if burst % 2 else frame, 1)
        for brick in range(7):
            x, y = 109 + (brick - 3) * 28 * wide, 70 - abs(brick % 3 - 1) * 14 * wide - phase * 5
            cell.poly([(x - 6, y - 3), (x + 6, y - 4), (x + 6, y + 3), (x - 6, y + 4)], (196, 112, 84))
        pictures.append(cell.finished(0.9))
    save("fx-housewarming", pictures)

    # Wand Duelist: sound you can see
    violet, violet_light, gold, gold_dark, lime = (142, 82, 204), (206, 164, 250), (246, 198, 78), (190, 134, 44), (188, 236, 84)

    def note(cell, x, y, size, color, tails=1):
        cell.oval(x, y, size, size * 0.76, color)
        cell.line([(x + size * 0.8, y), (x + size * 0.8, y - size * 3)], size * 0.44, color)
        for tail in range(tails):
            cell.line([(x + size * 0.8, y - size * (3 - tail * 0.8)), (x + size * 2.1, y - size * (2.2 - tail * 0.8))], size * 0.6, color, size * 0.24)

    for name, color, light, tails in (("fx-sharpnote", violet, violet_light, 2), ("fx-longrest", gold, WHITE, 0)):
        pictures = []
        for phase in range(2):
            cell = Cell(49, 39)
            cell.line([(2 + phase * 3, 24), (22, 24)], 1, light, 7)
            note(cell, 28, 28, 7.4, color, tails)
            cell.oval(26, 26, 2.4, 1.8, light)
            pictures.append(cell.finished(0.9))
        cell = Cell(49, 39)
        star(cell, 24, 20, 19, 9, 8, color); star(cell, 24, 20, 11, 5, 8, light, 0.3)
        save(name, pictures + [cell.finished(0.8)])
    pictures = []
    for phase in range(3):                                                           # a trombone to ride on
        cell, out = Cell(159, 59), phase * 7
        cell.line([(18, 26), (118 + out, 26)], 5, gold); cell.line([(40, 40), (118 + out, 40)], 5, gold)
        cell.line(curve([(118 + out, 26), (128 + out, 33), (118 + out, 40)]), 5, gold)
        cell.line(curve([(40, 40), (28, 46), (18, 40), (18, 26)]), 5, gold_dark)
        cell.poly([(18, 21), (18, 31), (2, 42), (2, 10)], gold); cell.oval(3, 26, 3, 16, gold_dark)
        for bar in (58, 92 + out):
            cell.line([(bar, 26), (bar, 40)], 3, gold_dark)
        cell.line([(22, 24.6), (112 + out, 24.6)], 1.2, (255, 242, 190))
        note(cell, 14 + phase * 5, 56 - phase * 2, 3.6, violet)
        pictures.append(cell.finished(1))
    save("fx-trombone", pictures)
    pictures = []
    for phase in range(4):                                                           # rings of staves around him
        cell = Cell(139, 119)
        for line in range(5):
            wide, high = 40 + line * 6 + phase * 2, 36 + line * 5 + phase * 2
            ring = [(69 + math.cos(a / 24 * math.tau) * wide, 62 + math.sin(a / 24 * math.tau) * high) for a in range(25)]
            cell.line(ring, 1.8, violet_light if line % 2 else violet)
        for mark in range(6):
            angle = mark * 1.047 + phase * 0.5
            note(cell, 69 + math.cos(angle) * 54, 64 + math.sin(angle) * 47, 4.6, gold if mark % 2 else lime)
        pictures.append(cell.finished(0.6))
    save("fx-soundwall", pictures)
    pictures = []
    for phase in range(3):                                                           # who is held stands in a bar of rest
        cell = Cell(69, 29)
        for k in range(3):
            angle = phase * 0.7 + k * 2.094
            note(cell, 32 + math.cos(angle) * 23, 19 + math.sin(angle) * 6, 3.8, gold if k else violet, 1)
        pictures.append(cell.finished(0.8))
    save("fx-dizzynotes", pictures)
    pictures = []
    for phase in range(4):                                                           # an elephant made of a brass band
        cell, step = Cell(219, 149), math.sin(phase * math.pi / 2) * 9
        for foot, swing in ((62, step), (88, -step), (134, step), (156, -step)):
            cell.line([(foot, 92), (foot + swing, 138)], 21, gold_dark if swing < 0 else gold, 17)
            cell.line([(foot + swing - 8, 140), (foot + swing + 8, 140)], 7, violet)
        cell.line(curve([(42, 70), (28, 84), (30, 104)]), 5, gold_dark, 2)
        cell.oval(104, 70, 66, 42, gold)
        cell.oval(104, 82, 52, 26, gold_dark); cell.oval(104, 74, 54, 28, gold)
        for valve in (82, 102, 122):
            cell.line([(valve, 32), (valve, 20 + (phase + valve) % 3 * 3)], 6, SILVER); cell.oval(valve, 18 + (phase + valve) % 3 * 3, 6, 3.4, WHITE)
        cell.poly([(66, 40), (142, 40), (136, 84), (72, 84)], violet); cell.line([(66, 44), (142, 44)], 4, violet_light)
        cell.oval(160, 58, 26, 27, gold)
        cell.oval(146, 60, 17, 24, gold_dark); cell.oval(146, 60, 12, 18, violet_light)
        cell.line(curve([(178, 62), (194, 78), (192, 98), (204, 98)]), 14, gold, 10)
        cell.poly([(198, 92), (198, 106), (216, 116), (216, 82)], gold); cell.oval(215, 99, 3, 17, gold_dark)
        cell.oval(170, 50, 3.4, 4, INK); cell.oval(171, 48.6, 1.2, 1.4, WHITE)
        cell.line([(176, 74), (194, 70)], 5, WHITE, 2)
        cell.line([(70, 52), (92, 38)], 3, (255, 242, 190))
        pictures.append(cell.finished(1.2))
    save("fx-brass-elephant", pictures)

    # Mystic Sorcerer: sea water, foam and kelp
    aqua, deep, foam, coral, kelp = (80, 208, 212), (30, 122, 156), (236, 254, 252), (250, 150, 186), (72, 150, 96)
    pictures = []
    for phase in range(2):                                                           # sea urchins, spines first
        cell = Cell(35, 27)
        cell.line([(2 + phase * 3, 13), (16, 13)], 1, foam, 8)
        star(cell, 21, 13.5, 12, 5, 9, deep, phase * 0.3); cell.oval(21, 13.5, 6, 6, coral); cell.oval(19.6, 11.6, 2, 1.6, foam)
        pictures.append(cell.finished(0.7))
    cell = Cell(35, 27)
    for drop in range(7):
        cell.oval(17 + math.cos(drop * 0.9) * 10, 13 + math.sin(drop * 0.9) * 9, 3, 3, aqua if drop % 2 else foam)
    save("fx-urchin", pictures + [cell.finished(0.7)])

    def whirl(cell, x, y, wide, high, phase):
        cell.oval(x, y, wide, high, deep)
        cell.oval(x, y, wide * 0.86, high * 0.86, aqua)
        for arm in range(4):
            line = [(x + math.cos(phase + arm * 1.571 + k * 0.26) * wide * (0.9 - k * 0.055),
                     y + math.sin(phase + arm * 1.571 + k * 0.26) * high * (0.9 - k * 0.055)) for k in range(15)]
            cell.line(line, max(2.4, min(wide, high) * 0.15), foam if arm % 2 else deep, 1.2)

    pictures = []
    for phase, size in enumerate((0.5, 1, 0.94, 0.4)):                               # a tide pool: he sinks in, he comes up
        cell = Cell(89, 79)
        whirl(cell, 44, 66, 40 * size, 10 * size, phase)
        for jet in range(5):
            x, tall = 44 + (jet - 2) * 15 * size, (24 + (jet * 13 + phase * 17) % 34) * size
            cell.line([(x, 66), (x + (jet - 2) * 2, 66 - tall)], 8 * size, aqua, 3); cell.oval(x + (jet - 2) * 2, 64 - tall, 4 * size, 4 * size, foam)
        pictures.append(cell.finished(0.7))
    save("fx-tidepool", pictures)
    pictures = []
    for phase in range(3):                                                           # bands of kelp
        cell = Cell(79, 89)
        for band in range(4):
            y = 20 + band * 18 + math.sin(phase + band) * 2
            cell.line(curve([(10, y - 4), (39, y + 6), (69, y - 4)]), 8, kelp if band % 2 else (104, 186, 112))
            for bulb in (18, 39, 60):
                cell.oval(bulb + (band * 5 + phase * 3) % 8, y + 2, 3.4, 3, (206, 220, 110))
        pictures.append(cell.finished(0.8))
    save("fx-kelp", pictures)
    pictures = []
    for phase, size in enumerate((0.4, 0.66, 0.88, 1)):                              # one big bubble
        cell = Cell(199, 129)
        wide, high = 96 * size, 60 * size
        for ring, color, width in ((1, aqua, 7 - phase), (0.88, foam, 2.6), (0.72, coral, 2.4)):
            cell.line([(99 + math.cos(a / 30 * math.tau) * wide * ring, 66 + math.sin(a / 30 * math.tau) * high * ring) for a in range(31)], width, color)
        cell.line(curve([(99 - wide * 0.66, 66 - high * 0.3), (99 - wide * 0.46, 66 - high * 0.6), (99 - wide * 0.16, 66 - high * 0.74)]), 6, foam, 2)
        for drop in range(8):
            cell.oval(99 + math.cos(drop * 0.785) * wide * 0.94, 66 + math.sin(drop * 0.785) * high * 0.94, 4, 4, foam)
        pictures.append(cell.finished(0.6))
    save("fx-bubble", pictures)
    pictures = []
    for phase in range(4):                                                           # a waterspout
        cell = Cell(139, 139)
        for level in range(9):
            y, wide = 128 - level * 13, 16 + level * 5.4
            x = 69 + math.sin(level * 0.8 + phase * 1.571) * 6
            cell.oval(x, y, wide, 8.6, deep if level % 2 else aqua)
            cell.line(curve([(x - wide * 0.8, y - 1), (x, y + 5), (x + wide * 0.8, y - 1)]), 2.4, foam, 1)
        pictures.append(cell.finished(0.8))
    save("fx-waterspout", pictures)
    pictures = []
    for phase in range(4):
        cell, far = Cell(279, 129), (0.4, 0.74, 0.94, 1)[phase]
        for jet in range(13):
            angle = math.pi + jet * math.pi / 12
            x, y = 139 + math.cos(angle) * 132 * far, 122 + math.sin(angle) * 112 * far
            cell.line([(139 + math.cos(angle) * 40 * far, 122 + math.sin(angle) * 20), (x, y)], 13 - phase * 2, aqua if jet % 2 else deep, 5)
            cell.oval(x, y, 7 - phase, 7 - phase, foam)
        if phase < 3:
            cell.oval(139, 116, 60 * far, 14, foam)
        pictures.append(cell.finished(0.8))
    save("fx-breaker", pictures)

    # Chaos Mage: needles, thread and cloth
    indigo, sky, thread, amber, steel = (74, 84, 172), (142, 170, 232), (255, 206, 72), (226, 160, 40), (226, 232, 244)
    pictures = []
    for phase in range(2):
        cell = Cell(49, 25)
        cell.line(curve([(1, 12 + phase * 4), (10, 7 + phase * 6), (18, 12.5)]), 2.4, thread)
        cell.line([(18, 12.5), (46, 12.5)], 5, steel, 1); cell.oval(20, 12.5, 4, 4, steel); cell.oval(20, 12.5, 1.8, 1.8, indigo)
        pictures.append(cell.finished(0.8))
    cell = Cell(49, 25)
    star(cell, 30, 12.5, 12, 4, 6, thread); star(cell, 30, 12.5, 7, 3, 6, WHITE, 0.4)
    save("fx-needle", pictures + [cell.finished(0.8)])
    pictures = []
    for phase in range(2):
        cell = Cell(119, 79)
        for strand in range(6):
            y = 12 + strand * 11
            cell.line(curve([(4, y + 5), (34, y - 6 + phase * 10), (66, y + 6 - phase * 9), (98, y)]), 1, (thread, sky, WHITE)[strand % 3], 4)
        pictures.append(cell.finished(0.6))
    save("fx-silk", pictures)
    pictures = []
    for phase in range(3):                                                           # strings from above, as on a puppet
        cell = Cell(79, 139)
        cell.line([(12, 12 + phase), (66, 8 + phase)], 6, (168, 116, 78)); cell.line([(39, 2 + phase), (39, 20 + phase)], 6, (168, 116, 78))
        for top, low in ((14, 20), (30, 32), (48, 46), (64, 58)):
            cell.line([(top, 13 + phase), (low, 126 - (top + phase * 7) % 30)], 1.8, thread)
        for loop in (74, 104):
            cell.line(curve([(16, loop), (39, loop + 6), (62, loop)]), 3, amber)
        pictures.append(cell.finished(0.7))
    save("fx-strings", pictures)
    pictures = []
    for phase in range(4):                                                           # a pincushion as wide as a carpet
        cell, tall = Cell(179, 69), (0.7, 1, 0.84, 0.3)[phase]
        cell.oval(89, 56, 84, 11, indigo); cell.oval(89, 54, 74, 8, sky)
        for stitch in range(10):
            cell.line([(22 + stitch * 14, 58), (30 + stitch * 14, 58)], 2, thread)
        for pin in range(9):
            x = 18 + pin * 18
            high = (30 + (pin * 13) % 18) * tall
            cell.line([(x, 54), (x + (pin % 3 - 1) * 4, 54 - high)], 3, steel, 1.6)
            cell.oval(x + (pin % 3 - 1) * 4, 54 - high, 3.6, 3.6, (thread, (250, 128, 98), WHITE)[pin % 3])
        pictures.append(cell.finished(0.8))
    save("fx-pincushion", pictures)
    pictures = []
    for phase in range(4):                                                           # the whole cloth comes apart
        cell, far = Cell(279, 149), (0.4, 0.72, 0.92, 1)[phase]
        for strand in range(16):
            angle = strand * math.tau / 16 + phase * 0.12
            wave = [(139 + math.cos(angle + math.sin(k * 0.9) * 0.1) * 130 * far * k / 9, 78 + math.sin(angle + math.sin(k * 0.9) * 0.1) * 66 * far * k / 9) for k in range(2, 10)]
            cell.line(wave, 5 - phase * 0.6, (thread, sky, indigo, WHITE)[strand % 4], 2)
        for scrap in range(12):
            angle = scrap * 0.5236 + phase * 0.3
            x, y, size = 139 + math.cos(angle) * 112 * far, 78 + math.sin(angle) * 56 * far, 9 - phase
            cell.poly([(x + math.cos(angle + k * 1.571) * size, y + math.sin(angle + k * 1.571) * size) for k in range(4)], indigo if scrap % 2 else sky)
        if phase < 2:
            star(cell, 139, 78, 34, 16, 8, WHITE, phase * 0.4)
        pictures.append(cell.finished(0.8))
    save("fx-unravel", pictures)


FIGHTERS = {"hellfire-rider": hellfire_rider, "feral-claws": feral_claws, "star-sentinel": star_sentinel, "wand-duelist": wand_duelist,
            "mystic-sorcerer": mystic_sorcerer, "chaos-mage": chaos_mage}


def make():
    for name, draw in FIGHTERS.items():
        write = full_poses.write_strips if name == "hellfire-rider" else write_strips
        pack(write(name, draw), "--fighter", name)
    effects()


if __name__ == "__main__":
    make()

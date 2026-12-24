#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 OpenLF2 contributors
"""Draws the placeholder art and sounds of mods/multiverse-pack. Needs Pillow and numpy.

The fighters are drawn as green-screen strips (tools/multiverse-pack/strips) and packed by tools/pack_sprites.py, the
same way as your own art. Nothing comes from the original game or any other work. It overwrites the sheets in assets/:

    python3 tools/multiverse-pack/make_placeholders.py
"""
import math
import shutil
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "mods/multiverse-pack/assets"
STRIPS = ["move", "action", "hurt", "special"]
BIG, SHRINK = 640, 2                          # a sprite is drawn on BIG x BIG and saved at half of that
INK = (24, 20, 30)


def point(origin, angle, length):
    """Angles in degrees: 0 is down, 90 forward (right), 180 up, -90 back."""
    a = math.radians(angle)
    return origin[0] + math.sin(a) * length, origin[1] + math.cos(a) * length


class Sprite:
    """Drawing in the fighter's own units: 52 is a standard standing height."""

    def __init__(self, unit):
        self.image = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))
        self.draw, self.unit, self.origin = ImageDraw.Draw(self.image), unit, (BIG / 2, BIG * 0.62)

    def at(self, p):
        return self.origin[0] + p[0] * self.unit, self.origin[1] + p[1] * self.unit

    def limb(self, a, b, width, color, end=None):
        a, b, r, q = self.at(a), self.at(b), width * self.unit / 2, (end or width) * self.unit / 2
        turn = math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi / 2
        x, y = math.cos(turn), math.sin(turn)
        self.draw.polygon([(a[0] + x * r, a[1] + y * r), (b[0] + x * q, b[1] + y * q), (b[0] - x * q, b[1] - y * q),
                           (a[0] - x * r, a[1] - y * r)], fill=color)
        for (cx, cy), size in ((a, r), (b, q)):
            self.draw.ellipse([cx - size, cy - size, cx + size, cy + size], fill=color)

    def dot(self, p, width, color, height=None):
        x, y = self.at(p)
        w, h = width * self.unit / 2, (height or width) * self.unit / 2
        self.draw.ellipse([x - w, y - h, x + w, y + h], fill=color)

    def shape(self, origin, up, corners, color):
        """(forward, up) pairs in a frame whose up is the angle `up`."""
        self.draw.polygon([self.at(point(point(origin, up, y), up - 90, x)) for x, y in corners], fill=color)

    def rope(self, a, b, width, light, dark):
        """A limb with diagonal turns, like a ship's rope."""
        self.limb(a, b, width, light)
        length = math.dist(a, b)
        angle = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))
        for step in range(int(length / 2.6) + 1):
            p = point(a, angle, min(length, step * 2.6))
            self.limb(point(p, angle + 60, -width * 0.42), point(p, angle + 60, width * 0.42), 0.9, dark)

    def finished(self):
        """With a dark outline, at the size it is saved in."""
        alpha = self.image.getchannel("A")
        thick = max(3, round(self.unit * 0.9)) | 1
        outline = Image.new("RGBA", self.image.size, INK + (255,))
        outline.putalpha(alpha.filter(ImageFilter.MaxFilter(thick)))
        outline.alpha_composite(self.image)
        return outline.resize((BIG // SHRINK, BIG // SHRINK), Image.Resampling.LANCZOS)


# One pose per cell of the 16. lean: torso from upright, forward positive; near, far: arms; leg, leg2: legs (upper and
# lower limb angle); head: extra tilt; turn: the whole figure.
POSES = [
    dict(lean=3, near=(16, 40), far=(34, 64), leg=(10, -4), leg2=(-12, -16)),                         # idle
    dict(lean=7, near=(-28, 6), far=(38, 74), leg=(28, 10), leg2=(-24, -36)),                         # step
    dict(lean=7, near=(34, 70), far=(-26, 4), leg=(-22, -40), leg2=(26, 6)),                          # step2
    dict(lean=26, near=(-56, 20), far=(60, 120), leg=(62, -4), leg2=(-42, -84)),                      # run
    dict(lean=8, near=(118, 150), far=(-70, -40), leg=(64, -30), leg2=(12, -56)),                     # jump
    dict(lean=0, near=(62, 168), far=(80, 172), leg=(24, -8), leg2=(-22, -30)),                       # guard
    dict(lean=16, near=(88, 90), far=(-50, 20), leg=(34, 0), leg2=(-30, -36)),                        # punch
    dict(lean=-22, near=(-50, -10), far=(60, 110), leg=(96, 98), leg2=(4, -4)),                       # kick
    dict(lean=-22, near=(70, 40), far=(-50, -20), leg=(26, 4), leg2=(-12, -32), head=-18),            # hurt
    dict(lean=-8, near=(130, 110), far=(-120, -100), leg=(30, 6), leg2=(4, -22), head=-14, turn=-68), # falling
    dict(lean=0, near=(16, 8), far=(-18, -8), leg=(6, 2), leg2=(-6, -2), turn=-90),                   # lying
    dict(lean=34, near=(12, 30), far=(30, 50), leg=(78, -36), leg2=(18, -76)),                        # crouch
    dict(lean=10, near=(74, 92), far=(104, 118), leg=(26, 0), leg2=(-26, -34)),                       # cast
    dict(lean=52, near=(-60, -40), far=(96, 92), leg=(-20, -56), leg2=(-46, -78)),                    # dash
    dict(lean=2, near=(174, 180), far=(-30, 6), leg=(46, -36), leg2=(-8, -26)),                       # rise
    dict(lean=-8, near=(126, 176), far=(-126, -176), leg=(24, 2), leg2=(-24, -2), head=-10),          # power
]


def body(unit, pose, build):
    """Joints of a pose. build: leg, arm, torso (lengths)."""
    s = Sprite(unit)
    lean = pose["lean"]
    hip = (0, 0)
    neck = point(hip, 180 - lean, build["torso"])
    joints = {"hip": hip, "neck": neck, "up": 180 - lean, "lean": lean, "head_up": 180 - lean - pose.get("head", 0)}
    for name in ("leg", "leg2"):
        knee = point(hip, pose[name][0], build["leg"])
        joints[name] = (knee, point(knee, pose[name][1], build["leg"] * 1.05), pose[name][1])
    for name in ("near", "far"):
        shoulder = point(neck, -lean, build.get("shoulder", 3))
        elbow = point(shoulder, pose[name][0], build["arm"])
        joints[name] = (shoulder, elbow, point(elbow, pose[name][1], build["arm"]))
    return s, joints


def turned(sprite, pose):
    picture = sprite.finished()
    return picture.rotate(-pose["turn"], Image.Resampling.BICUBIC) if "turn" in pose else picture


def sootwick(pose):
    """A lanky chimney sweep: a bent stovepipe hat, brass goggles, a long plum tailcoat, a round brush on his back."""
    plum, plum_dark, slate, slate_dark = (112, 72, 126), (76, 48, 90), (92, 100, 122), (62, 68, 86)
    brass, ember, skin, brush = (222, 176, 78), (236, 104, 58), (226, 184, 150), (70, 58, 62)
    s, j = body(6.4, pose, {"leg": 11, "arm": 8.5, "torso": 16})
    hip, neck, up, lean = j["hip"], j["neck"], j["up"], j["lean"]
    # The brush: a rod across the back with a round head of bristles.
    low, high = point(neck, up + 200, 17), point(neck, up + 38, 13)
    s.limb(low, high, 1.6, brass)
    for spoke in range(0, 360, 24):
        s.limb(high, point(high, spoke, 5.6), 1.3, brush)
    s.dot(high, 4, slate)

    def arm(name, sleeve, glove):
        shoulder, elbow, hand = j[name]
        s.limb(shoulder, elbow, 4.6, sleeve, 4)
        s.limb(elbow, hand, 4, sleeve, 5)
        s.dot(hand, 4.4, glove)

    def leg(name, trousers, boot):
        knee, foot, angle = j[name]
        s.limb(hip, knee, 6, trousers, 4.6)
        s.limb(knee, foot, 4.4, trousers, 3.8)
        s.limb(point(knee, angle, 7), foot, 5.2, boot)
        s.limb(foot, point(foot, angle + 82, 4.4), 4.2, boot)

    arm("far", plum_dark, brass)
    leg("leg2", slate_dark, INK)
    for swing, color in ((-34, plum_dark), (-14, plum)):       # two coat tails
        s.shape(hip, up + 180 + lean * 0.4 + swing, [(-3.4, -2), (3.4, -2), (4.2, 13), (0, 17), (-4, 13)], color)
    leg("leg", slate, INK)
    s.shape(hip, up, [(-5, -2), (5, -2), (6.4, 15), (3, 18), (-4, 18), (-6.6, 14)], plum)
    s.shape(hip, up, [(1, 0), (4.4, 0), (5.4, 13), (2, 16)], slate)
    for button in (4, 8, 12):
        s.dot(point(point(hip, up, button), up - 90, 3), 1.6, brass)
    # A scarf that flies back.
    for drop, reach in ((0, 13), (3, 10)):
        s.limb(point(neck, up, 0.5), point(point(neck, up + 100, reach), 0, drop), 3, ember, 2)
    tilt = j["head_up"]
    skull = point(neck, tilt, 5.5)
    s.dot(skull, 10.4, skin)
    s.limb(point(neck, tilt - 90, -3.4), point(neck, tilt - 90, 4), 4.2, ember)
    s.shape(skull, tilt, [(-5, 0.2), (5.6, 0.2), (5.6, 3.6), (-5, 3.6)], INK)
    s.dot(point(point(skull, tilt, 2), tilt - 90, 3.6), 4, brass)
    s.dot(point(point(skull, tilt, 2), tilt - 90, 4), 2.2, (180, 232, 240))
    s.shape(skull, tilt, [(-7.6, 4), (8, 4), (8, 5.6), (-7.6, 5.6)], slate_dark)
    s.shape(skull, tilt, [(-4.8, 5), (4.8, 5), (4.6, 11), (2.8, 17), (-5.8, 16), (-5, 10)], slate_dark)
    s.shape(skull, tilt, [(-4.9, 6), (4.8, 6), (4.7, 8.4), (-5, 8.4)], ember)
    arm("near", plum, brass)
    return turned(s, pose)


def hawser(pose, swollen=False):
    """A stout old captain: a teal two-cornered hat, a mustard greatcoat, a white beard, ropes for sleeves. The storm
    form is all chest and fists."""
    mustard, mustard_dark, teal, coral = (226, 172, 66), (166, 118, 44), (44, 128, 142), (238, 112, 96)
    cream, twine, skin, boot = (240, 226, 194), (176, 140, 96), (222, 160, 124), (92, 60, 50)
    white, navy = (246, 246, 242), (52, 64, 104)
    size = dict(leg=9.5, arm=9.5, torso=15) if not swollen else dict(leg=8, arm=12, torso=20, shoulder=5)
    s, j = body(6.2 if not swollen else 5.6, pose, size)
    hip, neck, up, lean = j["hip"], j["neck"], j["up"], j["lean"]
    wide = 1.75 if swollen else 1.0

    def arm(name, light, fist):
        shoulder, elbow, hand = j[name]
        s.rope(shoulder, elbow, 5.4 * wide, light, twine)
        s.rope(elbow, hand, 5 * wide, light, twine)
        s.dot(hand, 6.6 * wide, fist)

    def leg(name, trousers, shoe):
        knee, foot, angle = j[name]
        s.limb(hip, knee, 8 * (1.3 if swollen else 1), trousers, 7)
        s.limb(knee, foot, 6.4, trousers, 6)
        s.limb(point(knee, angle, 4), foot, 7.4 * (1.15 if swollen else 1), shoe)
        s.limb(foot, point(foot, angle + 84, 4), 5.4, shoe)

    arm("far", (214, 198, 164), (188, 130, 100))
    leg("leg2", (38, 48, 80), (70, 46, 40))
    s.shape(hip, up + 180 + lean * 0.5 - 16, [(-6 * wide, -4), (5, -4), (6, 9), (-8 * wide, 10)], mustard_dark)
    leg("leg", navy, boot)
    belly = point(point(hip, up, size["torso"] * 0.42), up - 90, 1.4)
    chest = point(point(hip, up, size["torso"] * 0.82), up - 90, 0.6)
    s.limb(point(hip, up, 1), chest, 17 * (1.25 if swollen else 1), mustard, 15 * wide)
    s.dot(belly, 18 * (1.3 if swollen else 1), mustard)
    s.shape(hip, up, [(3, -1), (8.4 * wide, 1), (8.6 * wide, size["torso"] * 0.9), (3, size["torso"])], navy)
    s.limb(point(point(hip, up, 3), up - 90, -7.6 * wide), point(point(hip, up, 3), up - 90, 8.6 * wide), 3, boot)
    s.dot(point(point(hip, up, 3), up - 90, 6 * wide), 4, cream)
    for button in (0.45, 0.7):
        s.dot(point(point(hip, up, size["torso"] * button), up - 90, 4.4 * wide), 1.8, cream)
    tilt = j["head_up"]
    skull = point(point(neck, tilt, 5 if not swollen else 3), tilt - 90, 1 if not swollen else 4)
    s.dot(skull, 11, skin)
    for along, across, w in ((-3, 3, 8), (-6, 3.4, 6.6), (-1, -2, 5), (-9, 3.6, 4)):       # the beard
        s.dot(point(point(skull, tilt, along), tilt - 90, across), w, white)
    s.dot(point(skull, tilt - 86, 5.8), 3, coral)
    s.dot(point(point(skull, tilt, 1.8), tilt - 90, 3.4), 1.7, INK)
    s.shape(skull, tilt, [(-10.6, 4.4), (-6, 2.8), (7, 2.8), (11, 5.4), (6, 7.6), (0.6, 12), (-5, 8.6)], teal)
    s.limb(point(point(skull, tilt, 3.4), tilt - 90, -8), point(point(skull, tilt, 3.6), tilt - 90, 8.4), 1.4, cream)
    s.limb(point(point(skull, tilt, 9), tilt - 90, -3), point(point(skull, tilt, 12), tilt - 90, -9), 3.4, coral, 1.6)
    arm("near", cream, skin)
    return turned(s, pose)


def deckhand(pose):
    """A crab in a sailor's cap. It has no standing legs to speak of, so the poses only tilt it and move its claws."""
    shell, shell_dark, pale, white, blue = (232, 122, 74), (178, 78, 56), (250, 206, 150), (246, 246, 242), (58, 92, 168)
    s = Sprite(8.2)
    lean = max(-24, min(24, pose["lean"] * 0.6))
    middle, up = (0, 0), 180 - lean
    lift = pose["leg"][0] * 0.05
    for side in (-1, 1):
        for index in range(3):
            root = point(point(middle, up, -3), up - 90, side * (3 + index * 3))
            knee = (root[0] + side * (3 + index), root[1] + 1 + lift * (index % 2))
            s.limb(root, knee, 2.4, shell_dark)
            s.limb(knee, (knee[0] + side * 1.4, 10.5 - (lift if index % 2 else 0)), 1.8, shell_dark, 1.2)

    def claw(angles, x, color):
        root = point(point(middle, up, 1), up - 90, x)
        elbow = point(root, angles[0], 6)
        hand = point(elbow, angles[1], 6)
        s.limb(root, elbow, 3, color)
        s.limb(elbow, hand, 3, color)
        s.dot(point(hand, angles[1], 2), 8, color)
        s.shape(point(hand, angles[1], 2), angles[1], [(-1.2, 1), (1.2, 1), (0, 6)], (0, 0, 0, 0))
        for side in (-1, 1):
            s.limb(point(hand, angles[1] + side * 40, 3.4), point(hand, angles[1] + side * 16, 7.6), 2.6, color, 1.2)

    claw(pose["far"], -6, shell_dark)
    s.dot(middle, 24, shell, 15)
    s.dot(point(middle, 0, 3), 17, pale, 7)
    for x in (-3, 3.4):
        eye = point(point(middle, up, 11), up - 90, x + 1)
        s.limb(point(middle, up, 5), eye, 1.8, shell_dark)
        s.dot(eye, 4.6, white)
        s.dot((eye[0] + 0.9, eye[1]), 2, INK)
    cap = point(middle, up, 14)
    s.shape(cap, up, [(-6, -0.6), (7, -0.6), (6.4, 2), (-5.6, 2)], blue)
    s.shape(cap, up, [(-5, 1.8), (6, 1.8), (7.6, 5), (-6.4, 5)], white)
    claw(pose["near"], 7, shell)
    return turned(s, pose)


def hands(s, j, name, color, width, glove, size):
    shoulder, elbow, hand = j[name]
    s.limb(shoulder, elbow, width, color)
    s.limb(elbow, hand, width * 0.9, color)
    s.dot(hand, size, glove)
    return hand, j[name + "_angle"]


def legs(s, j, name, color, width, shoe):
    knee, foot, angle = j[name]
    s.limb(j["hip"], knee, width, color)
    s.limb(knee, foot, width * 0.85, color)
    s.limb(foot, point(foot, angle + 84, 4), width * 0.9, shoe)


def with_angles(joints, pose):
    for name in ("near", "far"):
        joints[name + "_angle"] = pose[name][1]
    return joints


def clangor(pose):
    """A walking church bell: silver, a red sash and tassel, two blue lamps for eyes under the rim of a cap, a ringer's
    mallet in its hand."""
    silver, shade, shine, red, red_dark = (196, 204, 218), (142, 152, 172), (236, 242, 250), (206, 48, 52), (146, 30, 42)
    blue, wood = (84, 176, 255), (128, 88, 62)
    s, j = body(6.0, pose, {"leg": 7.5, "arm": 9, "torso": 22, "shoulder": 5})
    with_angles(j, pose)
    hip, up = j["hip"], j["up"]
    hands(s, j, "far", shade, 4.6, red_dark, 6)
    legs(s, j, "leg2", (92, 100, 122), 5.4, red_dark)
    legs(s, j, "leg", (118, 128, 150), 5.4, red)
    s.shape(hip, up, [(-12.5, -3), (12.5, -3), (11, 2), (9.6, 12), (7.6, 20), (3, 25), (-3, 25), (-7.6, 20), (-9.6, 12), (-11, 2)], silver)
    s.shape(hip, up, [(-12.5, -3), (-6, -3), (-4, 12), (-3, 25), (-7.6, 20), (-9.6, 12), (-11, 2)], shade)
    s.shape(hip, up, [(5, 2), (7.4, 2), (5.8, 14), (4, 14)], shine)
    s.shape(hip, up, [(-13.4, -4.4), (13.4, -4.4), (13, -1.2), (-13, -1.2)], shade)
    s.shape(hip, up, [(-10.6, 4.4), (10.6, 4.4), (10.2, 8.2), (-10.2, 8.2)], red)                       # the sash
    s.limb(point(point(hip, up, 6), up - 90, -9), point(point(hip, up, -5), up - 90, -15), 3, red, 4)
    s.shape(hip, up, [(-1, 13.4), (9.2, 13.4), (8.2, 18.2), (-1, 18.2)], INK)                          # the slot it looks through
    for x in (2.2, 6.4):
        s.dot(point(point(hip, up, 15.8), up - 90, x), 2.9, blue)
    s.limb(point(hip, up, 24), point(hip, up, 28), 4, red_dark)
    s.dot(point(hip, up, 30), 6.4, red)
    hand, angle = hands(s, j, "near", silver, 5, red, 6.6)
    end = point(hand, angle + 28, 11)                                                                   # the mallet
    s.limb(point(hand, angle + 28, -4), end, 2, wood)
    s.limb(point(end, angle + 118, -5.6), point(end, angle + 118, 5.6), 7.4, shade)
    for side in (-6.4, 6.4):
        s.dot(point(end, angle + 118, side), 7.6, blue if side > 0 else red)
    return turned(s, pose)


def cockspur(pose):
    """A rooster for hire: red feathers, a black waistcoat, a fan of black tail plumes, a sabre and a brass flintlock."""
    red, red_dark, black, black_soft = (212, 50, 44), (150, 30, 36), (40, 36, 46), (74, 68, 84)
    beak, white, steel, brass = (244, 178, 62), (248, 246, 240), (206, 212, 224), (214, 164, 70)
    s, j = body(6.2, pose, {"leg": 10.5, "arm": 9, "torso": 15})
    with_angles(j, pose)
    hip, neck, up, lean = j["hip"], j["neck"], j["up"], j["lean"]
    for swing, long in ((62, 17), (84, 19), (106, 16)):                                                 # the tail
        tip = point(hip, up + swing, long)
        s.limb(point(hip, up, 2), tip, 4.6, black_soft if swing == 84 else black, 3)
        s.limb(tip, point(tip, up + swing + 60, 6), 3, red_dark, 1.6)
    hand, angle = hands(s, j, "far", red_dark, 4.6, red_dark, 5)
    s.limb(hand, point(hand, angle + 10, 8), 2.6, brass)                                                # the flintlock
    for name, color in (("leg2", (196, 132, 44)), ("leg", beak)):
        knee, foot, turn = j[name]
        s.limb(hip, knee, 7, red_dark if name == "leg2" else red, 4)
        s.limb(knee, foot, 2.8, color)
        for toe in (60, 96, -70):
            s.limb(foot, point(foot, turn + toe, 4.6), 1.8, color, 1.2)
    s.dot(point(hip, up, 5), 15, red, 17)
    s.shape(hip, up, [(-6.6, 0), (3, 0), (4.6, 13), (1, 17), (-5, 17), (-7, 9)], black)
    s.shape(hip, up, [(3, 1), (7.4, 3), (8, 11), (4, 16)], red)
    for button in (4, 8, 12):
        s.dot(point(point(hip, up, button), up - 90, 2), 1.7, brass)
    tilt = j["head_up"]
    skull = point(neck, tilt, 7)
    s.limb(point(neck, tilt, -2), skull, 8.6, red, 7.6)
    s.dot(skull, 9.6, red)
    for along, across, size in ((6.6, -2.4, 4.2), (8, 0.6, 5), (6.6, 3.4, 3.8)):                        # the comb
        s.dot(point(point(skull, tilt, along), tilt - 90, across), size, black)
    s.shape(skull, tilt, [(3.6, 2.4), (11, -0.4), (3.6, -2.4)], beak)
    s.dot(point(point(skull, tilt, -4.6), tilt - 90, 4), 4, red_dark, 5.4)
    s.dot(point(point(skull, tilt, 1.4), tilt - 90, 1.8), 3.4, white)
    s.dot(point(point(skull, tilt, 1.4), tilt - 90, 2.5), 1.6, INK)
    hand, angle = hands(s, j, "near", red, 5, red, 5.4)
    s.limb(point(hand, angle + 118, -3), point(hand, angle + 118, 3), 2, brass)
    middle = point(hand, angle + 28, 9)
    s.limb(hand, middle, 2.4, steel)
    s.limb(middle, point(middle, angle + 46, 9), 2.4, steel, 1)
    return turned(s, pose)


def loam(pose, baked=False):
    """A clay figure in a leaf cape with a sprout on its flowerpot head and two sickles. Baked by lightning it is a
    cracked, flesh-coloured hulk with a kiln in its belly, and the plant in the pot is all dark roots."""
    tan, tan_dark, green, green_dark = (206, 172, 124), (160, 126, 88), (98, 150, 74), (62, 104, 56)
    pot, steel, amber = (178, 116, 78), (212, 218, 224), (255, 204, 84)
    root, flesh, flesh_dark = (56, 40, 40), (222, 162, 130), (176, 116, 94)
    if baked:
        s, j = body(5.8, pose, {"leg": 9.5, "arm": 12.5, "torso": 19, "shoulder": 6})
        with_angles(j, pose)
        hip, neck, up = j["hip"], j["neck"], j["up"]
        hands(s, j, "far", flesh_dark, 8.4, flesh_dark, 12)
        legs(s, j, "leg2", flesh_dark, 8.4, flesh_dark)
        legs(s, j, "leg", flesh, 8.8, flesh)
        s.shape(hip, up, [(-8, -3), (8, -3), (11.6, 7), (14, 19), (8, 23), (-9, 23), (-13.6, 18), (-11, 6)], flesh)
        s.shape(hip, up, [(-8, -3), (-3, -3), (-6, 10), (-5, 23), (-9, 23), (-13.6, 18), (-11, 6)], flesh_dark)
        s.shape(hip, up, [(-9, -4), (9, -4), (9.6, -0.4), (-9.4, -0.4)], green_dark)                     # what is left of the cape
        door = point(point(hip, up, 7.6), up - 90, 4)                                                    # a kiln in its belly
        s.dot(door, 11.6, root)
        s.dot(door, 9, amber)
        for bar in (-2.4, 0, 2.4):
            s.limb(point(point(door, up, -4), up - 90, bar), point(point(door, up, 4), up - 90, bar), 0.9, root)
        for a, b, c in (((-3, 14), (0, 17), (-2, 21)), ((7, 15), (9, 18), (6.4, 21)), ((-9, 9), (-7, 12), (-9.4, 16))):
            corners = [point(point(hip, up, y), up - 90, x) for x, y in (a, b, c)]
            s.limb(corners[0], corners[1], 1.1, amber)
            s.limb(corners[1], corners[2], 1.1, amber)
        tilt = j["head_up"]
        skull = point(point(neck, tilt, 5), tilt - 90, 3)
        for side, long in ((-8, 15), (-4.6, 18), (-1, 9), (3, 8), (6.6, 10)):                            # roots spill over the rim
            rim = point(point(skull, tilt, 8), tilt - 90, side * 0.8)
            over = point(point(skull, tilt, 9.6), tilt - 90, side * 1.25)
            s.limb(rim, over, 4.6, root)
            s.limb(over, point(over, 8 if side < 0 else -4, long if side < 0 else long * 0.34), 4.2, root, 1.4)
        s.shape(skull, tilt, [(-5.6, -5), (5.6, -5), (8, 6), (-8, 6)], pot)
        s.shape(skull, tilt, [(-9.4, 5), (9.4, 5), (9.4, 8.6), (-9.4, 8.6)], flesh_dark)
        for x in (1, 5):
            s.dot(point(point(skull, tilt, 1), tilt - 90, x), 2.8, amber)
        s.shape(skull, tilt, [(-0.4, -3.4), (5, -3.4), (4.6, -1.8), (0.4, -1.8)], INK)
        hands(s, j, "near", flesh, 9.4, flesh, 13.4)
        return turned(s, pose)
    s, j = body(6.3, pose, {"leg": 11, "arm": 9, "torso": 15})
    with_angles(j, pose)
    hip, neck, up, lean = j["hip"], j["neck"], j["up"], j["lean"]

    def sickle(hand, angle):
        s.limb(point(hand, angle, -2), point(hand, angle, 4), 2.2, pot)
        previous = point(hand, angle, 4)
        for step in range(6):
            following = point(previous, angle + 74 - step * 36, 3.4)
            s.limb(previous, following, 2.6 - step * 0.3, steel)
            previous = following

    sickle(*hands(s, j, "far", tan_dark, 4.2, tan_dark, 5))
    legs(s, j, "leg2", tan_dark, 4.8, green_dark)
    for swing, color in ((36, green_dark), (16, green)):                                                # a cape of two leaves
        tip = point(neck, up + 180 + lean * 0.3 - swing, 21)
        middle = point(neck, up + 180 + lean * 0.3 - swing, 11)
        s.limb(neck, middle, 4, color, 9)
        s.limb(middle, tip, 9, color, 1.4)
    legs(s, j, "leg", tan, 5, green)
    s.limb(point(hip, up, 1), point(hip, up, 12), 10, tan, 12)
    s.shape(hip, up, [(-5.4, 0), (5.4, 0), (5.8, 4), (-5.8, 4)], green)
    tilt = j["head_up"]
    skull = point(neck, tilt, 5.6)
    s.shape(skull, tilt, [(-4.4, -5), (4.4, -5), (6.4, 4), (-6.4, 4)], pot)
    s.shape(skull, tilt, [(-7.4, 3.4), (7.4, 3.4), (7.4, 6.4), (-7.4, 6.4)], tan_dark)
    for x in (0.8, 4):
        s.dot(point(point(skull, tilt, 0), tilt - 90, x), 2.3, INK)
    stem = point(skull, tilt, 11)
    s.limb(point(skull, tilt, 6), stem, 1.8, green_dark)
    for side in (-58, 58):
        middle = point(stem, tilt + side, 4)
        s.limb(stem, middle, 2, green, 4.4)
        s.limb(middle, point(stem, tilt + side, 8), 4.4, green, 1)
    sickle(*hands(s, j, "near", tan, 4.4, tan, 5.2))
    return turned(s, pose)


def blip(pose, arms=2):
    """A blue blob on two stubby feet: a pear-shaped body with a teal belly, one eye on a stalk, a curled striped tail and
    pincers. In the poses with both arms up it lets the second pair out."""
    blue, blue_dark, teal, white, pink = (46, 146, 255), (28, 94, 194), (74, 226, 212), (250, 250, 246), (255, 132, 190)
    s, j = body(8.4, pose, {"leg": 4.6, "arm": 7.4, "torso": 10, "shoulder": 2})
    with_angles(j, pose)
    hip, up = j["hip"], j["up"]
    previous = point(hip, up + 120, 6)                                                                   # the tail
    for step in range(9):
        following = point(previous, up + 100 - step * 34, 3.4 - step * 0.16)
        s.limb(previous, following, 4.2 - step * 0.26, teal if step % 2 else blue_dark)
        previous = following

    def claw(name, color, lift=0.0, turn=0):
        shoulder, elbow, hand = j[name]
        base = point(shoulder, up, lift)
        elbow = point(base, pose[name][0] + turn, 7.4)
        hand = point(elbow, pose[name][1] + turn, 6)
        s.limb(base, elbow, 3.2, color)
        s.limb(elbow, hand, 2.8, color)
        for side in (-34, 0, 34):
            s.limb(hand, point(hand, pose[name][1] + turn + side, 4.4), 1.9, white if side else teal, 0.9)

    claw("far", blue_dark)
    if arms == 4:
        claw("far", blue_dark, -5, 34)
    legs(s, j, "leg2", blue_dark, 4.4, teal)
    legs(s, j, "leg", blue, 4.6, teal)
    s.dot(point(hip, up, 3), 18, blue, 17)
    s.dot(point(hip, up, 10), 13, blue, 13)
    s.dot(point(point(hip, up, 3.4), up - 90, 3), 10.4, teal, 11)
    for spot, across in ((12, -4), (7, -7), (2, -7.4)):
        s.dot(point(point(hip, up, spot), up - 90, across), 2.6, blue_dark)
    tilt = j["head_up"]
    top = point(point(hip, tilt, 21), tilt - 90, 1)
    s.limb(point(hip, tilt, 14), top, 3.4, blue)
    s.dot(top, 10.4, blue)
    s.dot(point(top, tilt - 90, 1.4), 7.8, white)
    s.dot(point(top, tilt - 90, 3), 4, pink)
    s.dot(point(top, tilt - 90, 3.6), 2, INK)
    s.shape(point(point(hip, up, 10), up - 90, 3), up, [(-1.6, 1), (4, 1), (3, -1.6), (-0.6, -1.6)], INK)
    claw("near", blue)
    if arms == 4:
        claw("near", blue, -5, -34)
    return turned(s, pose)


def write_strips(name, draw):
    folder = HERE / "strips" / name
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    for number, strip in enumerate(STRIPS):
        sprites = [draw(pose) for pose in POSES[number * 4:number * 4 + 4]]
        boxes = [sprite.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox() for sprite in sprites]
        height = max(box[3] - box[1] for box in boxes) + 20
        picture = Image.new("RGB", (sum(box[2] - box[0] + 24 for box in boxes) + 24, height), (0, 255, 0))
        left = 24
        for sprite, box in zip(sprites, boxes):
            part = sprite.crop(box)
            picture.paste(part, (left, height - 10 - part.height), part)
            left += part.width + 24
        picture.quantize(128, dither=Image.Dither.NONE).save(folder / f"{strip}.png")
    return folder


def pack(folder, *options):
    subprocess.run([sys.executable, str(ROOT / "tools/pack_sprites.py"), str(folder), "--pack",
                    str(ROOT / "mods/multiverse-pack"), *options], check=True, stdout=subprocess.DEVNULL)


# ---- Things the moves put into the match -------------------------------------------------------------------------

PALETTE = [(0, 0, 0), INK, (222, 176, 78), (250, 226, 150), (92, 100, 122), (62, 68, 86), (128, 122, 138), (176, 170, 182),
           (236, 104, 58), (255, 196, 88), (240, 226, 194), (176, 140, 96), (222, 160, 124), (92, 60, 50), (250, 250, 246)]
CLEAR, DARK, BRASS, SHINE, SLATE, SLATE_DARK, SOOT, SOOT_LIGHT, EMBER, GLOW, ROPE, TWINE, SKIN, BOOT, WHITE = range(15)


def cells(name, width, height, pictures):
    """Pictures below each other, one empty pixel to the right of and below each."""
    sheet = np.zeros((len(pictures) * (height + 1), width + 1), np.uint8)
    for index, picture in enumerate(pictures):
        sheet[index * (height + 1):index * (height + 1) + height, :width] = picture
    image = Image.fromarray(sheet, "P")
    flat = [channel for color in PALETTE for channel in color]
    image.putpalette(flat + [0] * (768 - len(flat)))
    image.save(OUT / f"{name}.bmp")


def outlined(cell):
    solid = cell != CLEAR
    near = np.zeros_like(solid)
    near[1:] |= solid[:-1]; near[:-1] |= solid[1:]; near[:, 1:] |= solid[:, :-1]; near[:, :-1] |= solid[:, 1:]
    cell[near & ~solid] = DARK
    return cell


def clouds(width, height, blobs):
    y, x = np.mgrid[0:height, 0:width]
    cell = np.zeros((height, width))
    for shade, shift in ((DARK, 1.6), (SLATE_DARK, 0), (SOOT, -2), (SOOT_LIGHT, -7)):
        for bx, by, r in blobs:
            size = r + shift
            if size > 0:
                cell[np.hypot(x - bx + (0 if shift > -2 else r * 0.16), y - by + (0 if shift > -2 else r * 0.2)) < size] = shade
    return cell


def effects():
    y, x = np.mgrid[0:39, 0:39]
    hooks = []
    for quarter in range(4):  # a sweep's hook: half a ring with a short handle and a brush of teeth
        turn = quarter * math.pi / 2
        u = (x - 19) * math.cos(turn) + (y - 19) * math.sin(turn)
        v = -(x - 19) * math.sin(turn) + (y - 19) * math.cos(turn)
        far, angle = np.hypot(u, v), np.arctan2(v, u)
        cell = np.zeros((39, 39))
        blade = (np.abs(far - 12.5) < 3.4 - np.abs(angle) * 0.8) & (np.abs(angle) < 2.3)
        cell[blade], cell[blade & (far > 13.4)] = BRASS, SHINE
        cell[(np.abs(u) < 11) & (np.abs(v - 0) < 1.7) & (u > -9)] = SLATE
        cell[(np.abs(u + 7) < 3.4) & (np.abs(v) < 4.2)] = EMBER
        hooks.append(outlined(cell))
    cells("fx-hook", 39, 39, hooks)
    cells("fx-puff", 79, 79, [
        clouds(79, 79, [(39, 56, 11), (30, 62, 8), (49, 63, 8), (40, 45, 7)]),
        clouds(79, 79, [(39, 44, 17), (22, 58, 12), (57, 58, 13), (30, 32, 11), (50, 34, 10)]),
        clouds(79, 79, [(39, 36, 15), (16, 54, 11), (63, 52, 12), (26, 20, 10), (55, 22, 10), (40, 60, 9)]),
        clouds(79, 79, [(14, 46, 6), (66, 44, 6), (24, 14, 6), (58, 14, 6), (40, 30, 7)])])
    drift = [(26, 54, 17), (52, 44, 21), (82, 40, 23), (110, 46, 20), (134, 56, 16), (68, 60, 16), (98, 61, 15)]
    cells("fx-cloud", 159, 79, [
        clouds(159, 79, [(bx + 4 * math.sin(i * 2.1 + k * 2.1), by + 3 * math.cos(i * 1.7 + k * 2.1), r)
                         for i, (bx, by, r) in enumerate(drift)]) for k in range(3)]
          + [clouds(159, 79, [(bx, by - 6, r * 0.45) for bx, by, r in drift])])

    y, x = np.mgrid[0:59, 0:59]

    def stove(glow, puff=0):
        cell = np.zeros((59, 59))
        for leg in (17, 39):
            cell[(np.abs(x - leg - (y - 50) * (0.25 if leg > 29 else -0.25)) < 2.4) & (y > 46) & (y < 57)] = SLATE_DARK
        cell[((x - 28) / 17) ** 2 + ((y - 35) / 15) ** 2 < 1] = SLATE
        cell[(((x - 28) / 17) ** 2 + ((y - 35) / 15) ** 2 < 1) & (x < 20)] = SLATE_DARK
        cell[(np.abs(y - 31) < 5) & (x > 38) & (x < 55)] = SLATE_DARK                       # the barrel
        cell[(np.abs(y - 31) < 6) & (x > 51) & (x < 56)] = BRASS
        cell[(np.abs(x - 18) < 4) & (y > 6) & (y < 24)] = SLATE_DARK                       # the chimney
        cell[(np.abs(x - 18) < 6) & (y > 4) & (y < 8)] = BRASS
        cell[np.hypot(x - 30, y - 37) < 7.4], cell[np.hypot(x - 30, y - 37) < 5.4] = BRASS, glow
        cell[(np.hypot(x - 30, y - 37) < 5.4) & (x % 4 == 0)] = DARK
        for turn in range(6):                                                              # a wind-up key
            cell[np.hypot(x - 9 - 3 * math.cos(turn), y - 36 - 4 * math.sin(turn)) < 1.6] = BRASS
        cell = outlined(cell)
        if puff:
            cell[(np.abs(y - 31) < (59 - x) * 1.4) & (x > 55)] = GLOW
        return cell

    broken = np.where(np.random.default_rng(3).random((59, 59)) < 0.9, stove(DARK), CLEAR)
    broken[:30] = CLEAR
    cells("fx-stove", 59, 59, [stove(EMBER), stove(GLOW), stove(WHITE, 1), broken])
    y, x = np.mgrid[0:19, 0:29]
    embers = []
    for phase in range(2):
        cell = np.zeros((19, 29))
        for part, color in ((1, EMBER), (0.68, GLOW), (0.36, WHITE)):
            cell[(np.hypot(x - 20, y - 9) < 7 * part) | ((np.abs(y - 9 - math.sin(phase * 3) * 1.5) < (x - 2 - phase * 3) * 0.32 * part) & (x < 20))] = color
        embers.append(cell)
    burst = np.zeros((19, 29))
    angle, far = np.arctan2(y - 9, x - 14), np.hypot(x - 14, y - 9)
    burst[far < 6 + 3 * np.cos(angle * 6)], burst[far < 4] = EMBER, GLOW
    cells("fx-ember", 29, 19, embers + [burst])

    def limb(width, height, thick, fist):
        pictures = []
        y, x = np.mgrid[0:height, 0:width]
        middle = height // 2
        for third in (1, 2, 3):
            end = width * third // 3
            cell = np.zeros((height, width))
            rope = (np.abs(y - middle) < thick) & (x < end - fist)
            cell[rope] = ROPE
            cell[rope & ((x + (y - middle)) % max(6, thick) < 2)] = TWINE
            knuckles = np.hypot((x - end + fist + 1) / 1.1, y - middle) < fist * 0.98
            cell[knuckles] = SKIN
            pictures.append((cell, end))
        return pictures

    for name, width, height, thick, fist in (("fx-rope", 199, 19, 4, 8.4), ("fx-rope-giant", 259, 39, 9, 18.4)):
        pictures = []
        for cell, end in limb(width, height, thick, fist):
            y, x = np.mgrid[0:height, 0:width]
            for finger in (-0.45, 0, 0.45):
                cell[(np.abs(y - height // 2 - finger * fist) < 0.8) & (x > end - fist * 0.9) & (cell == SKIN)] = TWINE
            pictures.append(outlined(cell))
        cells(name, width, height, pictures)
    boots = []
    for cell, end in limb(159, 19, 4, 8.4):
        y, x = np.mgrid[0:19, 0:159]
        cell[cell == SKIN] = CLEAR
        cell[(x > end - 19) & (x < end - 9) & (np.abs(y - 9) < 6)] = BOOT
        cell[(x > end - 10) & (x < end - 2) & (y > 0) & (y < 17)] = BOOT
        cell[(x > end - 19) & (x < end - 16) & (np.abs(y - 9) < 6)] = TWINE
        boots.append(outlined(cell))
    cells("fx-boot", 159, 19, boots)


def more_effects():
    """What the storm bell, the rooster, the clay gardener and the blob throw, swing and call down."""
    base = len(PALETTE)
    PALETTE.extend([(206, 48, 52), (196, 204, 218), (142, 152, 172), (84, 176, 255), (188, 228, 255), (255, 226, 92),
                    (255, 246, 190), (228, 96, 214), (150, 70, 220), (98, 150, 74), (62, 104, 56), (46, 146, 255),
                    (28, 94, 194), (74, 226, 212), (160, 126, 88), (206, 172, 124)])
    red, silver, silver_dark, blue, ice, yellow, cream, pink, violet, green, green_dark, azure, azure_dark, teal, earth, sand \
        = range(base, base + 16)

    def grid(width, height):
        y, x = np.mgrid[0:height, 0:width]
        return x, y, np.zeros((height, width))

    hammers = []
    for quarter in range(4):
        x, y, cell = grid(39, 39)
        turn = quarter * math.pi / 2 + 0.4
        u, v = (x - 19) * math.cos(turn) + (y - 19) * math.sin(turn), -(x - 19) * math.sin(turn) + (y - 19) * math.cos(turn)
        cell[(np.abs(v) < 1.7) & (u > -15) & (u < 6)] = BOOT
        cell[(np.abs(u - 8) < 5) & (np.abs(v) < 11)] = silver
        cell[(np.abs(u - 5) < 1.6) & (np.abs(v) < 11)] = silver_dark
        cell[(np.abs(u - 8) < 5.6) & (np.abs(v - 11) < 2.6)], cell[(np.abs(u - 8) < 5.6) & (np.abs(v + 11) < 2.6)] = blue, red
        hammers.append(outlined(cell))
    cells("fx-hammer", 39, 39, hammers)

    def bolt(width, height, seed, thick, colors, forks=2):
        """Jagged lightning from the top of the cell to its bottom middle."""
        random = np.random.default_rng(seed)
        x, y, cell = grid(width, height)
        steps = max(4, height // 22)

        def path(start, end, top, bottom, size):
            points = [(start + (end - start) * i / steps + (random.uniform(-1, 1) * width * 0.16 if 0 < i < steps else 0),
                       top + (bottom - top) * i / steps) for i in range(steps + 1)]
            far = np.full(cell.shape, 1e9)
            for (ax, ay), (bx, by) in zip(points, points[1:]):
                t = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / max(1e-6, (bx - ax) ** 2 + (by - ay) ** 2), 0, 1)
                far = np.minimum(far, np.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)))
            return far / size, points

        main, points = path(width / 2 + random.uniform(-0.2, 0.2) * width, width / 2, 0, height - 3, thick)
        far = main
        for _ in range(forks):
            sx, sy = points[random.integers(1, steps - 1)]
            fork, _ = path(sx, sx + random.choice([-1, 1]) * width * 0.36, sy, min(height - 6, sy + height * 0.3), thick * 0.55)
            far = np.minimum(far, fork)
        for limit, color in ((1.5, colors[0]), (1.0, colors[1]), (0.5, WHITE)):
            cell[far < limit] = color
        return cell

    def ground_flash(cell, colors, radius):
        height, width = cell.shape
        y, x = np.mgrid[0:height, 0:width]
        far = np.hypot((x - width / 2) / radius, (y - height + 5) / (radius * 0.28))
        for limit, color in ((1, colors[0]), (0.7, colors[1]), (0.4, WHITE)):
            cell[far < limit] = color
        return cell

    cold, warm = (blue, ice), (yellow, cream)
    cells("fx-lightning", 79, 219, [ground_flash(bolt(79, 219, 1, 5, cold), cold, 30), ground_flash(bolt(79, 219, 2, 6, cold), cold, 36),
                                    ground_flash(bolt(79, 219, 3, 3, cold), cold, 24), ground_flash(np.zeros((219, 79)), cold, 14)])

    def pillar(size, seed):
        x, y, cell = grid(119, 219)
        wave = np.sin(y * 0.17 + seed * 2) * 4 + np.sin(y * 0.43 + seed) * 2
        for part, color in ((1, yellow), (0.68, cream), (0.38, WHITE)):
            cell[np.abs(x - 59 + wave * part) < size * part] = color
        side = bolt(119, 219, seed + 20, 3, warm, 3)
        cell[(cell == 0) & (side != 0)] = side[(cell == 0) & (side != 0)]
        return ground_flash(cell, warm, 56)

    cells("fx-pillar", 119, 219, [pillar(12, 1), pillar(28, 2), pillar(20, 3), ground_flash(bolt(119, 219, 9, 2.4, warm), warm, 40)])

    def shock(width, height, phase, colors, spikes):
        """A wave that runs outwards along the ground."""
        x, y, cell = grid(width, height)
        far = np.abs(x - width / 2) / (width / 2)
        front = 0.3 + 0.22 * phase
        up = (height - 6) * np.clip(1 - np.abs(far - front) / 0.24, 0, 1) * (0.62 + 0.38 * np.abs(np.sin(x * spikes)))
        up = np.where(up > 0, up * (1 - 0.14 * phase), 0)
        above = height - 4 - y
        for part, color in ((1, colors[0]), (0.66, colors[1]), (0.34, colors[2])):
            cell[(above >= -1) & (up > 1) & (above < up * part)] = color
        return cell

    cells("fx-shock", 199, 59, [shock(199, 59, p, (blue, ice, WHITE), 0.42) for p in range(4)])
    cells("fx-splat", 119, 39, [shock(119, 39, p, (azure, teal, WHITE), 0.3) for p in range(4)])

    def crackle(seed, amount):
        random = np.random.default_rng(seed)
        x, y, cell = grid(79, 79)
        for _ in range(amount):
            angle, radius = random.uniform(0, 2 * math.pi), random.uniform(24, 32)
            px, py = 39 + math.cos(angle) * radius, 40 + math.sin(angle) * radius * 1.05
            for _ in range(5):
                angle += random.uniform(0.12, 0.26)
                radius = min(35, max(18, radius + random.uniform(-7, 7)))
                qx, qy = 39 + math.cos(angle) * radius, 40 + math.sin(angle) * radius * 1.05
                t = np.clip(((x - px) * (qx - px) + (y - py) * (qy - py)) / max(1, (qx - px) ** 2 + (qy - py) ** 2), 0, 1)
                far = np.hypot(x - px - t * (qx - px), y - py - t * (qy - py))
                cell[(far < 2.2) & (cell != WHITE)], cell[far < 0.9] = blue, WHITE
                px, py = qx, qy
        return cell

    cells("fx-aura", 79, 79, [crackle(seed, 6) for seed in (41, 42, 43)])
    cells("fx-spark", 79, 79, [crackle(seed, 9) for seed in (51, 52, 53)])

    def round_shot(outer, inner, long):
        pictures = []
        for phase in range(2):
            x, y, cell = grid(29, 19)
            for part, color in ((1, outer), (0.66, inner), (0.34, WHITE)):
                cell[((x - 18 + phase * 2) / long) ** 2 + ((y - 9) / 5.4) ** 2 < part ** 2] = color
            pictures.append(cell)
        x, y, cell = grid(29, 19)
        angle, far = np.arctan2(y - 9, x - 14), np.hypot(x - 14, y - 9)
        cell[far < 6.4 + 2.6 * np.cos(angle * 6)], cell[far < 4] = outer, inner
        return pictures + [cell]

    cells("fx-bullet", 29, 19, round_shot(EMBER, yellow, 9))
    cells("fx-plasma", 29, 19, round_shot(violet, pink, 10))

    def swirl(width, height, phase, colors):
        """Blades turning around the fighter: two crescents on a flat ellipse."""
        x, y, cell = grid(width, height)
        u, v = (x - width / 2) / (width / 2 - 2), (y - height / 2) / (height / 2 - 2)
        far, angle = np.hypot(u, v), np.arctan2(v, u)
        for half in (0, math.pi):
            along = (angle - phase * math.pi / 2 - half) % (2 * math.pi) / 2.3
            thick = 0.3 * np.clip(1 - along, 0, 1)
            for part, color in ((1, colors[0]), (0.6, colors[1]), (0.28, WHITE)):
                cell[(along < 1) & (far < 1) & (far > 1 - thick * part)] = color
        return cell

    cells("fx-swirl", 99, 59, [swirl(99, 59, phase, (red, silver)) for phase in range(4)])
    cells("fx-leaves", 99, 59, [swirl(99, 59, phase, (green, silver)) for phase in range(4)])
    arcs = []
    for part in (1, 0.45):
        x, y, cell = grid(79, 99)
        far, angle = np.hypot((x - 30) / 44, (y - 56) / 52), np.arctan2(y - 56, x - 30)
        along = (0.9 - angle) / 2.7
        for limit, color in ((0.24, red), (0.15, silver), (0.07, WHITE)):
            cell[(along > 0) & (along < part) & (far < 1) & (far > 1 - limit * np.sin(np.clip(along / part, 0, 1) * math.pi))] = color
        arcs.append(cell)
    cells("fx-arc", 79, 99, arcs)
    claws = []
    for phase in range(3):
        x, y, cell = grid(119, 59)
        for number in range(4):
            cx, cy = 74 + (number * 17 + phase * 11) % 34, 12 + (number * 13 + phase * 9) % 34
            for scratch in (-5, 0, 5):
                bend = (x - cx) * 0.55 + scratch + ((x - cx) ** 2) * 0.012
                close = (np.abs(x - cx) < 13) & (np.abs(y - cy - bend) < 1.7 * (1 - np.abs(x - cx) / 14))
                cell[close] = WHITE if scratch == 0 else teal
        claws.append(cell)
    cells("fx-claws", 119, 59, claws)
    balls = []
    for quarter in range(4):
        x, y, cell = grid(49, 49)
        turn = quarter * math.pi / 2
        far, angle = np.hypot(x - 24, y - 24), np.arctan2(y - 24, x - 24) - turn
        fur = 19 + 2.4 * np.abs(np.sin(angle * 7))
        cell[far < fur], cell[far < fur * 0.8] = azure_dark, azure
        spiral = np.abs((far / 19 * 2 * math.pi + angle) % (2 * math.pi) - math.pi)
        cell[(far < 16) & (spiral < 0.7)] = teal
        cell[(np.hypot(x - 24 - 9 * math.cos(turn), y - 24 - 9 * math.sin(turn)) < 4.4)] = WHITE
        balls.append(outlined(cell))
    cells("fx-ball", 49, 49, balls)
    grenades = []
    for quarter in range(4):
        x, y, cell = grid(19, 19)
        turn = quarter * math.pi / 2
        u, v = (x - 9) * math.cos(turn) + (y - 9) * math.sin(turn), -(x - 9) * math.sin(turn) + (y - 9) * math.cos(turn)
        cell[np.hypot(u / 5.6, v / 6.4) < 1], cell[(np.hypot(u / 5.6, v / 6.4) < 1) & (np.abs(v) < 1.6)] = SLATE_DARK, red
        cell[(np.abs(u) < 2.2) & (v < -5) & (v > -8.4)] = BRASS
        grenades.append(outlined(cell))
    cells("fx-grenade", 19, 19, grenades)
    booms = []
    for size, inner in ((20, 0.8), (33, 0.62), (36, 0.3), (30, 0)):
        x, y, cell = grid(99, 79)
        angle, far = np.arctan2(y - 42, x - 49), np.hypot(x - 49, y - 42)
        edge = size * (0.84 + 0.16 * np.cos(angle * 9 + size))
        cell[far < edge], cell[far < edge * 0.8] = red if inner else SOOT, EMBER if inner else SOOT_LIGHT
        cell[far < edge * inner], cell[far < edge * inner * 0.6] = yellow, WHITE
        if inner < 0.5:
            cell[far < edge * 0.55 * (1 - inner)] = CLEAR
        booms.append(cell)
    cells("fx-blast", 99, 79, booms)
    rings = []
    for phase in range(4):
        x, y, cell = grid(279, 99)
        far = np.hypot((x - 139) / 138, (y - 49) / 48)
        for behind, color in ((0, sand), (0.16, earth), (0.3, cream)):
            middle = 0.42 + phase * 0.17 - behind
            cell[np.abs(far - middle) < 0.045 - phase * 0.007] = color
        rings.append(cell)
    cells("fx-ring", 279, 99, rings)
    wires = []
    for third in (1, 2, 3):
        x, y, cell = grid(259, 19)
        end = 259 * third // 3
        cell[(np.abs(y - 9 - np.sin(x * 0.12) * (3 - third)) < 1.4) & (x < end - 8)] = green
        cell[(np.abs(y - 9) < (end - x) * 0.7) & (x > end - 9) & (x < end)] = silver
        wires.append(outlined(cell))
    cells("fx-wire", 259, 19, wires)


def sounds():
    rate, random = 22050, np.random.default_rng(31)

    def write(name, seconds, make):
        t = np.arange(int(rate * seconds)) / rate
        hiss = random.standard_normal(t.size)
        with wave.open(str(OUT / f"{name}.wav"), "wb") as file:
            file.setparams((1, 2, rate, 0, "NONE", ""))
            file.writeframes((np.clip(make(t, hiss), -1, 1) * 32767).astype("<i2").tobytes())

    def low(hiss, n):
        return np.convolve(hiss, np.ones(n) / n, "same") * math.sqrt(n)

    def tone(t, start, slope):
        return np.sin(2 * np.pi * (start * t + slope * t * t))

    write("fx-hit", 0.16, lambda t, h: tone(t, 150, -250) * 0.6 * np.exp(-t * 22) + low(h, 4) * 0.2 * np.exp(-t * 34))
    write("fx-throw", 0.24, lambda t, h: low(h, 6) * 0.22 * np.sin(np.pi * t / t[-1]) * (0.6 + 0.4 * tone(t, 22, 0)))
    write("fx-puff", 0.32, lambda t, h: low(h, 14) * 0.3 * np.exp(-t * 11))
    write("fx-shot", 0.18, lambda t, h: tone(t, 420, -900) * 0.35 * np.exp(-t * 18) + h * 0.12 * np.exp(-t * 40))
    write("fx-stretch", 0.26, lambda t, h: tone(t, 180, 700) * 0.28 * np.sin(np.pi * t / t[-1]) + low(h, 5) * 0.06)
    write("fx-roar", 0.6, lambda t, h: (tone(t, 82, -28) * 0.4 + low(h, 9) * 0.2) * np.sin(np.pi * t / t[-1])
          * (0.75 + 0.25 * tone(t, 31, 0)))
    write("fx-boom", 0.42, lambda t, h: tone(t, 96, -90) * 0.5 * np.exp(-t * 9) + low(h, 12) * 0.3 * np.exp(-t * 10))
    write("fx-thunder", 0.7, lambda t, h: h * 0.3 * np.exp(-t * 26) + low(h, 24) * 0.34 * np.exp(-t * 5)
          + tone(t, 62, -20) * 0.25 * np.exp(-t * 6))
    write("fx-zap", 0.2, lambda t, h: np.sign(tone(t, 130, 260)) * h * 0.16 * np.exp(-t * 14))
    write("fx-slash", 0.18, lambda t, h: (h - low(h, 5) * 0.4) * 0.18 * np.sin(np.pi * t / t[-1]) ** 2)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    pack(write_strips("shadow-vigilante", sootwick), "--fighter", "shadow-vigilante")
    pack(write_strips("rubber-pirate", hawser), "--fighter", "rubber-pirate")
    pack(write_strips("rubber-pirate-giant", lambda pose: hawser(pose, True)), "--fighter", "rubber-pirate", "--form", "giant")
    pack(write_strips("deckhand", deckhand), "--fighter", "deckhand")
    pack(write_strips("storm-god", clangor), "--fighter", "storm-god")
    pack(write_strips("chaos-merc", cockspur), "--fighter", "chaos-merc")
    pack(write_strips("titan-shifter", loam), "--fighter", "titan-shifter")
    pack(write_strips("titan-shifter-giant", lambda pose: loam(pose, True)), "--fighter", "titan-shifter", "--form", "giant")
    pack(write_strips("alien-experiment", lambda pose: blip(pose, 4 if pose is POSES[15] else 2)), "--fighter", "alien-experiment")
    effects()
    more_effects()
    sounds()
    print("wrote", ", ".join(sorted(path.name for path in OUT.iterdir())))

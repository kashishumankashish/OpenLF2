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


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    pack(write_strips("shadow-vigilante", sootwick), "--fighter", "shadow-vigilante")
    pack(write_strips("rubber-pirate", hawser), "--fighter", "rubber-pirate")
    pack(write_strips("rubber-pirate-giant", lambda pose: hawser(pose, True)), "--fighter", "rubber-pirate", "--form", "giant")
    pack(write_strips("deckhand", deckhand), "--fighter", "deckhand")
    effects()
    sounds()
    print("wrote", ", ".join(sorted(path.name for path in OUT.iterdir())))

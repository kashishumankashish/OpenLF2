#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 OpenLF2 contributors
"""What the moves of Hellfire Rider show: fire and burning chains. All of it is original and drawn by this file.
latecomers.py runs it with the rest; alone, it draws only these seven pictures:

    python3 tools/multiverse-pack/hellfire_effects.py

Sizes and numbers of cells are those of mods/multiverse-pack/fighters/hellfire-rider.lua; hit areas come from there and
from the size of a cell, so a picture can change here without a change to the fight.
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from newcomers import curve, save

FINE = 4  # shapes are worked out this many times as large, then cut to whole pixels without soft edges
# From the rim of a flame to its heart, the colours of his burning skull.
HEAT = ((0.05, (206, 74, 6)), (0.24, (240, 116, 8)), (0.44, (250, 160, 24)), (0.63, (254, 204, 62)), (0.84, (255, 240, 168)))
RIM, INK = (104, 34, 10), (18, 15, 20)
STEEL, SHADE, SHINE, GLOW = (134, 128, 136), (74, 68, 78), (232, 226, 216), (255, 150, 44)
SMOKE = ((0.05, (62, 50, 54)), (0.36, (84, 71, 74)), (0.68, (112, 98, 99)))


class Picture:
    """One cell. Everything is put on top of what is there already, each with a thin dark line around it."""

    def __init__(self, width, height, seed):
        self.width, self.height, self.luck = width, height, random.Random(seed)
        self.image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.cool()

    def cool(self):
        self.heat = np.zeros((self.height * FINE, self.width * FINE), np.float32)

    # ---- Fire: warm spots are collected first, then `burn` turns them into colours -------------------------------

    def warm(self, x, y, radius, strength=1.0):
        x, y, radius = x * FINE, y * FINE, max(radius * FINE, 0.5)
        left, right = max(0, int(x - radius)), min(self.heat.shape[1], int(x + radius) + 2)
        top, bottom = max(0, int(y - radius)), min(self.heat.shape[0], int(y + radius) + 2)
        if left >= right or top >= bottom:
            return
        rows, columns = np.ogrid[top:bottom, left:right]
        spot = strength * (1 - ((columns - x) ** 2 + (rows - y) ** 2) / radius ** 2)
        area = self.heat[top:bottom, left:right]
        np.maximum(area, spot, out=area)

    def tongue(self, x, y, tall, wide, lean=0.0, bend=0.0, strength=1.0, seat=False):
        """A flame that stands at x, y. lean: how far its tip is to the side; bend: how much it snakes on the way.
        seat: nothing of it hangs below y."""
        steps = max(6, int(tall * 1.5))
        for step in range(steps + 1):
            t = step / steps
            radius = wide / 2 * (1 - t) ** 0.75 * (0.8 + 0.55 * math.sin(math.pi * min(1, t * 1.7)) * (1 - t))
            self.warm(x + lean * t ** 1.5 + math.sin(t * math.pi * 1.7) * bend, min(y - tall * t, y + 1 - radius if seat else y), max(radius, 0.55),
                      strength * (1 - t * 0.62))

    def streak(self, points, wide, end=0.0, strength=1.0, fade=0.5):
        """Fire along a line, from its hot end to its thin one."""
        for number, (x, y) in enumerate(points):
            t = number / max(1, len(points) - 1)
            self.warm(x, y, max(0.55, (wide + (end - wide) * t) / 2), strength * (1 - fade * t))

    def spark(self, x, y, size=1.1, strength=0.8):
        self.warm(x, y, size, strength)

    def burn(self, rough=1.3, dim=0.0, ground=None, palette=HEAT, rim=RIM):
        """rough: how many pixels the edges waver; dim: 0.3 leaves out the hottest colours; ground: no fire below it."""
        height, width = self.heat.shape
        shift = []
        for _ in range(2):
            grid = np.array([[self.luck.random() for _ in range(self.width // 6 + 2)] for _ in range(self.height // 6 + 2)], np.float32)
            smooth = Image.fromarray(grid).resize((width, height), Image.Resampling.BICUBIC)
            shift.append((np.array(smooth) - 0.5) * 2 * rough * FINE)
        rows, columns = np.indices(self.heat.shape)
        heat = self.heat[np.clip((rows + shift[0]).astype(int), 0, height - 1), np.clip((columns + shift[1]).astype(int), 0, width - 1)]
        heat = heat.reshape(self.height, FINE, self.width, FINE).mean((1, 3)) * (1 - dim)
        if ground:
            heat *= np.clip((ground + 1 - np.arange(self.height)) / 3, 0, 1)[:, None]
        colors = np.zeros((self.height, self.width, 4), np.uint8)
        for least, color in palette:
            colors[heat > least] = color + (255,)
        self.put(Image.fromarray(colors, "RGBA"), rim)
        self.cool()

    # ---- Things with a shape -------------------------------------------------------------------------------------

    def put(self, layer, outline):
        mask = layer.getchannel("A").point(lambda value: 255 if value > 127 else 0)
        layer.putalpha(mask)
        if outline:
            padded = Image.new("L", (self.width + 2, self.height + 2), 0)
            padded.paste(mask, (1, 1))
            pixels = np.array(padded) > 0
            around = pixels.copy()                                # up, down, left and right only: a line of one pixel
            around[1:] |= pixels[:-1]; around[:-1] |= pixels[1:]
            around[:, 1:] |= pixels[:, :-1]; around[:, :-1] |= pixels[:, 1:]
            line = np.zeros((self.height, self.width, 4), np.uint8)
            line[around[1:-1, 1:-1]] = outline + (255,)
            self.image.alpha_composite(Image.fromarray(line, "RGBA"))
        self.image.alpha_composite(layer)

    def shapes(self, draw, outline=INK):
        """draw(polygon) gets a function polygon(points, color) that works in pixels of the cell."""
        layer = Image.new("RGBA", (self.width * FINE, self.height * FINE), (0, 0, 0, 0))
        pen = ImageDraw.Draw(layer)
        draw(lambda points, color: pen.polygon([(x * FINE, y * FINE) for x, y in points], fill=color))
        # Averaged in blocks with the colour weighted by what is there, so that edges do not turn grey.
        block = np.array(layer, np.float32).reshape(self.height, FINE, self.width, FINE, 4)
        there = block[..., 3:] / 255
        color = (block[..., :3] * there).sum((1, 3)) / np.maximum(there.sum((1, 3)), 1e-6)
        alpha = there.mean((1, 3)) * 255
        self.put(Image.fromarray(np.concatenate([color, alpha], 2).astype(np.uint8), "RGBA"), outline)

    def links(self, places, size=1.0, hot=0.0):
        """Chain links. places: (x, y, angle, flat side seen?); hot: how much they glow."""
        def mix(color, target=GLOW):
            return tuple(int(a + (b - a) * hot) for a, b in zip(color, target))

        for wanted in (False, True):                              # the links seen from their side lie behind the rings
            for x, y, angle, ring in places:
                if ring != wanted:
                    continue
                ux, uy = math.cos(angle), math.sin(angle)

                def oval(rx, ry, cx=0.0, cy=0.0, first=0.0, last=math.tau):
                    return [(x + ux * (cx + math.cos(a) * rx) - uy * (cy + math.sin(a) * ry),
                             y + uy * (cx + math.cos(a) * rx) + ux * (cy + math.sin(a) * ry))
                            for a in np.linspace(first, last, 25)]

                def link(polygon):
                    s = size
                    if ring:
                        polygon(oval(5.6 * s, 3.5 * s), mix(STEEL))
                        lower = 0.0 if ux >= 0 else math.pi       # light comes from above, whichever way it runs
                        polygon(oval(5.6 * s, 3.5 * s, first=lower, last=lower + math.pi), mix(SHADE))
                        polygon(oval(3.6 * s, 1.0 * s, cy=-2.6 * s if ux >= 0 else 2.6 * s), mix(SHINE, (255, 226, 150)))
                        polygon(oval(3.5 * s, 1.6 * s), INK)
                    else:
                        polygon(oval(4.6 * s, 1.5 * s), mix(STEEL))
                        polygon(oval(3.4 * s, 0.6 * s, cy=-0.5 * s if ux >= 0 else 0.5 * s), mix(SHINE, (255, 226, 150)))

                self.shapes(link)

    def chain(self, points, size=1.0, start=0.0, hot=0.0, stop=None):
        """Links along a line, `start` links in; whole pairs of links make the pattern start over."""
        path, pitch = Path(points), 7.2 * size
        places, number = [], math.floor(start) - 2
        while (at := (number - start + 0.5) * pitch) < path.long if stop is None else (at := (number - start + 0.5) * pitch) < stop:
            if at > 0:
                places.append((*path.at(at), number % 2 == 0))
            number += 1
        self.links(places, size, hot)
        return places


class Path:
    def __init__(self, points):
        self.points = [np.array(p, float) for p in points]
        self.steps = [0.0]
        for a, b in zip(self.points, self.points[1:]):
            self.steps.append(self.steps[-1] + float(np.hypot(*(b - a))))
        self.long = self.steps[-1]

    def at(self, distance):
        """x, y and the direction there."""
        distance = min(max(distance, 0), self.long)
        index = min(max(int(np.searchsorted(self.steps, distance)) - 1, 0), len(self.points) - 2)
        a, b = self.points[index], self.points[index + 1]
        x, y = a + (b - a) * (distance - self.steps[index]) / max(self.steps[index + 1] - self.steps[index], 1e-6)
        return float(x), float(y), math.atan2(b[1] - a[1], b[0] - a[0])


def hook(picture, x, y, angle, size=1.0):
    """The end of the whip: a barbed iron point."""
    def place(points):
        c, s = math.cos(angle), math.sin(angle)
        return [(x + (px * c - py * s) * size, y + (px * s + py * c) * size) for px, py in points]

    def draw(polygon):
        polygon(place([(-3, -2), (4, -3.4), (1, -9), (9, -5), (17, 0), (9, 5), (1, 9), (4, 3.4), (-3, 2)]), STEEL)
        polygon(place([(-3, 0), (17, 0), (9, 5), (1, 9), (4, 3.4), (-3, 2)]), SHADE)
        polygon(place([(5, -4.4), (9, -4), (15, -0.4), (5, -1.6)]), SHINE)
    picture.shapes(draw)


# ---- The seven pictures ------------------------------------------------------------------------------------------

def whip():
    """A burning chain with a barbed point, a third, two thirds and all of its length. It leaves his fist, which is at
    16, 14 in the cell."""
    pictures = []
    for third, (swing, waves) in enumerate(((11, 1.15), (8, 1.6), (4.5, 2.1)), 1):
        picture, end = Picture(379, 45, third), 376 * third / 3 - 21
        line = []
        for step in range(61):
            t = step / 60
            settle = min(1, t * 4)
            line.append((16 + (end - 16) * t, 14 + 11 * settle - math.sin(t * math.tau * waves) * swing * settle * (1 - 0.35 * t)))
        path = Path(line)
        at = 6
        while at < path.long:                                     # flames blown back towards him
            x, y, _ = path.at(at)
            tall = picture.luck.uniform(8, 17)
            picture.tongue(x, y + 3, tall, picture.luck.uniform(8, 12), -tall * 0.8, 1.2, seat=True)
            if picture.luck.random() < 0.3:
                picture.spark(x - tall, y - tall * 0.9)
            at += picture.luck.uniform(8, 13)
        picture.streak([path.at(path.long * k / 160)[:2] for k in range(161)], 9, 11, 0.8, 0)
        x, y, angle = path.at(path.long)
        picture.streak([(x + 10 - k * 1.2, y - math.sin(k * 0.11) * 7) for k in range(38)], 19, 1, 1.0, 0.75)
        picture.burn(1.2)
        picture.chain(line, 0.92, hot=0.12)
        hook(picture, x, y, angle * 0.5)
        pictures.append(picture.image)
    save("fx-links", pictures)


def ride():
    """A wave of fire he slides on: it piles up in front of him and streams back along the ground. The ground is at 73,
    he stands at 59; around his chest it stays open."""
    pictures = []
    for phase in range(3):
        picture, beat = Picture(119, 79, 40 + phase), phase / 3
        for number in range(8):                               # behind: tall and dark, running back
            x = 102 - (number + beat) * 11.5
            rise = 1 - abs(x - 59) / 60
            tall = 34 - 20 * max(0, rise) + 5 * math.sin(number * 2.1 + beat * math.tau)
            near = min(1, max(0, x - 7) / 26)
            picture.tongue(x, 73, tall * near, 17 * near, -13 * near, 1.6, 0.8)
        picture.burn(1.4, 0.28, 75)
        crest = [(92, 66), (103, 60), (105, 48), (98, 37 + 2 * math.sin(beat * math.tau)), (87, 31), (77, 34 + 3 * math.cos(beat * math.tau))]
        picture.streak(curve(crest, 14), 24, 1, 1.12, 0.55)       # the front curls over like a wave
        for number in range(3):
            turn = (number + beat) / 3
            picture.tongue(104 - turn * 13, 52 - turn * 14, 14, 9, -12, 1, 0.8)
        for number in range(10):
            x = 104 - (number + beat) * 10.4
            near = min(1, max(0, x - 5) / 26)
            picture.tongue(x, 73, (16 + 5 * math.sin(number * 1.7 + 1)) * near, 15 * near, -13 * near, 1, 0.7 + 0.35 * near)
        picture.streak([(104 - k, 70 + 3 * k / 98 + math.sin(k * 0.2 + beat * 6) * 0.8) for k in range(98)], 13, 1, 1.0, 0.5)
        for number in range(5):
            picture.spark(30 - number * 6 + phase * 2, 34 + (number * 17 + phase * 9) % 26, 1.2)
        picture.burn(1.2, ground=75)
        pictures.append(picture.image)
    save("fx-trolley", pictures)


def ground_fire(name, width, height, tall, spacing, seed):
    """Flames that stand on the ground, three cells that go round and one of them dying down."""
    luck = random.Random(seed)
    count = round((width - 16) / spacing)
    flames = [(8 + (width - 16) * (k + 0.5) / count + luck.uniform(-2, 2), luck.uniform(0.62, 1), luck.random()) for k in range(count)]
    pictures = []
    for phase in range(4):
        picture, low, ground = Picture(width, height, seed + phase), phase == 3, height - 4
        beat = 0.5 if low else phase / 3
        for number, (x, share, own) in enumerate(flames):         # the row behind
            if low:
                break
            wave = math.sin((beat + own + 0.4) * math.tau)
            edge = min(1, 0.55 + min(x, width - x) / 40)
            high = tall * share * edge * (0.88 + 0.12 * wave)
            picture.tongue(x + spacing * (0.45 if x < width / 2 else -0.45), ground - 1, high, spacing * 1.25, 4 * wave, 1.6, 0.85)
        picture.burn(1.3, 0.3, ground)
        for number, (x, share, own) in enumerate(flames):
            wave = math.sin((beat + own) * math.tau)
            edge = min(1, 0.5 + min(x, width - x) / 44)
            high = tall * (1.35 - share) * edge * (0.84 + 0.2 * wave) * (0.5 if low else 1)
            picture.tongue(x, ground, high, spacing * (0.5 if low else 1.05), 5 * math.cos((beat + own) * math.tau), 1.4, 0.82 + 0.26 * own)
            if number % 3 == 0:
                rise = (beat + own) % 1
                picture.spark(x + 4 * wave, ground - tall * (0.55 + 0.4 * rise), 1.6 - rise * 0.6)
        if not low:
            picture.streak([(7 + k, ground - 1.5 + math.sin(k * 0.5) * 0.4) for k in range(width - 14)], 4, 4, 0.7, 0)
        picture.burn(1.1, ground=ground + 1)
        pictures.append(picture.image)
    save(name, pictures)


def whirl():
    """A burning chain swung round overhead. His hand is at 63, 63, the top of his head at 52; the chain runs from the
    hand to the ring it draws in the air, and its own fire closes the ring behind it."""
    pictures = []
    for phase in range(4):
        picture, lead = Picture(159, 99, 70 + phase), phase * math.tau / 4 + 0.5

        def ring(angle, out=1.0):
            return 79 + math.cos(angle) * 64 * out, 30 + math.sin(angle) * 17 * out

        tail = [ring(lead - k * math.tau * 0.8 / 150) for k in range(151)]
        picture.streak(tail, 15, 3, 1.1, 0.7)
        for k in range(4, 118, 9):
            x, y = tail[k]
            back = lead - k * math.tau * 0.8 / 150 - math.pi / 2  # flames point back along the ring
            tall = 15 * (1 - k / 170)
            picture.tongue(x, y + 2, tall, 10, math.cos(back) * 11, 1, 0.9, True)
        picture.burn(1.2)
        arc = [ring(lead - 3.7 * (1 - k / 40), min(1, 0.22 + k / 24)) for k in range(41)]
        reins = curve([(63, 63), ((62 + arc[0][0]) / 2 - 3, 48), arc[0]], 10)
        picture.chain(reins + arc[1:], 0.8, hot=0.1)
        x, y = arc[-1]
        tip = math.atan2(math.cos(lead) * 17, -math.sin(lead) * 64)
        hook(picture, x, y, tip, 0.72)
        pictures.append(picture.image)
    save("fx-lasso", pictures)


def bonds():
    """Chains that wind around the enemy and hold him to the ground. He stands at 39 with his feet at 96 and is about 78
    high; there are gaps so that he can be seen."""
    pictures = []
    for phase in range(3):
        picture, slide = Picture(79, 99, 90 + phase), phase * 2 / 3
        for side in (-1, 1):
            for number in range(4):
                wave = math.sin((phase / 3 + number * 0.37) * math.tau)
                picture.tongue(39 + side * (31 - number * 9), 96, 20 - number * 3.4 + 4 * wave, 11, -side * 3 + 2 * wave, 1.2, 1.05)
        picture.streak([(9 + k, 94) for k in range(61)], 4, 4, 0.8, 0)
        for x, y in ((14, 38), (64, 47), (15, 60), (63, 68), (39, 48)):
            wave = math.sin((phase / 3 + x * 0.13) * math.tau)
            picture.tongue(x, y + 3, 14 + 3 * wave, 9, 2 * wave, 1, 0.95, True)
        picture.spark(10 + phase * 2, 26 - phase * 5); picture.spark(68 - phase, 30 - phase * 6)
        picture.burn(1.1, ground=96)
        for side in (-1, 1):                                      # from the ground up to him
            picture.chain(curve([(39 + side * 35, 95), (39 + side * 30, 82), (39 + side * 21, 71)], 10), 0.8, slide, 0.1)
        for high, tilt in ((38, 5), (53, -5), (68, 4)):           # the near half of each turn around him
            line = [(39 - math.cos(a) * 25, high + math.sin(a) * 7 - math.cos(a) * tilt) for a in np.linspace(-0.25, math.pi + 0.25, 30)]
            picture.chain(line, 0.86, slide if tilt > 0 else -slide, 0.16)
        pictures.append(picture.image)
    save("fx-pot", pictures)


def explosion():
    """The chains burst in a ball of fire. Its ground is at 116, the middle of the enemy at 69, 72."""
    pictures, luck = [], random.Random(5)
    broken = [(k * math.tau / 9 + luck.uniform(-0.2, 0.2), luck.uniform(0.85, 1.1), luck.uniform(0, 3), k % 2 == 0) for k in range(9)]
    billows = [(k * math.tau / 8 + luck.uniform(-0.2, 0.2), luck.uniform(0.8, 1.05)) for k in range(8)]
    for phase in range(4):
        picture, far = Picture(139, 119, 110 + phase), (26, 42, 50, 46)[phase]
        x, y = 69, (74, 70, 64, 56)[phase]
        if phase == 3:                                            # smoke with the last fire in it
            for number in range(13):
                a, out = number * 2.4, math.sqrt((number + 0.6) / 13)
                picture.warm(x + math.cos(a) * far * out, y + math.sin(a) * far * out * 0.78, luck.uniform(13, 17) * (1.2 - 0.4 * out))
            picture.burn(2.2, palette=SMOKE, rim=INK)
            for a, s in billows:
                picture.tongue(x + math.cos(a + 0.4) * far * 0.8, y + 12 + math.sin(a + 0.4) * far * 0.6, 12, 7, 2, 1, 0.75)
            for k in range(9):
                picture.spark(x + math.cos(k * 2.4) * (18 + k * 5), y + 4 + math.sin(k * 2.4) * (12 + k * 4.4), 1.4)
            picture.burn(1.2, 0.1)
        else:
            for a, s in billows:                                  # outer fire
                for reach in np.linspace(0.3, 1, 7):
                    picture.warm(x + math.cos(a) * far * s * reach * 0.8, y + math.sin(a) * far * s * reach * 0.68, far * 0.36 * (1.1 - reach * 0.35), 0.95 - reach * 0.35)
                tip = far * s * 1.28
                line = [(x + math.cos(a + 0.35 * t) * tip * t, y + math.sin(a + 0.35 * t) * min(tip * t, 46)) for t in np.linspace(0.4, 1, 24)]
                picture.streak(line, far * 0.42, 1, 0.8, 0.5)
            for k in range(9):                                    # it also runs out along the ground
                side = (k - 4) / 4
                picture.tongue(69 + side * far * 1.15, 116, (15 + 14 * (1 - abs(side))) * (0.8 + phase * 0.2), 15, side * 9, 1, 0.9)
            if phase < 2:
                picture.burn(1.8, 0.12 * phase, 116)
            core = far * (0.86, 0.6, 0.34)[phase]
            for a, s in billows:                                  # the white-hot middle, which breaks up
                picture.warm(x + math.cos(a + 0.4) * core * 0.72, y + math.sin(a + 0.4) * core * 0.62, core * 0.5 * s, (1.05, 0.86, 0.78)[phase])
                picture.streak([(x + math.cos(a + 0.4 + t * 0.5) * core * (0.5 + t), y + math.sin(a + 0.4 + t * 0.5) * core * (0.45 + t * 0.85)) for t in np.linspace(0, 1, 16)], core * 0.4, 1, 0.9 if phase < 2 else 0.8, 0.5)
            picture.warm(x, y, core * 0.95, (1.35, 1.15, 0.8)[phase])
            picture.burn(1.8, ground=116, rim=RIM if phase == 2 else None)
        for a, s, turn, ring in broken:                           # what is left of the chain
            away = (30, 48, 60, 64)[phase] * s
            lx, ly = x + math.cos(a) * away, (74, 68, 66, 78)[phase] + math.sin(a) * away * 0.74
            if 6 < lx < 133 and 6 < ly < 112:
                picture.links([(lx, ly, turn + phase * 1.1, ring)], 1.0, 0.3 if phase < 2 else 0.1)
        pictures.append(picture.image)
    save("fx-boilover", pictures)


def effects():
    whip()
    ride()
    ground_fire("fx-grease", 79, 39, 32, 13, 11)
    ground_fire("fx-burner", 219, 45, 39, 15, 23)
    whirl()
    bonds()
    explosion()


if __name__ == "__main__":
    effects()

# SPDX-License-Identifier: MIT
# Copyright (c) 2026 OpenLF2 contributors
"""Poses for the 70-cell sheet (mods/multiverse-pack/lib/full.lua), drawn for Ghost Rider. Used by latecomers.py. The
angles mean what they do for POSES in make_placeholders.py. The strips are also the pose guides for new art, see
raw_sprites/hellfire-rider/README.md."""
import math
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from make_placeholders import HERE, INK


def pose(lean, near, far, leg, leg2, **more):
    return dict(lean=lean, near=near, far=far, leg=leg, leg2=leg2, **more)


# file name of the strip: its poses. "cells_4-7" fills the cells 4 to 7.
STRIPS = {
    "cells_0-3": [                                                                  # idle: breathing
        pose(3, (16, 40), (34, 64), (10, -4), (-12, -16)),
        pose(5, (20, 48), (38, 72), (13, -7), (-10, -20)),
        pose(7, (24, 56), (42, 80), (17, -11), (-8, -25)),
        pose(5, (19, 50), (37, 74), (14, -8), (-10, -21)),
    ],
    "cells_4-7": [                                                                  # walk: half a stride
        pose(7, (-34, 0), (42, 80), (32, 12), (-26, -40)),
        pose(6, (-12, 22), (22, 56), (12, 2), (-4, -48)),
        pose(6, (14, 48), (-4, 28), (-8, -20), (22, -26)),
        pose(7, (38, 76), (-32, 0), (-26, -40), (32, 12)),
    ],
    "cells_8-13": [
        pose(0, (62, 168), (80, 172), (24, -8), (-22, -30)),                        # guard
        pose(-20, (112, 70), (-64, -20), (22, 0), (-16, -34), head=-12),            # guard broken
        pose(26, (-60, 16), (62, 122), (64, -2), (-40, -86)),                       # run: three
        pose(24, (4, 74), (10, 84), (18, -52), (4, -30)),
        pose(26, (62, 122), (-60, 16), (-40, -86), (64, -2)),
        pose(-16, (50, 96), (-46, -10), (48, 26), (12, -50)),                       # brake
    ],
    "cells_14-19": [
        pose(34, (12, 30), (30, 50), (78, -36), (18, -76)),                         # crouch
        pose(58, (60, 10), (70, 20), (110, -30), (90, -50), turn=30),               # roll: three
        pose(62, (70, 14), (80, 24), (118, -24), (104, -40), turn=150),
        pose(58, (62, 12), (72, 22), (112, -28), (92, -48), turn=265),
        pose(-3, (160, 184), (-160, -184), (18, 2), (-20, -28)),                    # carrying a heavy thing: two
        pose(-3, (158, 182), (-162, -186), (-18, -30), (22, 4)),
    ],
    "cells_20-24": [
        pose(22, (-40, -10), (-20, 10), (66, -30), (28, -62)),                      # about to jump
        pose(4, (150, 172), (-60, -30), (34, -20), (-6, -50)),                      # up
        pose(10, (100, 130), (-104, -70), (62, -26), (22, -46)),                    # down
        pose(48, (-60, -40), (96, 92), (-14, -50), (-44, -76)),                     # dash jump: two
        pose(-14, (80, 110), (-80, -40), (64, 10), (30, -40)),
    ],
    "cells_25-29": [
        pose(8, (40, 90), (-60, -10), (82, -30), (20, -70)),                        # kick in the air: two
        pose(-26, (-50, -10), (60, 110), (98, 98), (60, -40)),
        pose(8, (70, 168), (86, 172), (62, -30), (24, -56)),                        # guard in the air
        pose(54, (18, 24), (-30, -10), (70, -30), (14, -66)),                       # picking up
        pose(-12, (76, 172), (24, 50), (14, -2), (-16, -18), head=-20),             # drinking
    ],
    "cells_30-33": [
        pose(-4, (-46, 66), (56, 110), (16, -8), (-20, -28)),                       # one fist back, out
        pose(18, (88, 90), (-50, 20), (36, 0), (-30, -36)),
        pose(4, (50, 110), (-50, 60), (20, -10), (-22, -28)),                       # the other one back, out
        pose(22, (-54, 10), (92, 92), (-24, -40), (38, 4)),
    ],
    "cells_34-39": [
        pose(-4, (40, 100), (-30, 30), (84, -34), (-6, -12)),                       # knee up, kick, foot down
        pose(-24, (-50, -10), (60, 110), (98, 100), (2, -4)),
        pose(6, (-20, 30), (50, 90), (44, 8), (-22, -34)),
        pose(36, (-60, 10), (70, 110), (50, -20), (-40, -80)),                      # running strike: two
        pose(44, (92, 94), (-70, -40), (20, -40), (-46, -70)),
        pose(26, (62, 58), (-40, 10), (40, 0), (-32, -40)),                         # weapon swung down
    ],
    "cells_40-44": [
        pose(-14, (-104, -130), (60, 100), (12, -12), (-26, -30)),                  # Sausage Lash: back, out
        pose(26, (90, 86), (-60, -30), (46, 2), (-34, -42)),
        pose(30, (40, 80), (30, 70), (70, -36), (10, -70)),                         # Flaming Trolley: hop on, ride (two)
        pose(38, (72, 88), (80, 94), (84, -20), (54, -56)),
        pose(32, (76, 92), (84, 98), (78, -28), (46, -64)),
    ],
    "cells_45-50": [
        pose(-12, (168, 196), (150, 178), (18, -4), (-22, -30)),                    # Grease Fire: up, poured out
        pose(34, (62, 74), (72, 84), (46, -4), (-30, -42)),
        pose(-4, (170, 150), (50, 100), (24, 2), (-24, -30)),                       # Lasso Special: one turn overhead
        pose(4, (176, 190), (54, 104), (24, 0), (-22, -30)),
        pose(6, (184, 226), (50, 96), (26, 2), (-22, -32)),
        pose(-2, (176, 184), (44, 92), (22, 0), (-24, -30)),
    ],
    "cells_51-55": [
        pose(-10, (124, 116), (-110, -96), (24, 4), (-24, -24)),                    # Pressure Cooker: arms wide, clapped
        pose(20, (88, 96), (80, 88), (38, 0), (-28, -38)),
        pose(8, (66, 88), (58, 80), (22, 0), (-22, -30)),                           # holding someone, hitting him
        pose(4, (70, 92), (-40, 70), (86, -20), (-8, -14)),
        pose(-8, (-24, -40), (20, -10), (12, -16), (-6, -30), head=-10),            # being held
    ],
    "cells_56-59": [
        pose(-12, (46, 40), (-30, -10), (18, 0), (-12, -26), head=-10),             # hurt, hurt more
        pose(-24, (76, 40), (-56, -20), (28, 6), (-12, -34), head=-18),
        pose(26, (-44, -60), (30, 40), (30, 0), (-14, -40), head=16),               # hurt from behind
        pose(18, (12, 2), (-6, -14), (20, -14), (-14, -30), head=24),               # dizzy
    ],
    "cells_60-65": [
        pose(-26, (96, 80), (-84, -60), (56, 20), (20, -20), head=-14, turn=-24),   # onto his back: four
        pose(-10, (130, 110), (-120, -100), (34, 8), (6, -22), head=-14, turn=-66),
        pose(-6, (150, 140), (-140, -130), (44, 0), (20, -30), head=-8, turn=-112),
        pose(4, (110, 60), (-70, -40), (64, -10), (40, -30), turn=-84),
        pose(14, (150, 160), (-140, -150), (8, -20), (-20, -50), head=10, turn=42), # onto his face: two
        pose(6, (166, 176), (150, 160), (0, -22), (-14, -34), head=8, turn=80),
    ],
    "cells_66-69": [
        pose(0, (16, 8), (-18, -8), (6, 2), (-6, -2), turn=-90),                    # on his back
        pose(0, (164, 172), (20, 10), (4, -6), (-8, -14), turn=90),                 # on his face
        pose(-6, (110, 170), (-60, -100), (28, -8), (-20, -34), over="ice"),
        pose(-10, (130, 176), (-120, -160), (40, -10), (-20, -50), over="fire"),
    ],
}


def tinted(picture, color, share):
    pixels = np.asarray(picture).astype(np.float32).copy()
    pixels[..., :3] = pixels[..., :3] * (1 - share) + np.array(color, np.float32) * share
    return Image.fromarray(np.round(pixels).astype(np.uint8), "RGBA")


def edged(picture):
    outline = Image.new("RGBA", picture.size, INK + (255,))
    outline.putalpha(picture.getchannel("A").filter(ImageFilter.MaxFilter(7)))
    outline.alpha_composite(picture)
    return outline


def frozen(sprite):
    """In a block of ice."""
    left, top, right, bottom = sprite.getchannel("A").getbbox()
    corners = [(left - 4, bottom), (left - 16, top + 70), (left + 2, top + 12), (left + 50, top - 12), (right - 40, top - 4),
               (right + 8, top + 36), (right + 14, bottom - 60), (right + 2, bottom)]
    block = Image.new("RGBA", sprite.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(block)
    draw.polygon(corners, fill=(150, 214, 246, 255))
    draw.polygon([corners[1], corners[2], corners[3], (left + 26, bottom - 40)], fill=(206, 240, 255, 255))
    block = edged(block)
    block.alpha_composite(tinted(sprite, (120, 200, 246), 0.55))
    draw = ImageDraw.Draw(block)
    for x, y, length in ((left + 14, top + 46, 44), (left + 30, top + 40, 26), (right - 20, bottom - 70, 34)):
        draw.line([(x, y), (x + length * 0.5, y - length)], fill=(244, 252, 255, 255), width=5)
    return block


def burning(sprite):
    """Flames behind him and over his feet."""
    left, top, right, bottom = sprite.getchannel("A").getbbox()
    picture = Image.new("RGBA", sprite.size, (0, 0, 0, 0))

    def tongues(count, low, tall, colors):
        draw = ImageDraw.Draw(picture)
        for scale, color in colors:
            for index in range(count):
                x = left - 6 + (right - left + 12) * (index + 0.5) / count
                wide = (right - left) / count * 0.95 * scale
                high = tall * (0.72 + 0.28 * math.cos(index * 2.4)) * scale
                draw.polygon([(x - wide, low), (x - wide * 0.8, low - high * 0.4), (x - wide * 0.1, low - high),
                              (x + wide * 0.25, low - high * 0.55), (x + wide * 0.7, low - high * 0.74), (x + wide, low)], fill=color)

    tongues(5, bottom, bottom - top + 14, ((1, (226, 74, 30, 255)), (0.74, (250, 150, 44, 255))))
    picture = edged(picture)
    picture.alpha_composite(tinted(sprite, (246, 120, 36), 0.35))
    tongues(6, bottom, 62, ((1, (250, 150, 44, 255)), (0.6, (255, 224, 110, 255))))
    return picture


def write_strips(name, draw, strips=None):
    """strips: other poses than STRIPS for some of its files, or files of its own."""
    folder = HERE / "strips" / name
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    for strip, poses in {**STRIPS, **(strips or {})}.items():
        sprites = []
        for one in poses:
            sprite = draw(one)
            over = {"ice": frozen, "fire": burning}.get(one.get("over"))
            sprite = over(sprite) if over else sprite
            sprites.append(sprite.crop(sprite.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()))
        picture = Image.new("RGB", (sum(s.width + 24 for s in sprites) + 24, max(s.height for s in sprites) + 20), (0, 255, 0))
        left = 24
        for sprite in sprites:
            picture.paste(sprite, (left, picture.height - 10 - sprite.height), sprite)
            left += sprite.width + 24
        picture.quantize(128, dither=Image.Dither.NONE).save(folder / f"{strip}.png")
    return folder

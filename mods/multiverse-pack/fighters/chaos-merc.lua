-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Chaos Merc, a rooster who fights for whoever pays in corn. Heals fast, never stands still.
return {
    name = "Chaos Merc",
    size = "standard",
    haste = 1.35,
    speed = {walk = 5.4, run = 11.5, jump = 17, dash = 11, dash_far = 17},
    regen = {per_second = 18, delay = 1},
    moves = {
        {keys = "Fa", kind = "burst", name = "Dual Pistols", mp = 18, shots = 3, between = 3, spread = 0.4,
            shot = {damage = 13, speed = 19, push = 2, fall = 15, sprite = {file = "fx-bullet", w = 29, h = 19, rows = 3}}},
        {keys = "Fj", kind = "rush", name = "Blade Cyclone", mp = 45, speed = 13, beats = 10, grind = 0.35, damage = 12, push = 4,
            every = 7, reach = 44, back = 40, cells = {"punch", "kick", "cast", "dash"}, effect = 1, sound = "fx-slash",
            finish = {damage = 28, push = 10, lift = -7}, trail = {file = "fx-swirl", w = 99, h = 59, rows = 4}},
        {keys = "Da", kind = "teleport", name = "Teleport Belt", mp = 30, range = 700, hidden = 6, gap = 44},
        {keys = "Ua", kind = "leap", name = "Rising Slash", mp = 40, up = 15, forward = 3.5, cells = {"crouch", "rise", "jump", "crouch"},
            sound = "fx-slash", recover = 4, rising = {damage = 50, push = 4, lift = -16, reach = 44, height = 82, effect = 1},
            trail = {file = "fx-arc", w = 79, h = 99, rows = 2}},
        {keys = "ja", kind = "lob", name = "Grenade Toss", mp = 75, count = 3, near = 4, far = 13, up = 9, fuse = 26, between = 8,
            sprite = {file = "fx-grenade", w = 19, h = 19, rows = 4},
            blast = {damage = 34, push = 8, lift = -9, depth = 26, sprite = {file = "fx-blast", w = 99, h = 79, rows = 4}}},
    },
}

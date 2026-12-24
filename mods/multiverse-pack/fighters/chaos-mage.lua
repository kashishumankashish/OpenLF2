-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Chaos Mage, a tailor who works by moonlight. Everyone hangs by a thread, and she holds the scissors. Tears easily herself.
return {
    name = "Chaos Mage",
    size = "standard",
    hp = 370,
    power = 0.85,
    guard = 22,
    float = 6,
    speed = {walk = 5.6, run = 11.4, jump = 17.4, dash = 10.5, dash_far = 18},
    moves = {
        {keys = "Fa", kind = "burst", name = "Homing Needles", mp = 30, shots = 3, between = 2, spread = 3, height = 38, sound = "fx-throw",
            shot = {damage = 18, speed = 17, push = 3, fall = 18, home = 0.45, effect = 1, sprite = {file = "fx-needle", w = 49, h = 25, rows = 3}}},
        {keys = "Fj", kind = "rush", name = "Silk Slip", mp = 20, speed = 21, beats = 6, windup = 0, recover = 1, dodge = true,
            cells = {"dash"}, trail = {file = "fx-silk", w = 119, h = 79, rows = 2}, trail_y = -32},
        {keys = "Da", kind = "grip", name = "Puppet Drop", mp = 60, seconds = 0.8, lift = 95, range = 250, depth = 60, recover = 14,
            release = "power", sound = "fx-stretch", sprite = {file = "fx-strings", w = 79, h = 139, rows = 3},
            blow = {damage = 72, push = 5, lift = -7, guard = 100, depth = 26, width = 90, sound = "fx-boom",
                sprite = {file = "fx-dust", w = 119, h = 49, rows = 4}}},
        {keys = "Ua", kind = "hazard", name = "Pincushion", mp = 65, seconds = 4, every = 24, damage = 14, push = 2, lift = -10, fall = 70,
            ahead = 100, depth = 36, effect = 1, sound = "fx-slash", hit_sound = "fx-slash",
            sprite = {file = "fx-pincushion", w = 179, h = 69, rows = 4}},
        {keys = "ja", kind = "blast", name = "Unravel", mp = 200, windup = 9, recover = 14, damage = 120, push = 20, lift = -12, guard = 100,
            depth = 70, hot = 3, wait = 3, sound = "fx-thunder", sprite = {file = "fx-unravel", w = 279, h = 149, rows = 4}},
    },
}

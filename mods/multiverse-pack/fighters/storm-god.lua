-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Clangor, a silver bell that came down from its tower in a thunderstorm. Tough and heavy-handed.
return {
    name = "Clangor",
    size = "standard",
    hp = 650,
    power = 1.35,
    guard = 45,
    speed = {walk = 4.8, run = 9.5, jump = 16, dash = 10, dash_far = 15},
    moves = {
        {keys = "Fa", kind = "boomerang", name = "Hammer Throw", mp = 40, damage = 38, push = 6, range = 270, speed = 17,
            sprite = {file = "fx-hammer", w = 39, h = 39, rows = 4}},
        {keys = "Fj", kind = "rush", name = "Hammer Flight", mp = 50, speed = 17, beats = 9, fly = 14, resist = 50,
            damage = 42, push = 13, lift = -6, fall = 70, every = 14, reach = 46, cells = {"dash"}, sound = "fx-zap",
            finish = {damage = 40, push = 12, lift = -8}, trail = {file = "fx-spark", w = 79, h = 79, rows = 3}},
        {keys = "Da", kind = "leap", name = "Sky Crash", mp = 70, up = 21, forward = 5, pull = 1.6, aim = 240, resist = 60,
            falling = {damage = 30, push = 2, lift = -6},
            shock = {damage = 55, push = 12, lift = -9, depth = 34, sound = "fx-thunder",
                sprite = {file = "fx-shock", w = 199, h = 59, rows = 4}}},
        {keys = "Ua", kind = "strikes", name = "Sky Lightning", mp = 80, range = 340, limit = 3, damage = 45, push = 5,
            lift = -9, width = 50, hot = 2, sound = "fx-thunder", sprite = {file = "fx-lightning", w = 79, h = 219, rows = 4}},
        {keys = "ja", kind = "buff", name = "Storm Overdrive", mp = 120, seconds = 8, haste = 1.6, damage = 8, every = 18,
            sprite = {file = "fx-aura", w = 79, h = 79, rows = 3}},
    },
}

-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Monster Trainer, a beaver ranger with a knitted cap. Quick with his fists, quicker with the capsules on his belt.
local capsule = {file = "fx-capsule", w = 17, h = 25, rows = 4}
return {
    name = "Monster Trainer",
    size = "standard",
    haste = 1.15,
    speed = {walk = 5.5, run = 11.5, jump = 17, dash = 11, dash_far = 17},
    moves = {
        {keys = "Fa", kind = "assist", name = "Volt Dash", mp = 30, toss = {sprite = capsule, distance = 40, frames = 6},
            sprite = {file = "fx-eel", w = 99, h = 49, rows = 4}, speed = 18, seconds = 1.4, wait = 1, damage = 36, push = 5,
            fall = 45, depth = 22, sound = "fx-zap", hit_sound = "fx-zap"},
        {keys = "Fj", kind = "assist", name = "Shell Spin", mp = 45, toss = {sprite = capsule, distance = 40, frames = 6},
            sprite = {file = "fx-shell", w = 59, h = 45, rows = 4}, speed = 11, grind = 0.35, seconds = 1.6, wait = 1, damage = 16,
            push = 5, lift = -5, fall = 22, every = 8, depth = 24, sound = "fx-throw"},
        {keys = "Da", kind = "assist", name = "Flame Breath", mp = 65, toss = {sprite = capsule, distance = 50, frames = 8},
            sprite = {file = "fx-dragon", w = 219, h = 109, rows = 4}, box = {-60, 60, 166, 60}, speed = 4, seconds = 1.7, damage = 8,
            push = 2, fall = 1, every = 7, depth = 30, limit = 1, sound = "fx-roar"},
        {keys = "Ua", kind = "assist", name = "Vine Whip", mp = 40, toss = {sprite = capsule, distance = 55, frames = 6},
            sprite = {file = "fx-vines", w = 89, h = 149, rows = 5}, once = true, hot = {1, 3}, wait = 2, damage = 40, push = 2,
            lift = -15, fall = 70, depth = 26, sound = "fx-stretch"},
        {keys = "ja", kind = "drop", name = "Giant Sky Drop", mp = 160, range = 600, height = 330, follow = 8, stay = 30,
            toss = {sprite = capsule, distance = 40, frames = 7}, sprite = {file = "fx-walrus", w = 179, h = 119, rows = 2},
            shock = {damage = 90, push = 15, lift = -10, depth = 60, width = 260, height = 90, guard = 90,
                sprite = {file = "fx-ring", w = 279, h = 99, rows = 4}}},
    },
}

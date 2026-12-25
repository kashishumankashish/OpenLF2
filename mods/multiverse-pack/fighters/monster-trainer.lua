-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Ash Ketchum, in a red and white cap and a blue vest. Quick with his fists, quicker with his capsules.
-- What comes out of them is drawn in fx-eel (the yellow runner), fx-shell, fx-dragon, fx-vines and fx-walrus (the sleeper).
local capsule = {file = "fx-capsule", w = 17, h = 17, rows = 4}
return {
    name = "Ash Ketchum",
    size = "standard",
    sheet = "full", -- 70 cells, see lib/full.lua and layouts/monster-trainer.json
    cells = {
        ["capsule"] = 40, ["volt-back"] = 41, ["volt-thrown"] = 42, ["shell-back"] = 43, ["shell-rolled"] = 44,
        ["flame-point"] = 45, ["flame-shout"] = 46, ["vine-ground"] = 47, ["vine-arms"] = 48,
        ["sky-hold"] = 49, ["sky-throw"] = 50, ["sky-look"] = 51, ["sky-point"] = 52,
    },
    haste = 1.15,
    speed = {walk = 5.5, run = 11.5, jump = 17, dash = 11, dash_far = 17},
    moves = {
        {keys = "Fa", kind = "assist", name = "Volt Dash", mp = 30, toss = {sprite = capsule, distance = 40, frames = 6, hand = {36, 41}},
            cells = {"capsule", "volt-back", "volt-thrown"}, ready = 0,
            sprite = {file = "fx-eel", w = 99, h = 49, rows = 4}, speed = 18, seconds = 1.4, wait = 1, damage = 36, push = 5,
            fall = 45, depth = 22, sound = "fx-zap", hit_sound = "fx-zap"},
        {keys = "Fj", kind = "assist", name = "Shell Spin", mp = 45, toss = {sprite = capsule, distance = 40, frames = 6, hand = {40, 25}},
            cells = {"capsule", "shell-back", "shell-rolled"}, ready = 0,
            sprite = {file = "fx-shell", w = 71, h = 51, rows = 4}, box = {-24.78, 41.4, 49.56, 40.5}, speed = 11, grind = 0.35,
            near = 29.5, seconds = 1.6, wait = 1, damage = 16,
            push = 5, lift = -5, fall = 22, every = 8, depth = 24, sound = "fx-throw"},
        {keys = "Da", kind = "assist", name = "Flame Breath", mp = 65, toss = {sprite = capsule, distance = 50, frames = 8, hand = {34, 48}},
            cells = {"capsule", false, "flame-point", "flame-shout"},
            sprite = {file = "fx-dragon", w = 219, h = 109, rows = 4}, beats = {0, 1, 2, 1, 3, 1, 2, 1}, -- wings up, half, down, half
            box = {-60, 60, 166, 60}, speed = 4, seconds = 1.7, damage = 8,
            push = 2, fall = 1, every = 7, depth = 30, limit = 1, sound = "fx-roar"},
        {keys = "Ua", kind = "assist", name = "Vine Whip", mp = 40, toss = {sprite = capsule, distance = 55, frames = 6, hand = {22, 8}},
            cells = {"capsule", false, "vine-ground", "vine-arms"},
            sprite = {file = "fx-vines", w = 89, h = 149, rows = 5}, once = true, wait = 0,
            beats = {0, 1, 2, 3, 3, 4, 4, 4, 4, 4, 4, 3, 2, 1, 0}, hot = {3, 11}, -- up, hurting while tall, and back
            damage = 40, push = 2,
            lift = -15, fall = 70, depth = 26, sound = "fx-stretch"},
        {keys = "ja", kind = "drop", name = "Giant Sky Drop", mp = 160, range = 600, height = 330, follow = 8, stay = 30,
            cells = {"capsule", "sky-hold", "sky-throw", "sky-look", "sky-point"},
            toss = {sprite = capsule, distance = 40, frames = 7, hand = {14, 78}, opens = 150}, sprite = {file = "fx-walrus", w = 179, h = 119, rows = 2},
            shock = {damage = 90, push = 15, lift = -10, depth = 60, width = 260, height = 90, guard = 90,
                sprite = {file = "fx-ring", w = 279, h = 99, rows = 4}}},
    },
}

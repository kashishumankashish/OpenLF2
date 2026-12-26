-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Rick Sanchez, a scientist in a lab coat who folds space between one cup of tea and the next. Keeps his distance.
return {
    name = "Rick Sanchez",
    size = "standard",
    sheet = "full", -- 70 cells, see lib/full.lua and layouts/portal-scientist.json
    cells = {
        ["pistol-ready"] = 40, ["pistol-fire"] = 41, ["pistol-recoil"] = 42, ["blink-in"] = 43, ["blink-out"] = 44,
        ["box-ready"] = 45, ["box-call"] = 46, ["drop-ready"] = 47, ["drop-call"] = 48, ["flask-gulp"] = 49,
        ["cannon-ready"] = 50, ["cannon-fire"] = 51, ["cannon-recoil"] = 52,
    },
    speed = {walk = 5, run = 10, jump = 16.3, dash = 10, dash_far = 16},
    moves = {
        {keys = "Fa", kind = "burst", name = "Laser Pistol", mp = 10, shots = 2, between = 2, windup = 1, recover = 1,
            cell = "pistol-ready", cells = {"pistol-fire"}, release = "pistol-recoil", height = 40,
            sound = "fx-laser", shot = {damage = 14, speed = 22, push = 2, fall = 14,
                sprite = {file = "fx-laser", w = 39, h = 19, rows = 3}}},
        {keys = "Fj", kind = "teleport", name = "Portal Blink", mp = 45, range = 700, hidden = 8, sound = "fx-portal",
            cell = "blink-in", arrive = "blink-out", strike_cell = "kick", strike = {damage = 38, push = 10, lift = -7, reach = 48},
            gate = {file = "fx-gate", w = 59, h = 89, rows = 4}},
        {keys = "Da", kind = "ally", name = "Helper Box", mp = 80, fighter = "jack-box", seconds = 10, hp = 300, hits = 4,
            cell = "box-ready", release = "box-call", sound = "fx-portal", box = {file = "fx-helper-box", w = 39, h = 39}},
        {keys = "Ua", kind = "drop", name = "Portal Drop", mp = 60, range = 520, height = 230, follow = 12, sound = "fx-portal",
            cell = "drop-ready", release = "drop-call",
            sprite = {file = "fx-anvil", w = 59, h = 49, rows = 1}, gate = {file = "fx-hole", w = 99, h = 39, rows = 4},
            shock = {damage = 70, push = 8, lift = -8, depth = 24, width = 74, sound = "fx-clank",
                sprite = {file = "fx-dust", w = 119, h = 49, rows = 4}}},
        {keys = "ja", kind = "by_mp", name = "Flask / Portal Cannon", below = 0.8,
            low = {kind = "drink", name = "Fizzy Flask", gain = 200, gulps = 4,
                cells = {29, "flask-gulp"}},
            high = {kind = "reach", name = "Portal Cannon", mp = 200, damage = 22, push = 3, fall = 1, guard = 60, depth = 30,
                hold = 9, every = 9, windup = 7, recover = 6, height = 34, start = 20, muzzle = {46, 32},
                cell = "cannon-ready", stretch = "cannon-fire", release = "cannon-recoil", sound = "fx-beam",
                limb = {file = "fx-beam", w = 379, h = 69, rows = 3}}},
    },
}

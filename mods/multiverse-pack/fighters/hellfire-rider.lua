-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Hellfire Rider, a burning skull in a black jacket. Slow to anger, impossible to cool down; his burning chain reaches
-- further than most fists. tools/multiverse-pack/hellfire_effects.py draws what his moves show.
local grease = {file = "fx-grease", w = 79, h = 39, rows = 4}
return {
    name = "Hellfire Rider",
    size = "standard",
    sheet = "full", -- 70 cells, see lib/full.lua and layouts/hellfire-rider.json
    cells = {
        ["lash-ready"] = 40, ["lash-out"] = 41, ["trolley-start"] = 42, ["trolley-1"] = 43, ["trolley-2"] = 44,
        ["grease-ready"] = 45, ["grease-pour"] = 46, ["lasso-1"] = 47, ["lasso-2"] = 48, ["lasso-3"] = 49, ["lasso-4"] = 50,
        ["cooker-ready"] = 51, ["cooker-clap"] = 52,
    },
    hp = 640,
    power = 1.25,
    guard = 42,
    melee_reach = 1.55,
    speed = {walk = 4.8, run = 9.6, jump = 16, dash = 10, dash_far = 15},
    moves = {
        {keys = "Fa", kind = "reach", name = "Sausage Lash", mp = 40, damage = 42, push = -16, fall = 30, height = 34, depth = 20,
            windup = 4, hold = 2, recover = 5, cell = "lash-ready", stretch = "lash-out", sound = "fx-slash", limb = {file = "fx-links", w = 379, h = 45, rows = 3}},
        {keys = "Fj", kind = "rush", name = "Flaming Trolley", mp = 60, speed = 17, beats = 13, windup = 4, resist = 60, damage = 48,
            push = 13, lift = -7, fall = 70, every = 20, reach = 52, back = 30, cell = "trolley-start",
            cells = {"trolley-1", "trolley-2"}, sound = "fx-roar", trail_y = -26,
            trail = {file = "fx-trolley", w = 119, h = 79, rows = 3},
            leaves = {every_beats = 3, seconds = 2, every = 15, damage = 7, depth = 20, limit = 5, sprite = grease}},
        {keys = "Da", kind = "hazard", name = "Grease Fire", mp = 65, seconds = 4.5, every = 18, damage = 10, ahead = 130, depth = 24,
            cell = "grease-ready", release = "grease-pour", sound = "fx-boom", sprite = {file = "fx-burner", w = 219, h = 45, rows = 4}},
        {keys = "Ua", kind = "flurry", name = "Lasso Special", mp = 50, beats = 10, wait = 1, damage = 11, push = 1, lift = -5, fall = 1,
            every = 5, reach = 72, back = 72, height = 118, depth = 28, resist = 70, 
            cells = {"lasso-1", "lasso-2", "lasso-3", "lasso-4"}, sound = "fx-slash",
            trail_y = -62, trail = {file = "fx-lasso", w = 159, h = 99, rows = 4}, finish = {damage = 34, push = 5, lift = -15}},
        {keys = "ja", kind = "grip", name = "Pressure Cooker", mp = 190, seconds = 1.3, range = 130, depth = 40, windup = 5,
            cell = "cooker-ready", release = "cooker-clap", recover = 24, sound = "fx-clank", sprite = {file = "fx-pot", w = 79, h = 99, rows = 3},
            blow = {damage = 135, push = 13, lift = -11, guard = 100, depth = 30, width = 100, sound = "fx-boom",
                sprite = {file = "fx-boilover", w = 139, h = 119, rows = 4}}},
    },
}

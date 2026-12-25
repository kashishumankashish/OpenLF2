-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Heisenberg, in a black hat, glasses and a dark jacket, with blue crystals that should not be dropped. Slow; the ground
-- around him is not a place to stand.
return {
    name = "Heisenberg",
    size = "standard",
    sheet = "full", -- 70 cells, see lib/full.lua and layouts/crystal-chemist.json
    cells = {
        ["crystal-look"] = 40, ["crystal-back"] = 41, ["crystal-lobbed"] = 42, ["barrel-hold"] = 43, ["barrel-pushed"] = 44,
        ["flask-back"] = 45, ["flask-thrown"] = 46, ["disc-hold"] = 47, ["disc-flung"] = 48,
        ["box-carry"] = 49, ["box-down"] = 50, ["box-press"] = 51, ["box-point"] = 52,
    },
    guard = 40,
    speed = {walk = 4.4, run = 8.8, jump = 15.6, dash = 9.5, dash_far = 14},
    moves = {
        {keys = "Fa", kind = "lob", name = "Volatile Crystal", mp = 60, count = 1, near = 10.5, up = 8, fuse = 60, contact = true,
            cells = {"crystal-look", "crystal-back", "crystal-lobbed"},
            sprite = {file = "fx-crystal", w = 25, h = 25, rows = 4},
            blast = {damage = 75, push = 20, lift = -11, depth = 34, sprite = {file = "fx-crystal-blast", w = 139, h = 109, rows = 4}}},
        {keys = "Fj", kind = "assist", name = "Barrel Roll", mp = 50, sprite = {file = "fx-drum", w = 49, h = 49, rows = 4},
            speed = 11, seconds = 3.5, ahead = 34, damage = 45, push = 10, lift = -7, fall = 70, guard = 50, depth = 40,
            wait = 1, limit = 1, sound = "fx-clank", quiet = true, cell = "barrel-hold", release = "barrel-pushed"},
        {keys = "Da", kind = "hazard", name = "Toxic Flask", mp = 60, seconds = 4.5, every = 20, damage = 9, ahead = 95, depth = 34,
            sprite = {file = "fx-gas", w = 159, h = 79, rows = 4}, toss = {sprite = {file = "fx-flask", w = 19, h = 25, rows = 4}, hand = {36, 43}},
            cell = "flask-back", release = "flask-thrown"},
        {keys = "Ua", kind = "burst", name = "Frisbee Disc", mp = 25, shots = 1, height = 40, sound = "fx-throw", recover = 5,
            cell = "disc-hold", cells = {"disc-flung"}, release = "disc-flung",
            shot = {damage = 40, speed = 13, rise = 8.5, push = 5, fall = 70, life = 45, effect = 1, hit_sound = "fx-slash",
                sprite = {file = "fx-disc", w = 45, h = 19, rows = 3}}},
        {keys = "ja", kind = "turret", name = "Auto-Turret", mp = 110, seconds = 6, every = 5, aim = 1, sweep = 1.8, range = 460,
            sprite = {file = "fx-turret", w = 59, h = 59, rows = 4}, sound = "fx-clank",
            cells = {"box-carry", "box-down", "box-press", "box-point"},
            shot = {damage = 6, speed = 18, push = 1, fall = 8, guard = 4, sprite = {file = "fx-bullet", w = 29, h = 19, rows = 3}}},
    },
}

-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Eren Yeager, in a brown jacket and harness, with two long blades and a wire. Lightning turns him into a giant.
return {
    name = "Eren Yeager",
    size = "standard",
    sheet = "full", -- 70 cells, see lib/full.lua and layouts/titan-shifter.json; the giant has 70 of his own
    cells = {
        ["zip-aim"] = 40, ["zip-fly"] = 41, ["spin-near"] = 42, ["spin"] = 43, ["spin-far"] = 44,
        ["launch-crouch"] = 45, ["launch"] = 46, ["launch-top"] = 47, ["launch-slash"] = 48, ["launch-landed"] = 49,
        ["shift-clench"] = 50, ["shift-fist"] = 51, ["shift-roar"] = 52,
    },
    haste = 1.2,
    hp = 450,
    speed = {walk = 6, run = 13.5, jump = 17.5, jump_far = 11, dash = 11, dash_far = 20},
    moves = {
        {keys = "Fa", kind = "rush", name = "Wire Zip Slash", mp = 35, beats = 7, damage = 14, push = 3, every = 7, reach = 42,
            back = 34, cell = "zip-aim", cells = {"zip-fly", "zip-fly", "zip-fly", "zip-fly", "spin-near", "spin", "spin-far"},
            after = "launch-landed", effect = 1, sound = "fx-slash", finish = {damage = 30, push = 9, lift = -7},
            wire = {range = 270, cell = "zip-aim", beats = 4, muzzle = {53, 45}, pull = {14, 33},
                limb = {file = "fx-wire", w = 259, h = 19, rows = 3}},
            trail = {file = "fx-leaves", w = 99, h = 59, rows = 4}},
        {keys = "Fj", kind = "rush", name = "Spinning Rush", mp = 40, speed = 20, beats = 9, grind = 0.3, damage = 13, push = 4, every = 7,
            reach = 42, back = 36, cell = "launch-crouch", cells = {"spin-near", "spin", "spin-far"}, after = "launch-landed", effect = 1, sound = "fx-slash",
            finish = {damage = 26, push = 10, lift = -7}, trail = {file = "fx-leaves", w = 99, h = 59, rows = 4}},
        {keys = "Uj", kind = "leap", name = "Vertical Launch", mp = 25, up = 22, forward = 9, pull = 0.3, recover = 3,
            cells = {"launch-crouch", "launch", "launch-top", "launch-landed"},
            slash = {cell = "launch-slash", down = "launch-slash", damage = 48, push = 6, lift = 10, reach = 46, back = 20, height = 66, effect = 1}},
        {keys = "ja", kind = "transform", name = "Giant Shift", mp = 60, form = "giant", cells = {"shift-clench", "shift-fist", "shift-roar"},
            pillar = {damage = 45, push = 15, lift = -10, width = 190, height = 120, depth = 40, wait = 3, sound = "fx-thunder",
                sprite = {file = "fx-pillar", w = 119, h = 219, rows = 4}}},
    },
    forms = {
        giant = {
            size = "giant", sheet = "full", -- layouts/titan-shifter-giant.json
            cells = {
                ["grow-knee"] = 40, ["grow-rise"] = 41, ["grow-stand"] = 42, ["roar-breath"] = 43, ["roar-hunch"] = 44, ["roar"] = 45,
                ["roar-wide"] = 46, ["charge-start"] = 47, ["charge-left"] = 48, ["charge-right"] = 49, ["charge-blow"] = 50,
                ["charge-after"] = 51, ["shrink"] = 52,
            },
            arrive = {"grow-knee", "grow-rise", "grow-stand"}, leave = "shrink", drain = 32, armor = 2.5, steady = true, power = 2.2, guard = 90,
            speed = {walk = 3.6, run = 8, jump = 15, dash = 9, dash_far = 13},
            moves = {
                {keys = "Ua", kind = "blast", name = "Roar", mp = 50, cells = {"roar-breath", "roar-hunch", "roar", "roar-wide"},
                    damage = 45, push = 16, lift = -8, depth = 50,
                    windup = 7, sound = "fx-roar", width = 272, sprite = {file = "fx-ring", w = 279, h = 99, rows = 4}, hot = 3},
                {keys = "Fj", kind = "rush", name = "Kiln Charge", mp = 45, speed = 13, beats = 11, damage = 26, push = 10,
                    lift = -5, fall = 45, every = 12, reach = 40, back = 16, depth = 24, resist = 40, cell = "charge-start",
                    cells = {"charge-left", "charge-left", "charge-right", "charge-right", "charge-left", "charge-left", "charge-right",
                        "charge-right", "charge-left", "charge-left", "charge-blow"}, after = "charge-after",
                    windup = 5, sound = "fx-roar", finish = {damage = 60, push = 17, lift = -9}},
            },
        },
    },
}

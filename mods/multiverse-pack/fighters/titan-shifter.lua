-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Titan Shifter, a clay gardener with two sickles. Lightning bakes him into something much larger.
return {
    name = "Titan Shifter",
    size = "standard",
    haste = 1.2,
    hp = 450,
    speed = {walk = 6, run = 13.5, jump = 17.5, jump_far = 11, dash = 11, dash_far = 20},
    moves = {
        {keys = "Fa", kind = "rush", name = "Wire Zip Slash", mp = 35, beats = 7, damage = 14, push = 3, every = 7, reach = 42,
            back = 34, cells = {"dash", "punch", "cast"}, effect = 1, sound = "fx-slash",
            finish = {damage = 30, push = 9, lift = -7}, wire = {range = 270, limb = {file = "fx-wire", w = 259, h = 19, rows = 3}},
            trail = {file = "fx-leaves", w = 99, h = 59, rows = 4}},
        {keys = "Fj", kind = "rush", name = "Spinning Rush", mp = 40, speed = 20, beats = 9, grind = 0.3, damage = 13, push = 4, every = 7,
            reach = 42, back = 36, cells = {"dash", "punch", "kick"}, effect = 1, sound = "fx-slash",
            finish = {damage = 26, push = 10, lift = -7}, trail = {file = "fx-leaves", w = 99, h = 59, rows = 4}},
        {keys = "Uj", kind = "leap", name = "Vertical Launch", mp = 25, up = 22, forward = 9, pull = 0.3, recover = 3,
            cells = {"crouch", "rise", "jump", "crouch"},
            slash = {damage = 48, push = 6, lift = 10, reach = 46, back = 20, height = 66, effect = 1}},
        {keys = "ja", kind = "transform", name = "Giant Shift", mp = 60, form = "giant",
            pillar = {damage = 45, push = 15, lift = -10, width = 190, height = 120, depth = 40, wait = 3, sound = "fx-thunder",
                sprite = {file = "fx-pillar", w = 119, h = 219, rows = 4}}},
    },
    forms = {
        giant = {
            size = "giant", drain = 32, armor = 2.5, steady = true, power = 2.2, guard = 90,
            speed = {walk = 3.6, run = 8, jump = 15, dash = 9, dash_far = 13},
            moves = {
                {keys = "Ua", kind = "blast", name = "Roar", mp = 50, damage = 45, push = 16, lift = -8, depth = 50,
                    windup = 7, sound = "fx-roar", width = 272, sprite = {file = "fx-ring", w = 279, h = 99, rows = 4}, hot = 3},
                {keys = "Fj", kind = "rush", name = "Kiln Charge", mp = 45, speed = 13, beats = 11, damage = 26, push = 10,
                    lift = -5, fall = 45, every = 12, reach = 40, back = 16, depth = 24, resist = 40, cells = {"run", "dash"},
                    windup = 5, sound = "fx-roar", finish = {damage = 60, push = 17, lift = -9}},
            },
        },
    },
}

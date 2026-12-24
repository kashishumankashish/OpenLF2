-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Captain Hawser. His sleeves are ship's ropes that shoot out, and a storm makes him swell to twice his weight.
return {
    name = "Captain Hawser",
    size = "standard",
    speed = {walk = 5, run = 10, jump = 16.5, dash = 10, dash_far = 16},
    regen = {per_second = 12, delay = 1.5},
    moves = {
        {keys = "Fa", kind = "reach", name = "Long Rope Punch", mp = 25, damage = 40, push = 9, height = 34,
            limb = {file = "fx-rope", w = 199, h = 19, rows = 3}},
        {keys = "Fj", kind = "reach", name = "Mooring Kick", mp = 40, damage = 55, push = 13, lift = -8, fall = 70,
            height = 20, step = 7, stretch = "kick", cell = "crouch",
            limb = {file = "fx-boot", w = 159, h = 19, rows = 3}},
        {keys = "Da", kind = "ally", name = "All Hands", mp = 90, fighter = "deckhand", seconds = 10, hp = 120},
        {keys = "ja", kind = "transform", name = "Storm Swell", mp = 50, form = "giant"},
    },
    forms = {
        giant = {
            size = "giant", drain = 30, armor = 2, steady = true, power = 1.5, guard = 75,
            speed = {walk = 3.8, run = 8.5, jump = 15, dash = 9, dash_far = 14},
            moves = {
                {keys = "Fa", kind = "reach", name = "Anchor Chain Punch", mp = 40, damage = 80, push = 15, lift = -7,
                    fall = 70, guard = 60, depth = 22, height = 36,
                    limb = {file = "fx-rope-giant", w = 259, h = 39, rows = 3}},
            },
        },
    },
}

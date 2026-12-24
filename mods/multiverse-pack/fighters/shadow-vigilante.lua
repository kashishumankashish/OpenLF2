-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Sootwick, a chimney sweep who works at night. Tricks and traps: weak up close, hard to pin down.
return {
    name = "Sootwick",
    size = "standard",
    speed = {walk = 5.5, run = 11.5, jump = 17, jump_far = 10, dash = 11, dash_far = 17},
    moves = {
        {keys = "Fa", kind = "boomerang", name = "Sweep Hook", mp = 35, damage = 28, range = 280, speed = 16},
        {keys = "Fj", kind = "teleport", name = "Smoke Step", mp = 50, range = 700, hidden = 9,
            strike = {damage = 35, push = 9, lift = -6}},
        {keys = "Da", kind = "hazard", name = "Soot Cloud", mp = 60, seconds = 4, every = 20, damage = 9},
        {keys = "Ua", kind = "turret", name = "Clockwork Stove", mp = 80, seconds = 8, every = 26, range = 430,
            shot = {damage = 14, speed = 13}},
    },
}

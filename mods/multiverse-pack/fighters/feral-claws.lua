-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Feral Claws, a gardener with a rake for each hand. Always close, never tired: what hurts him grows back.
return {
    name = "Feral Claws",
    size = "standard",
    haste = 1.5,
    guard = 26,
    speed = {walk = 6.2, walk_z = 3, run = 13.2, jump = 17.4, jump_far = 11, dash = 11, dash_far = 19},
    regen = {per_second = 22, delay = 0.8},
    moves = {
        {keys = "Fa", kind = "assist", name = "Cross Rake", mp = 30, sprite = {file = "fx-crossrake", w = 79, h = 79, rows = 3}, once = true,
            speed = 15, wait = 3, ahead = 44, damage = 38, push = 7, fall = 45, depth = 22, effect = 1, quiet = true, windup = 1,
            recover = 2, cell = "dash", release = "punch", sound = "fx-slash", hit_sound = "fx-slash"},
        {keys = "Fj", kind = "rush", name = "Furrow Frenzy", mp = 45, speed = 17, beats = 14, wait = 1, windup = 1, grind = 0.3, damage = 9,
            push = 3, fall = 1, every = 5, reach = 54, depth = 26, cells = {"punch", "dash", "cast"}, effect = 1, sound = "fx-slash",
            finish = {damage = 26, push = 11, lift = -7}, trail = {file = "fx-furrows", w = 139, h = 69, rows = 3}},
        {keys = "Da", kind = "flurry", name = "Corkscrew Dig", mp = 45, beats = 9, wait = 1, bounce = 11, speed = 2, damage = 12, push = 1,
            lift = -7, fall = 1, every = 5, reach = 36, back = 36, height = 104, depth = 26, cells = {"rise", "power"}, effect = 1,
            sound = "fx-slash", finish = {damage = 26, push = 6, lift = -13}, trail_y = -38,
            trail = {file = "fx-corkscrew", w = 89, h = 109, rows = 2}},
        {keys = "Ua", kind = "leap", name = "Molehill Pounce", mp = 35, windup = 5, up = 9, forward = 15, pull = 0.8, recover = 3,
            cells = {"crouch", "dash", "punch", "crouch"}, sound = "fx-slash",
            rising = {damage = 44, push = 11, lift = -6, reach = 46, depth = 26, effect = 1},
            falling = {damage = 44, push = 11, lift = -6, reach = 46, depth = 26, effect = 1}},
        {keys = "ja", kind = "buff", name = "Spring Fever", mp = 110, seconds = 8, haste = 1.45, swift = 1.3, resist = 60, damage = 4,
            every = 24, push = 1, fall = 1, hit_sound = "fx-hit", sprite = {file = "fx-sprouts", w = 89, h = 99, rows = 3}},
    },
}

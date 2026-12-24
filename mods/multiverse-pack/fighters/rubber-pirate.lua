-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Rubber Pirate, a rubber duck gone to sea. Everything on him stretches, and everything snaps back.
return {
    name = "Rubber Pirate",
    size = "standard",
    haste = 1.15,
    melee_reach = 1.45,
    speed = {walk = 5.5, run = 11.5, jump = 17, dash = 11, dash_far = 17},
    moves = {
        {keys = "Fa", kind = "reach", name = "Stretch Pistol", mp = 30, damage = 45, push = 10, fall = 45, height = 34, sound = "fx-squeak",
            limb = {file = "fx-wing", w = 379, h = 29, rows = 3}},
        {keys = "Fj", kind = "rush", name = "Slingshot Rocket", mp = 50, speed = 21, beats = 9, windup = 7, fly = 16, resist = 60,
            damage = 60, push = 16, lift = -8, fall = 70, every = 20, reach = 40, sound = "fx-squeak",
            trail = {file = "fx-snap", w = 119, h = 59, rows = 3}},
        {keys = "Da", kind = "flurry", name = "Rapid Flurry", mp = 45, beats = 16, cells = {"punch", "cast"}, wait = 1, damage = 9,
            push = 1, fall = 1, every = 5, reach = 96, back = 0, depth = 30, sound = "fx-squeak",
            trail = {file = "fx-fists", w = 219, h = 69, rows = 3}, finish = {damage = 26, push = 12, lift = -7}},
        {keys = "Ua", kind = "swing", name = "Stretch Axe", mp = 40, sprite = {file = "fx-leg", w = 279, h = 189, rows = 4}, y = -90,
            recover = 6, steps = {
                {cell = "kick", wait = 1, show = 0, sound = "fx-stretch", hit = {box = {0, 110, 40, 100}, damage = 20, push = 1,
                    lift = -9, fall = 25}},
                {cell = "kick", wait = 3, show = 1, hit = {box = {0, 180, 46, 170}, damage = 20, push = 1, lift = -9, fall = 25}},
                {cell = "kick", wait = 2, show = 2, again = true, hit = {box = {20, 150, 100, 110}, damage = 55, push = 4, lift = 9, fall = 70,
                    guard = 60}},
                {cell = "kick", wait = 4, show = 3, sound = "fx-boom", hit = {box = {20, 40, 116, 44}, damage = 55, push = 6, lift = -7,
                    fall = 70, guard = 60}}}},
        {keys = "ja", kind = "reach", name = "Giant Fist", mp = 200, damage = 120, push = 24, lift = -10, fall = 70, guard = 100, depth = 60,
            windup = 11, recover = 9, hold = 3, height = 46, step = 5, sound = "fx-boom",
            limb = {file = "fx-fist", w = 299, h = 99, rows = 3}},
    },
}

-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Captain America, a hermit crab who used to stand at the entrance of a hotel and took the entrance along. Nobody gets in.
return {
    name = "Captain America",
    size = "standard",
    hp = 540,
    guard = 75,
    block = {damage = 0.5, strain = 0.6},
    haste = 1.1,
    speed = {walk = 5.2, run = 10.6, jump = 16.6, dash = 10.5, dash_far = 16.5},
    moves = {
        {keys = "Fa", kind = "boomerang", name = "Revolving Door", mp = 35, damage = 32, push = 5, fall = 30, guard = 24, range = 300, speed = 18,
            depth = 20, sound = "fx-throw", sprite = {file = "fx-door", w = 69, h = 69, rows = 4}},
        {keys = "Fj", kind = "rush", name = "Door to Door", mp = 45, speed = 15, beats = 10, resist = 30, shield = true, damage = 40, push = 13,
            lift = -5, fall = 70, every = 20, reach = 50, back = 10, height = 74, guard = 40, cells = {"run", "dash"}, sound = "fx-clank",
            trail = {file = "fx-doorfront", w = 119, h = 89, rows = 2}},
        {keys = "Da", kind = "swing", name = "Slammed Door", mp = 45, sprite = {file = "fx-doorslam", w = 159, h = 109, rows = 3}, x = 10, y = -56,
            windup = 5, recover = 6, steps = {
                {cell = "rise", wait = 3, show = 0},
                {cell = "punch", wait = 2, show = 1, sound = "fx-boom", hit = {box = {0, 78, 82, 78}, damage = 58, push = 18, lift = -5,
                    fall = 70, guard = 100}},
                {cell = "punch", wait = 4, show = 2}}},
        {keys = "Ua", kind = "leap", name = "Upstairs", mp = 40, up = 15, forward = 3, cells = {"crouch", "rise", "jump", "crouch"},
            sound = "fx-clank", recover = 4, trail_y = -40, rising = {damage = 50, push = 4, lift = -16, reach = 42, back = 30, height = 96},
            trail = {file = "fx-doorspin", w = 99, h = 119, rows = 2}},
        {keys = "ja", kind = "combo", name = "House Warming", mp = 185,
            first = {kind = "rush", speed = 15, beats = 12, grind = 0.2, damage = 9, push = 3, fall = 1, every = 6, reach = 48, depth = 28,
                resist = 50, shield = true, cells = {"punch", "kick", "cast", "punch"}, recover = 0,
                trail = {file = "fx-doorfront", w = 119, h = 89, rows = 2}},
            second = {kind = "leap", up = 17, forward = 7, pull = 1.8, aim = 200, windup = 0, recover = 8, resist = 50, sound = "fx-roar",
                cells = {"crouch", "rise", "power", "crouch"},
                shock = {damage = 95, push = 15, lift = -10, guard = 100, depth = 44, sound = "fx-boom",
                    sprite = {file = "fx-housewarming", w = 219, h = 89, rows = 4}}}},
    },
}

-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Shadow Vigilante, a lamplighter whose head is the lamp. Walks the roofs in a charcoal raincoat and hits like a slammed door.
return {
    name = "Shadow Vigilante",
    size = "standard",
    guard = 55,
    power = 1.1,
    haste = 1.2,
    speed = {walk = 5.6, run = 12, jump = 17.2, jump_far = 10, dash = 11.2, dash_far = 18},
    moves = {
        {keys = "Fa", kind = "boomerang", name = "Curved Boomerang", mp = 35, damage = 30, range = 290, speed = 17, curve = 14,
            depth = 24, sprite = {file = "fx-moon", w = 39, h = 39, rows = 4}},
        {keys = "Fj", kind = "rush", name = "Grapple Kick", mp = 40, speed = 0, beats = 9, cells = {"kick"}, damage = 14, push = 2,
            fall = 5, every = 20, wire = {range = 330, speed = 30, limb = {file = "fx-line", w = 319, h = 19, rows = 3}},
            finish = {damage = 45, push = 15, lift = -8, fall = 70}, reach = 46, sound = "fx-throw"},
        {keys = "Da", kind = "teleport", name = "Smoke Vanish", mp = 45, range = 700, hidden = 16, gap = 44},
        {keys = "Ua", kind = "leap", name = "Shock Uppercut", mp = 40, up = 14, forward = 3, cells = {"crouch", "rise", "jump", "crouch"},
            sound = "fx-zap", recover = 3, rising = {damage = 48, push = 1, lift = -1, fall = 46, reach = 44, height = 84},
            trail = {file = "fx-volt", w = 79, h = 99, rows = 2}},
        {keys = "Uj", kind = "leap", name = "Cape Swoop", mp = 40, up = 19, forward = 5, cells = {"crouch", "rise", "kick", "crouch"},
            recover = 4, dive = {forward = 13, down = 9, aim = 340, damage = 55, push = 12, lift = -6, reach = 46, depth = 26},
            trail = {file = "fx-cape", w = 99, h = 79, rows = 2}},
    },
}

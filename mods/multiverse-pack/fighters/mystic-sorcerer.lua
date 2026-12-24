-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Mystic Sorcerer, a jellyfish who maps the sea and carries some of it along. Floats, and decides where everyone else stands.
return {
    name = "Mystic Sorcerer",
    size = "standard",
    float = 5,
    speed = {walk = 5, run = 10.4, jump = 16.4, dash = 10, dash_far = 17},
    moves = {
        {keys = "Fa", kind = "burst", name = "Urchin Volley", mp = 25, shots = 3, between = 1, spread = 0.7, height = 36,
            shot = {damage = 13, speed = 18, push = 3, fall = 16, sprite = {file = "fx-urchin", w = 35, h = 27, rows = 3}}},
        {keys = "Fj", kind = "teleport", name = "Tide Pool", mp = 45, range = 700, hidden = 8, gap = 44, sound = "fx-gulp",
            gate = {file = "fx-tidepool", w = 89, h = 79, rows = 4}, strike = {damage = 38, push = 11, lift = -6, reach = 50}},
        {keys = "Da", kind = "grip", name = "Kelp Bands", mp = 55, seconds = 1.5, range = 260, depth = 60, sound = "fx-stretch",
            sprite = {file = "fx-kelp", w = 79, h = 89, rows = 3}},
        {keys = "Ua", kind = "blast", name = "Bubble Burst", mp = 45, windup = 1, recover = 14, safe = true, damage = 24, push = 16, lift = -6,
            depth = 40, hot = 4, wait = 3, clears = true, sound = "fx-gulp", sprite = {file = "fx-bubble", w = 199, h = 129, rows = 4}},
        {keys = "ja", kind = "vortex", name = "Waterspout", mp = 190, seconds = 1.3, ahead = 120, range = 240, depth = 70, pull = 6,
            sprite = {file = "fx-waterspout", w = 139, h = 139, rows = 4},
            burst = {damage = 95, push = 14, lift = -11, guard = 90, depth = 60, sound = "fx-boom",
                sprite = {file = "fx-breaker", w = 279, h = 129, rows = 4}}},
    },
}

-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Tolliver, a pangolin who rings the bells of a town that has none left. His echoes step out of him and fight along. With all
-- his MP he lets the horned beast in him out, until its MP run out or he spends the rest on one last stroke.
return {
    name = "Tolliver",
    size = "standard",
    sheet = "full", -- 70 cells, see lib/full.lua and layouts/echo-ringer.json; the beast has 70 of its own
    cells = {
        ["spin-ready"] = 40, ["spin-hold"] = 41, ["spin-dash"] = 42, ["peal-up"] = 43, ["peal-heel"] = 44, ["call-ready"] = 45,
        ["call"] = 46, ["swap-out"] = 47, ["swap-in"] = 48, ["free-clutch"] = 49, ["free-bend"] = 50, ["free-open"] = 51, ["worn"] = 52,
    },
    haste = 1.25,
    speed = {walk = 5.6, run = 11.5, jump = 16.8, dash = 10.5, dash_far = 18},
    lunge = {times = 1.4, push = 11, fall = 70, speed = 14},
    encore = {every = 3, cells = {34, 35, 35, 36}, wait = 1, x = 14, damage = 10, push = 3, fall = 1, heavy = {damage = 10, push = 10, fall = 70},
        sound = "fx-puff"},
    moves = {
        {keys = "Fa", kind = "rush", name = "Ringing Drill", mp = 150, speed = 14, beats = 12, grind = 0.2, damage = 11, push = 1, fall = 1, every = 5,
            reach = 52, back = 6, depth = 20, windup = 8, cell = "spin-ready", cells = {"spin-dash"}, after = "spin-hold", recover = 7,
            echo = {cells = {"spin-hold", "spin-hold", "spin-hold"}, wait = 2, x = 40, sound = "fx-hum"},
            finish = {damage = 34, push = 13, lift = -7}, trail = {file = "fx-chime", w = 59, h = 59, rows = 3}, trail_x = 42, trail_y = -32},
        {keys = "Ua", kind = "peal", name = "Echo Juggle", mp = 125, cells = {"crouch", "peal-up", "jump", "peal-heel"},
            rise = {damage = 25, push = 1, lift = -13}, heel = {damage = 38, push = 7, lift = 9},
            echoes = {count = 2, between = 6, cells = {25, 26, 26}, wait = 1, damage = 18, push = 1, lift = -8, sound = "fx-puff"}},
        {keys = "Da", kind = "ally", name = "Two Echoes", mp = 250, fighter = "echo-double", count = 2, limit = 2, seconds = 12, hp = 20, hits = 1,
            cells = {"call-ready", "call-ready", "call", "call"}},
        {keys = "Fj", kind = "swap", name = "Log Swap", mp = 100, way = "ahead", distance = 150, cells = {"swap-out", "swap-in"},
            left = {file = "fx-log", w = 49, h = 49, rows = 4}, land_sound = "fx-clunk"},
        {keys = "Dj", kind = "swap", name = "Log Swap", mp = 100, way = "across", distance = 70, cells = {"swap-out", "swap-in"},
            left = {file = "fx-log", w = 49, h = 49, rows = 4}, land_sound = "fx-clunk"},
        {keys = "ja", kind = "transform", name = "Unleash", mp = 300, dear = {above = 0.35, mp = 500}, tank = 0.6, form = "beast",
            cells = {"free-clutch", "free-bend", "free-open"}, windup = 6, sound = "fx-bellow", worn = {cell = "worn", time = 40},
            outburst = {damage = 10, push = 13, lift = -6, width = 190, height = 100, depth = 40, wait = 2, sound = "fx-eruption",
                sprite = {file = "fx-eruption", w = 219, h = 159, rows = 4}},
            pillar = {damage = 10, push = 9, lift = -6, width = 150, height = 100, depth = 30, wait = 2, sound = "fx-crackle",
                sprite = {file = "fx-eruption", w = 219, h = 159, rows = 4}}},
    },
    forms = {
        beast = {
            size = "standard", sheet = "full", -- layouts/echo-ringer-beast.json
            cells = {
                ["rise-low"] = 40, ["rise-half"] = 41, ["rise-full"] = 42, ["claw-back"] = 43, ["claw-out"] = 44, ["bellow-in"] = 45,
                ["bellow"] = 46, ["drop-up"] = 47, ["drop-down"] = 48, ["bolt-low"] = 49, ["bolt-land"] = 50, ["last-wind"] = 51, ["last-throw"] = 52,
            },
            arrive = {"rise-low", "rise-half", "rise-full"}, drain = 16, haste = 1.3, power = 1.15, melee_reach = 1.25,
            aura = {file = "fx-sparks", w = 109, h = 109, rows = 4}, aura_y = -40, aura_sound = "fx-crackle",
            speed = {walk = 6, run = 13, jump = 16.8, dash = 10.5, dash_far = 20},
            lunge = {times = 1.7, push = 17, fall = 70, speed = 20},
            encore = {every = 1, sprite = {file = "fx-clawmark", w = 69, h = 59, rows = 3}, x = 44, y = -40, sound = "fx-slash"},
            moves = {
                {keys = "Fa", kind = "reach", name = "Long Claw", mp = 40, damage = 42, push = 9, lift = -4, fall = 55, depth = 18, height = 34,
                    windup = 5, recover = 6, cell = "claw-back", stretch = "claw-out", release = "claw-back", sound = "fx-stretch",
                    limb = {file = "fx-longclaw", w = 249, h = 39, rows = 3}},
                {keys = "Ua", kind = "blast", name = "Bellow", mp = 50, cells = {"bellow-in", "bellow-in", "bellow", "bellow"}, windup = 7,
                    damage = 30, push = 15, lift = -7, depth = 45, width = 210, clears = true, sound = "fx-bellow",
                    sprite = {file = "fx-roarwave", w = 219, h = 109, rows = 4}, hot = 3},
                {keys = "Da", kind = "assist", name = "Paw Slam", mp = 60, cells = {"drop-up", "drop-up", "drop-down", "drop-down"}, windup = 7,
                    recover = 9, once = true, quiet = true, ahead = 88, wait = 2, hot = {1, 2}, damage = 52, push = 3, lift = -14, fall = 70, guard = 50,
                    depth = 48, limit = 1, sound = "fx-stomp", sprite = {file = "fx-giantpaw", w = 159, h = 139, rows = 5}},
                {keys = "Fj", kind = "swap", name = "Wild Blink", mp = 25, way = "ahead", distance = 190, hidden = 4, recover = 5,
                    cells = {"bolt-low", "bolt-land"}, trail = {file = "fx-blinkmark", w = 169, h = 59, rows = 3}, sound = "fx-throw"},
                {keys = "Dj", kind = "swap", name = "Wild Blink", mp = 25, way = "across", distance = 90, hidden = 4, recover = 5,
                    cells = {"bolt-low", "bolt-land"}, trail = {file = "fx-blinkmark", w = 169, h = 59, rows = 3}, sound = "fx-throw"},
                {keys = "ja", kind = "overload", name = "Last Stroke", cells = {"last-wind", "last-throw"}, windup = 60, recover = 6, muzzle = {48, 40},
                    growing = {file = "fx-lastseed", w = 89, h = 89, rows = 4}, charge = "fx-swell", sound = "fx-eruption",
                    ball = {speed = 12, seconds = 1.8, depth = 38, reach = 36, sprite = {file = "fx-laststroke", w = 99, h = 99, rows = 3}},
                    burst = {damage = 165, push = 18, lift = -11, depth = 48, width = 190, height = 130, wait = 2, sound = "fx-boom",
                        sprite = {file = "fx-lastburst", w = 219, h = 159, rows = 5}}},
            },
        },
    },
}

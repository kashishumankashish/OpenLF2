-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Tobin Wicks, a pine marten who lights street lamps. The four panes of his brass lantern hold the light of four far stars, and
-- whoever lives there: he turns a pane and one of them stands in his place. Quick and hard to catch, but his own blows are weak.
-- Health and MP go along unchanged, see lib/shift.lua. Only the 400 MP move of a form brings him back, tired.
--
-- The way in: forward Calder, up Whisk, down Dunmore, Jump Agate, each with Attack. From one form into another it is the same
-- direction with Jump; the direction of the form he is in leads to Agate.
local function glow(more)
    local flash = {sprite = {file = "fx-lamp-on", w = 139, h = 119, rows = 4}, width = 190, depth = 50, push = 8, wait = 2, sound = "fx-lamp-on"}
    for key, value in pairs(more or {}) do flash[key] = value end
    return flash
end
local dark = {sprite = {file = "fx-lamp-off", w = 139, h = 119, rows = 6}, width = 100, wait = 2, sound = "fx-lamp-off"}

local function pane(keys, form, name, turn, near, far)
    return {keys = keys, kind = "shift", name = "Turn the Pane: " .. name, mp = 150, form = form, cells = {"lantern", "dial", turn},
        flash = glow(), sound = "fx-lamp-dial", near = near, far = far}
end
local function quick(keys, form, name, near, far)
    return {keys = keys, kind = "shift", cancel = true, name = "Quick Turn: " .. name, mp = 250, form = form, cells = {"turn", "turn", "turn"},
        flash = glow(), sound = "fx-lamp-dial", near = near, far = far}
end
local function last(name, first)
    return {keys = "ja", kind = "finale", name = name, mp = 400, cells = {"flicker", "flicker", "flicker"}, flash = dark, first = first}
end

return {
    name = "Tobin Wicks",
    size = "standard",
    sheet = "full", -- 70 cells for him and for each of the four, see lib/full.lua and layouts/lamplighter*.json
    cells = {
        ["skid-low"] = 40, ["skid"] = 41, ["skid-up"] = 42, ["lantern"] = 43, ["dial"] = 44, ["pane-fire"] = 45, ["pane-speed"] = 46,
        ["pane-heavy"] = 47, ["pane-crystal"] = 48, ["tumble"] = 49, ["tumble-up"] = 50, ["tired"] = 51, ["tired2"] = 52,
    },
    power = 0.8,
    speed = {walk = 6, run = 12.5, jump = 17, jump_far = 11, dash = 10.5, dash_far = 18},
    voice = {hit = "fx-slap"},
    tired = {cells = {"tired", "tired2"}, time = 30},
    run_attack = {kind = "rush", name = "Cobble Skid", mp = 0, speed = 17, beats = 7, damage = 20, push = 6, fall = 25, every = 30, reach = 34, height = 34,
        low = true, cell = "skid-low", cells = {"skid"}, after = "skid-up", windup = 1, recover = 5},
    moves = {
        pane("Fa", "calder", "Calder", "pane-fire", 220, 700),
        pane("Ua", "whisk", "Whisk", "pane-speed", 110, 420),
        pane("Da", "dunmore", "Dunmore", "pane-heavy", 0, 150),
        pane("ja", "agate", "Agate", "pane-crystal", 60, 500),
        {keys = "Fj", kind = "roll", name = "Tuck and Tumble", mp = 0, cell = "tumble", after = "tumble-up"},
        {keys = "Dj", kind = "roll", name = "Tuck and Tumble", mp = 0, way = "across", cell = "tumble", after = "tumble-up"},
    },
    forms = {
        -- Fire, from afar: an upright salamander, black with ember spots and a frill of flame.
        calder = {
            size = "standard", sheet = "full", lasting = true, arrive = {"arrive", "arrive2"},
            cells = {
                ["arrive"] = 40, ["arrive2"] = 41, ["slide-low"] = 42, ["slide"] = 43, ["breath"] = 44, ["spit"] = 45, ["stoke"] = 46,
                ["stamp"] = 47, ["glow"] = 48, ["glow2"] = 49, ["break"] = 50, ["turn"] = 51, ["flicker"] = 52,
            },
            power = 1.35, speed = {walk = 5, run = 10, jump = 16, dash = 10, dash_far = 15},
            -- 23: hot, but it does not set on fire; only the third blow does (effect 20), see lib/blows.lua.
            blows = {light = {effect = 23, push = 3}, heavy = {effect = 20, fall = 70}},
            voice = {hit = "fx-lamp-flame"},
            run_attack = {kind = "rush", name = "Coal Slide", mp = 0, speed = 15, beats = 9, damage = 36, push = 8, lift = -5, fall = 45, every = 30,
                reach = 36, low = true, cell = "slide-low", cells = {"slide"}, after = "slide-low", windup = 1, recover = 5, effect = 23, sound = "fx-lamp-flame",
                leaves = {every_beats = 2, seconds = 0.8, every = 12, damage = 6, depth = 14, limit = 5, hit_sound = "fx-lamp-flame",
                    sprite = {file = "fx-lamp-ember", w = 49, h = 39, rows = 4}}},
            moves = {
                {keys = "Fa", kind = "burst", name = "Spit Sparks", mp = 100, shots = 3, taps = 1, between = 4, windup = 2, recover = 5, cell = "breath",
                    cells = {"spit"}, release = "breath", muzzle = {34, 50}, sound = "fx-lamp-flame",
                    shot = {damage = 54, speed = 18, push = -5, fall = 22, guard = 16, effect = 23, hit_sound = "fx-lamp-flame",
                        sprite = {file = "fx-lamp-spark", w = 49, h = 33, rows = 3}}},
                {keys = "Da", kind = "blast", name = "Chimney", mp = 150, ahead = 82, damage = 120, push = 4, lift = -18, fall = 70, guard = 45, depth = 34,
                    width = 74, height = 140, wait = 3, hot = 3, windup = 7, recover = 9, cells = {"stoke", "stoke", "stamp", "stamp"}, sound = "fx-lamp-magma",
                    sprite = {file = "fx-lamp-magma", w = 99, h = 169, rows = 5}},
                last("Kiln Break", {kind = "blast", damage = 230, push = 18, lift = -11, fall = 70, guard = 50, depth = 110, width = 330, height = 110,
                    wait = 3, hot = 3, windup = 19, recover = 12, cells = {"glow", "glow2", "break", "break"}, sound = "fx-lamp-nova",
                    sprite = {file = "fx-lamp-nova", w = 359, h = 139, rows = 5}}),
                quick("Uj", "whisk", "Whisk", 60, 300), quick("Dj", "dunmore", "Dunmore", 0, 110), quick("Fj", "agate", "Agate", 80, 400),
            },
        },
        -- Speed: a jerboa with ears like sails and a tail longer than itself.
        whisk = {
            size = "standard", sheet = "full", lasting = true, arrive = {"arrive", "arrive2"},
            cells = {
                ["arrive"] = 40, ["arrive2"] = 41, ["tail-back"] = 42, ["tail"] = 43, ["tail-end"] = 44, ["set"] = 45, ["blur"] = 46, ["spin"] = 47,
                ["spin2"] = 48, ["spin3"] = 49, ["everywhere"] = 50, ["turn"] = 51, ["flicker"] = 52,
            },
            power = 0.68, haste = 1.4, guard = 24,
            speed = {walk = 7.5, walk_z = 3.6, run = 15.5, run_z = 2.4, jump = 17.5, jump_far = 14, dash = 10.5, dash_far = 22},
            blows = {light = {twice = true, push = 1, fall = 11, effect = 1}, heavy = {twice = true}},
            voice = {hit = "fx-lamp-nick"},
            run_attack = {kind = "rush", name = "Long Tail", mp = 0, speed = 20, beats = 10, damage = 20, push = 7, lift = -5, fall = 70, every = 40, reach = 58,
                height = 34, back = 30, low = true, cell = "tail-back", cells = {"tail", "tail", "tail", "tail-end"}, after = "tail-back", windup = 0, recover = 4,
                sound = "fx-lamp-zip"},
            moves = {
                {keys = "Fa", kind = "rush", name = "Ghost Miles", mp = 125, speed = 25, beats = 10, grind = 0.3, damage = 13, push = 2, fall = 1, every = 5,
                    reach = 44, back = 34, cell = "set", cells = {"blur"}, after = "set", windup = 2, recover = 4, effect = 1, sound = "fx-lamp-zip",
                    finish = {damage = 38, push = 11, lift = -7}, images = {every_beats = 2, damage = 9, push = 3, fall = 15, life = 16, shade = {file = "fx-lamp-shade"}}},
                {keys = "Da", kind = "vortex", name = "Dust Devil", mp = 150, ahead = 0, behind = true, seconds = 0.9, range = 210, depth = 80, pull = 7,
                    cell = "set", cells = {"spin", "spin2", "spin3"}, turn = 2, release = "spin", sound = "fx-lamp-gale",
                    sprite = {file = "fx-lamp-gale", w = 119, h = 139, rows = 4},
                    burst = {damage = 100, push = 7, lift = -16, fall = 70, guard = 40, depth = 60, width = 170, height = 100, wait = 2, sound = "fx-lamp-zip",
                        sprite = {file = "fx-lamp-gust", w = 199, h = 99, rows = 3}}},
                last("Nine Places at Once", {kind = "zips", passes = 6, beats = 5, speed = 34, damage = 14, every = 5, fall = 1, resist = 40, windup = 14,
                    cell = "set", cells = {"everywhere", "blur"}, after = "tail-end", sound = "fx-lamp-zip", image = {damage = 2, push = 0, fall = 1, life = 10, shade = {file = "fx-lamp-shade", first = 2}},
                    finish = {damage = 75, push = 15, lift = -10}}),
                quick("Fj", "calder", "Calder", 200, 700), quick("Dj", "dunmore", "Dunmore", 0, 110), quick("Uj", "agate", "Agate", 80, 400),
            },
        },
        -- Weight: a stag beetle on two legs, with four arms.
        dunmore = {
            size = "large", sheet = "full", lasting = true, arrive = {"arrive", "arrive2"},
            cells = {
                ["arrive"] = 40, ["arrive2"] = 41, ["horn-set"] = 42, ["horn"] = 43, ["arms-wide"] = 44, ["applause"] = 45, ["fists-up"] = 46,
                ["fists-down"] = 47, ["anvil-ready"] = 48, ["anvil-top"] = 49, ["anvil"] = 50, ["turn"] = 51, ["flicker"] = 52,
            },
            power = 1.8, guard = 80, brace = 70, girth = 1.15, block = {damage = 0.7, strain = 0.8},
            speed = {walk = 4, walk_z = 2.1, run = 8.4, run_z = 1.3, jump = 14.5, jump_far = 7, dash = 8.5, dash_far = 11},
            blows = {light = {push = 7, fall = 35, guard = 26}, heavy = {push = 19, fall = 70, guard = 50}},
            voice = {hit = "fx-lamp-bass", block = "fx-thud"},
            run_attack = {kind = "rush", name = "Horn First", mp = 0, speed = 13, beats = 9, damage = 60, push = 15, lift = -7, fall = 70, guard = 45, every = 40,
                reach = 46, back = 14, depth = 24, resist = 40, cell = "horn-set", cells = {"horn"}, after = "horn-set", windup = 1, recover = 9, sound = "fx-lamp-bass"},
            moves = {
                {keys = "Fa", kind = "clap", name = "Double Applause", mp = 150, windup = 9, recover = 10, cells = {"arms-wide", "applause"}, sound = "fx-lamp-clap",
                    wave = {damage = 95, push = 24, lift = -7, guard = 45, depth = 44, speed = 17, seconds = 0.55, clears = true, hit_sound = "fx-lamp-bass",
                        sprite = {file = "fx-lamp-clap", w = 89, h = 129, rows = 3}}},
                {keys = "Da", kind = "upheave", name = "Knock on the Floor", mp = 150, windup = 11, recover = 13, count = 3, ahead = 34, step = 66, between = 4, both = true,
                    cell = "fists-up", release = "fists-down", sound = "fx-lamp-quake",
                    debris = {damage = 72, push = 3, lift = -14, fall = 70, guard = 45, depth = 75, width = 84, height = 60, sound = "fx-lamp-bass",
                        sprite = {file = "fx-lamp-quake", w = 109, h = 79, rows = 4}}},
                last("The Anvil", {kind = "finisher", windup = 30, recover = 14, damage = 260, push = 20, lift = -12, reach = 92, height = 90, depth = 26,
                    cell = "anvil-ready", top = "anvil-top", release = "anvil", after = "anvil", sound = "fx-lamp-quake", pause = 7,
                    wave = {damage = 70, push = 16, lift = -9, guard = 60, depth = 80, speed = 13, seconds = 0.45, hit_sound = "fx-lamp-bass",
                        sprite = {file = "fx-lamp-slab", w = 119, h = 89, rows = 3}},
                    dust = {count = 3, sprite = {file = "fx-dustcloud", w = 119, h = 79, rows = 4}}}),
                quick("Fj", "calder", "Calder", 200, 700), quick("Uj", "whisk", "Whisk", 110, 420), quick("Dj", "agate", "Agate", 80, 400),
            },
        },
        -- Guard and the middle distance: a tortoise whose cracked shell is full of rose quartz.
        agate = {
            size = "standard", sheet = "full", lasting = true, arrive = {"arrive", "arrive2"},
            cells = {
                ["arrive"] = 40, ["arrive2"] = 41, ["lance-set"] = 42, ["lance"] = 43, ["volley-set"] = 44, ["volley"] = 45, ["prism-set"] = 46,
                ["prism"] = 47, ["hedge-up"] = 48, ["hedge-down"] = 49, ["cathedral"] = 50, ["turn"] = 51, ["flicker"] = 52,
            },
            power = 1.4, guard = 75, melee_reach = 1.25, block = {damage = 0.5, strain = 0.6},
            speed = {walk = 4.2, walk_z = 2.1, run = 8.7, run_z = 1.3, jump = 15, jump_far = 8, dash = 9, dash_far = 12},
            blows = {light = {effect = 1}, heavy = {effect = 1}},
            voice = {hit = "fx-lamp-chime", block = "fx-lamp-chime"},
            run_attack = {kind = "rush", name = "Lance Step", mp = 0, speed = 12, beats = 6, damage = 40, push = 14, lift = -5, fall = 60, every = 40, reach = 60,
                cell = "lance-set", cells = {"lance"}, after = "lance-set", windup = 1, recover = 7, effect = 1, sound = "fx-lamp-chime"},
            moves = {
                {keys = "Fa", kind = "burst", name = "Splinter Volley", mp = 100, shots = 5, between = 3, windup = 4, recover = 6, spread = 0.6, cell = "volley-set",
                    cells = {"volley"}, release = "volley-set", muzzle = {40, 44}, sound = "fx-lamp-chime",
                    shot = {damage = 27, speed = 21, push = 3, fall = 1, guard = 10, effect = 1, hit_sound = "fx-lamp-shatter",
                        sprite = {file = "fx-lamp-splinter", w = 39, h = 19, rows = 3}}},
                {keys = "Ua", kind = "prism", name = "Return to Sender", mp = 125, windup = 2, hold = 8, recover = 6, damage = 12, push = 16, fall = 30,
                    cells = {"prism-set", "prism"}, sound = "fx-lamp-chime", return_sound = "fx-lamp-shatter", x = 40, y = -42,
                    sprite = {file = "fx-lamp-prism", w = 59, h = 99, rows = 3}},
                {keys = "Da", kind = "upheave", name = "Quartz Hedge", mp = 150, windup = 9, recover = 11, count = 4, ahead = 52, step = 52, between = 3,
                    cell = "hedge-up", release = "hedge-down", sound = "fx-lamp-shatter",
                    debris = {damage = 58, push = 2, lift = -11, fall = 60, guard = 40, depth = 30, width = 62, height = 76, wait = 3, hot = 3, sound = "fx-lamp-chime",
                        sprite = {file = "fx-lamp-hedge", w = 79, h = 99, rows = 4}}},
                last("Cathedral", {kind = "upheave", windup = 24, recover = 24, count = 4, ahead = 66, step = 62, between = 4, cell = "cathedral", release = "hedge-down",
                    sound = "fx-lamp-shatter",
                    debris = {damage = 58, push = 1, lift = -9, fall = 60, guard = 70, depth = 95, width = 104, height = 130, wait = 4, hot = 3, every = 9,
                        sound = "fx-lamp-chime", sprite = {file = "fx-lamp-spire", w = 139, h = 159, rows = 4}}}),
                quick("Fj", "calder", "Calder", 200, 700), quick("Uj", "whisk", "Whisk", 110, 420), quick("Dj", "dunmore", "Dunmore", 0, 110),
            },
        },
    },
}

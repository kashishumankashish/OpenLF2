-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- The kinds of moves a config can name with `kind`. Each entry: function(kit, move) that returns its first frame.
-- A new kind only has to be added here.
local summon = require("multiverse-pack/lib/summon")
local blast = require("multiverse-pack/lib/blast")
local rush = require("multiverse-pack/lib/rush")
return {
    boomerang = require("multiverse-pack/lib/boomerang").build,
    teleport = require("multiverse-pack/lib/teleport").build,
    hazard = require("multiverse-pack/lib/hazard").build,
    turret = summon.turret,
    ally = summon.ally,
    transform = require("multiverse-pack/lib/transform").build,
    reach = require("multiverse-pack/lib/reach").build,
    rush = rush.build,
    flurry = function(kit, move)
        move.speed = move.speed or 0
        return rush.build(kit, move)
    end,
    leap = require("multiverse-pack/lib/leap").build,
    burst = require("multiverse-pack/lib/bolt").build,
    blast = blast.build,
    strikes = blast.strikes,
    lob = require("multiverse-pack/lib/lob").build,
    buff = require("multiverse-pack/lib/buff").build,
}

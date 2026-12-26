-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- The kinds of moves a config can name with `kind`. Each entry: function(kit, move) that returns its first frame.
-- A new kind only has to be added here.
local summon = require("multiverse-pack/lib/summon")
local blast = require("multiverse-pack/lib/blast")
local drink = require("multiverse-pack/lib/drink")
local rush = require("multiverse-pack/lib/rush")
local shift = require("multiverse-pack/lib/shift")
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
    assist = require("multiverse-pack/lib/assist").build,
    drop = require("multiverse-pack/lib/drop").build,
    channel = require("multiverse-pack/lib/channel").build,
    swing = require("multiverse-pack/lib/swing").build,
    drink = drink.build,
    by_mp = drink.by_mp,
    buff = require("multiverse-pack/lib/buff").build,
    combo = require("multiverse-pack/lib/combo").build,
    grip = require("multiverse-pack/lib/grip").build,
    vortex = require("multiverse-pack/lib/vortex").build,
    barrage = require("multiverse-pack/lib/barrage").build,
    upheave = require("multiverse-pack/lib/upheave").build,
    hops = require("multiverse-pack/lib/hops").build,
    finisher = require("multiverse-pack/lib/finisher").build,
    shift = shift.build,
    finale = shift.finale,
    roll = require("multiverse-pack/lib/roll").build,
    zips = require("multiverse-pack/lib/zips").build,
    prism = require("multiverse-pack/lib/prism").build,
    clap = require("multiverse-pack/lib/clap").build,
    peal = require("multiverse-pack/lib/peal").build,
    swap = require("multiverse-pack/lib/swap").build,
    overload = require("multiverse-pack/lib/overload").build,
}

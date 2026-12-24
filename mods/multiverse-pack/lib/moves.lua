-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- The kinds of moves a config can name with `kind`. Each entry: function(kit, move) that returns its first frame.
-- A new kind only has to be added here.
local summon = require("multiverse-pack/lib/summon")
return {
    boomerang = require("multiverse-pack/lib/boomerang").build,
    teleport = require("multiverse-pack/lib/teleport").build,
    hazard = require("multiverse-pack/lib/hazard").build,
    turret = summon.turret,
    ally = summon.ally,
    transform = require("multiverse-pack/lib/transform").build,
    reach = require("multiverse-pack/lib/reach").build,
}

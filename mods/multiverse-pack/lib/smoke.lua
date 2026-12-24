-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- A puff of smoke where something appears or goes.
local data = require("multiverse-pack/lib/data")
local world = require("multiverse-pack/lib/world")
local smoke = {}
local picture = {file = "fx-puff", w = 79, h = 79, columns = 1, rows = 4}

function smoke.object()
    local list = {}
    for cell = 0, 3 do list[#list + 1] = {picture = cell, state = 3005, wait = 2, center = {39, 72}} end
    return data.object("Smoke", picture, (data.sequence(0, list, 1000)))
end

function smoke.at(match, value, sound)
    world.spawn(match, value, require("multiverse-pack/registry").smoke_id(), {z = 2})
    world.sound(match, value, sound)
end

return smoke

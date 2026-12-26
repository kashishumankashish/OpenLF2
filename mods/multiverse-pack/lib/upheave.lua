-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Upheave: strikes the ground, and pieces of it burst up one after the other in front of him and throw whoever stands there
-- into the air.
--   keys, mp, name, cell = "power", release = "crouch", windup = 12, recover = 14
--   count = 3, ahead = 50, step = 60, between = 3      how many, where the first one is, how far apart, frames between them
--   both = true      also behind him
--   debris = {sprite =, damage =, lift = -15, depth = 40, ...}     one of them, see lib/blast.lua
--   cutin = {file, w, h, rows}       see lib/cutin.lua
local blast = require("multiverse-pack/lib/blast")
local cutin = require("multiverse-pack/lib/cutin")
local world = require("multiverse-pack/lib/world")
local upheave = {}

function upheave.build(kit, move)
    local object = blast.object(kit, "debris", move.debris)
    local face = cutin.object(kit, move)
    local windup = cutin.frames(face, {cell = move.cell or "power", mp = move.mp}, move.windup or 12)
    local list = {}
    for index, frame in ipairs(windup) do list[index] = frame end
    list[#list + 1] = {cell = move.release or "crouch", wait = move.recover or 14, event = function(match, value)
        world.sound(match, value, move.sound or "fx-boom")
        for number = 0, (move.count or 3) - 1 do
            local x, delay = (move.ahead or 50) + number * (move.step or 60), number * (move.between or 3)
            blast.at(match, value, object, {x = x, delay = delay})
            if move.both then blast.at(match, value, object, {x = -x, delay = delay}) end
        end
    end}
    local first = kit:frames(list)
    cutin.show_in(face, first, #windup)
    return first
end

return upheave

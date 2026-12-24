-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Drink: stands still for a moment and gets MP back, a gulp at a time.
--   keys, name, gain = 200, gulps = 5, wait = 4 (frames of each gulp, less one)
--   cell = "guard", sound = "fx-gulp"
--   cells = {...}    shown in turn while he gulps, instead of `cell`
--
-- kind = "by_mp": one of two moves, depending on how much MP he has.
--   keys, name, below = 0.8          share of the full 500
--   low = {kind = ...}, high = {kind = ...}      any two other kinds, without keys; the MP of the one he does are taken
local world = require("multiverse-pack/lib/world")
local drink = {}
local full = 500

function drink.build(kit, move)
    local cells = move.cells or {move.cell or "guard"}
    local gulps, frames = move.gulps or 5, {{cell = cells[1], wait = 3, mp = move.mp}}
    for gulp = 1, gulps do
        frames[#frames + 1] = {cell = cells[gulp % #cells + 1], wait = move.wait or 4, event = function(match, value)
            value.mp = math.max(value.mp, math.min(full, value.mp + math.floor((move.gain or 200) / gulps)))
            world.sound(match, value, move.sound or "fx-gulp")
        end}
    end
    frames[#frames + 1] = {cell = "idle", wait = 3}
    return kit:frames(frames)
end

function drink.by_mp(kit, move)
    local moves = require("multiverse-pack/lib/moves")
    local starts, costs = {}, {}
    for _, name in ipairs({"low", "high"}) do
        local part = {}
        for key, value in pairs(move[name]) do part[key] = value end
        part.id, part.name = move.id, part.name or move.name
        costs[name], part.mp = part.mp or 0, nil
        starts[name] = assert(moves[part.kind], move.name .. ": unknown kind")(kit, part)
    end
    return kit:frames({{cell = move.cell or "guard", wait = 1, event = function(match, value)
        local name = value.mp < full * (move.below or 0.8) and "low" or "high"
        if value.mp < costs[name] then name = "low" end
        value.mp = value.mp - costs[name]
        world.show(value, starts[name])
    end}})
end

return drink

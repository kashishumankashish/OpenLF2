-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Clap: sends one wide wave down the lane that throws everyone back.
--   keys, mp, name, cells = {"power", "cast"}, windup = 7, recover = 9, sound
--   wave = {...}     see lib/finisher.lua; clears = true: enemy shots burst on it
--   ahead = 40       where it starts
local finisher = require("multiverse-pack/lib/finisher")
local world = require("multiverse-pack/lib/world")
local clap = {}

function clap.build(kit, move)
    local wave, cells = finisher.wave(kit, move.wave), move.cells or {"power", "cast"}
    return kit:frames({
        {cell = cells[1], wait = move.windup or 7, mp = move.mp},
        {cell = cells[2], wait = move.recover or 9, event = function(match, value)
            world.spawn(match, value, wave.id, {x = (move.ahead or 40) * kit.scale, y = -value.y, frame = 1})
            world.sound(match, value, move.sound or "fx-boom")
        end},
        {cell = move.after or cells[2], wait = 3},
    })
end

return clap

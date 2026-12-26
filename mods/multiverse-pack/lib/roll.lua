-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Roll: tucks in and rolls out of the way. Nothing can hit him while he rolls, but he can be hit as he starts and gets up.
--   keys, mp = 0, name
--   way = "ahead"    down the lane; "across": to the side of the stage with more room
--   speed = 11, beats = 6      pixels a frame, and how many steps of two frames
--   cells = {15, 16, 17}, cell = "crouch", after = "crouch", recover = 5
local world = require("multiverse-pack/lib/world")
local roll = {}

function roll.build(kit, move)
    local cells, speed, across = move.cells or {15, 16, 17}, move.speed or 11, move.way == "across"
    local list = {{cell = move.cell or "crouch", wait = 1, mp = move.mp, event = function(match, value, memory)
        local zone = match.stage.zboundary
        memory.side = value.z * 2 < (zone[1] or 0) + (zone[2] or 0) and 1 or -1
        world.sound(match, value, move.sound or "fx-throw")
    end}}
    for beat = 1, move.beats or 6 do
        list[#list + 1] = {cell = cells[(beat - 1) % #cells + 1], wait = 1, untouched = true, tick = function(_, value, memory)
            if across then value.vx, value.vz = 0.0, memory.side * speed * 0.7
            else value.vx, value.vz = world.direction(value) * speed + 0.0, 0.0 end
        end}
    end
    list[#list + 1] = {cell = move.after or "crouch", wait = move.recover or 5, event = function(_, value)
        value.vx, value.vz = value.vx * 0.3, 0.0
    end}
    return kit:frames(list)
end

return roll

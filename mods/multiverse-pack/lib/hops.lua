-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Hops: a very fast zigzag. Where he was, pictures of him stay for a moment and hurt whoever runs into them. He can be hit all
-- the way, and stands still for a moment at the end.
--   keys, mp, name
--   way = "ahead"    down the lane, weaving up and down the stage; "across": over to the side of the stage with more room,
--                    weaving forward and back
--   legs = 4, beats = 4, speed = 17, sway = 6     how many turns, frames each takes, how fast along his way and to the sides
--   cell = "dash", windup = 5, recover = 12
--   image = {damage = 12, push = 4, fall = 25, guard = 12, life = 14, reach = 20}     what stays behind
--   cutin = {file, w, h, rows}       see lib/cutin.lua
-- image.shade = {file, first}: not his own picture, but the two at `first` of this file in turn, each as large as his cells
local cutin = require("multiverse-pack/lib/cutin")
local data = require("multiverse-pack/lib/data")
local world = require("multiverse-pack/lib/world")
local hops = {}

-- Pictures of him in this cell that stay behind and hurt. lib/rush.lua and lib/zips.lua leave them too.
function hops.image(kit, move, image, cell)
    local half, life = (image.reach or 20) * kit.scale, image.life or 14
    local list, shade = {}, image.shade
    for beat = 1, life do -- there in one frame, not in the next: as good as see-through
        local picture = shade and (shade.first or 0) + math.floor(beat / 2) % 2 or kit.layout.cell(cell)
        list[beat] = {picture = beat % 2 == 1 and picture or -1, state = 3005, wait = 0, center = kit.center,
            hits_with = {{box = {-half, -60 * kit.scale, half * 2, 58 * kit.scale}, damage = image.damage or 12, push = image.push or 4,
                fall = image.fall or 25, guard = image.guard or 12, rest = 30}}}
    end
    return kit:object("image", data.object(move.name .. " image", {file = shade and shade.file or kit.sheet, w = kit.cell, h = kit.cell,
        columns = shade and 1 or kit.layout.columns, rows = shade and (shade.first or 0) + 2 or kit.layout.rows}, (data.sequence(1, list, 1000)), {}, move.hit_sound))
end

function hops.build(kit, move)
    local cell = move.cell or "dash"
    local object = hops.image(kit, move, move.image or {}, cell)
    local face = cutin.object(kit, move)
    local frames = cutin.frames(face, {cell = move.start or cell, mp = move.mp}, move.windup or 5)
    local parts, across = #frames, move.way == "across"
    local speed, sway = move.speed or 17, move.sway or 6
    for leg = 1, move.legs or 4 do
        local side = leg % 2 == 1 and 1 or -1
        frames[#frames + 1] = {cell = cell, wait = (move.beats or 4) - 1,
            event = function(match, value, memory)
                if leg == 1 then
                    local zone = match.stage.zboundary
                    memory.side = value.z * 2 < (zone[1] or 0) + (zone[2] or 0) and 1 or -1
                end
                world.spawn(match, value, object.id, {frame = 1, z = -1})
                world.sound(match, value, move.sound or "fx-throw")
            end,
            tick = function(_, value, memory)
                if across then value.vx, value.vz = world.direction(value) * side * speed + 0.0, memory.side * sway + 0.0
                else value.vx, value.vz = world.direction(value) * speed + 0.0, (memory.side or 1) * side * sway + 0.0 end
            end}
    end
    frames[#frames + 1] = {cell = move.after or "crouch", wait = move.recover or 12, event = function(match, value)
        world.spawn(match, value, object.id, {frame = 1, z = -1})
        value.vx, value.vz = value.vx * 0.2, 0.0
    end}
    local first = kit:frames(frames)
    cutin.show_in(face, first, parts)
    return first
end

return hops

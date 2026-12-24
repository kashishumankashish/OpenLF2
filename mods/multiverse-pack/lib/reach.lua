-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Reach: a punch or kick with a limb that shoots out far across the screen and snaps back.
--   keys, mp, name, damage, push, lift, fall, guard, depth
--   height = 36      how high above the ground
--   limb = {file, w, h, rows}     three cells below each other: a third, two thirds, full length, starting at the left
--                                 edge. The full width is the reach.
--   cell = "guard", stretch = "punch"
--   step = 0         speed of a small step forward at the start
local data = require("multiverse-pack/lib/data")
local world = require("multiverse-pack/lib/world")
local reach = {}

function reach.build(kit, move)
    local limb = move.limb or {file = "fx-rope", w = 199, h = 19, rows = 3}
    local height = (move.height or 36) * kit.scale
    local start = (move.start or 12) * kit.scale
    local lengths = {1, 2, 3, 3, 2, 1}
    local shown = {} -- frame of the fighter -> frame of the limb

    -- The limb belongs to the fighter: it follows him, and goes when he leaves the move, for example when he is hit.
    local function follow(match, value, memory)
        local caster = memory.caster
        local frame = world.alive(match, caster) and caster.record.data.pack.move_frames[caster.frame] == move.id
            and shown[caster.frame]
        if not frame then return world.remove(value) end
        value.facing = caster.facing
        value.x, value.y, value.z = caster.x + world.direction(caster) * start, caster.y - height, caster.z + 1
        if value.frame ~= frame then world.show(value, frame) end
    end
    local pictures = {}
    for cell = 0, 2 do
        pictures[cell + 1] = data.frame({picture = cell, state = 3005, wait = 90, next = cell + 1,
            center = {0, math.floor(limb.h / 2)}})
    end
    local object = kit:object("limb", data.object(move.name, limb, pictures, {follow}))

    local frames = {{cell = move.cell or "guard", wait = move.windup or 3, mp = move.mp}}
    for index, length in ipairs(lengths) do
        local frame = {cell = move.stretch or "punch", wait = (index == 3 or index == 4) and 1 or 0}
        if index == 1 then
            frame.dvx = move.step or 0
            frame.event = function(match, value)
                world.spawn(match, value, object.id, {x = start, y = -height, frame = 1})
                world.sound(match, value, move.sound or "fx-stretch")
            end
        end
        if index <= 4 then
            frame.hits_with = {{box = {-10, -height - limb.h * 0.6 - 4, start + 10 + limb.w * length / 3, limb.h * 1.2 + 8},
                damage = move.damage or 40, push = move.push or 8, lift = move.lift or 0, fall = move.fall or 40,
                guard = move.guard or 30, depth = move.depth or 16, rest = 25}}
        end
        frames[#frames + 1] = frame
    end
    frames[#frames + 1] = {cell = move.cell or "guard", wait = move.recover or 4}
    local first = kit:frames(frames)
    for index, length in ipairs(lengths) do shown[first + index] = length end
    return first
end

return reach

-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Reach: a punch or kick with a limb that shoots out far across the screen and snaps back.
--   keys, mp, name, damage, push, lift, fall, guard, depth
--   height = 36      how high above the ground
--   limb = {file, w, h, rows}     three cells below each other: a third, two thirds, full length, starting at the left
--                                 edge. The full width is the reach.
--   cell = "guard", stretch = "punch"
--   hold = 1         beats it stays at full length; every = 25: frames until it can hit the same enemy again
--   effect           see data.attack
--   step = 0         speed of a small step forward at the start
local attach = require("multiverse-pack/lib/attach")
local world = require("multiverse-pack/lib/world")
local reach = {}

function reach.build(kit, move)
    local limb = move.limb or {file = "fx-wing", w = 379, h = 29, rows = 3}
    local height = (move.height or 36) * kit.scale
    local start = (move.start or 12) * kit.scale
    local lengths, full = {1, 2, 3}, 3 + (move.hold or 1)
    for _ = 1, move.hold or 1 do lengths[#lengths + 1] = 3 end
    lengths[#lengths + 1], lengths[#lengths + 2] = 2, 1
    -- The limb belongs to the fighter: it follows him, and goes when he leaves the move, for example when he is hit.
    local shown = {}
    local held = {x = start, y = -height, from_left = true}
    local object = attach.object(kit, "limb", move.name, limb, move.id, shown, held)

    local frames = {{cell = move.cell or "guard", wait = move.windup or 3, mp = move.mp}}
    for index, length in ipairs(lengths) do
        local frame = {cell = move.stretch or "punch", wait = length == 3 and 1 or 0}
        if index == 1 then
            frame.dvx = move.step or 0
            frame.event = function(match, value)
                attach.show(match, value, object, held)
                world.sound(match, value, move.sound or "fx-stretch")
            end
        end
        if index <= full then
            frame.hits_with = {{box = {-10, -height - limb.h * 0.6 - 4, start + 10 + limb.w * length / 3, limb.h * 1.2 + 8},
                damage = move.damage or 40, push = move.push or 8, lift = move.lift or 0, fall = move.fall or 40,
                guard = move.guard or 30, depth = move.depth or 16, rest = move.every or 25, effect = move.effect}}
        end
        frames[#frames + 1] = frame
    end
    frames[#frames + 1] = {cell = move.cell or "guard", wait = move.recover or 4}
    local first = kit:frames(frames)
    for index, length in ipairs(lengths) do shown[first + index] = length - 1 end
    return first
end

return reach

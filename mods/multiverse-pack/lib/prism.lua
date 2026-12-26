-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Prism: a shield in front of him that sends enemy shots back where they came from and pushes away whoever runs into it.
-- Behind it he can be hit as always.
--   keys, mp, name
--   sprite = {file, w, h, rows}, x = 34, y = -40       the shield, its cells in turn
--   cells = {"guard", "cast"}, windup = 2, hold = 7, recover = 5       the shield stays for `hold` frames of each of its cells
--   reach = 62, height = 78, depth = 24       how far it covers
--   damage = 10, push = 15, fall = 30         for whoever runs into it
--   resist = 30      percent of the damage that gets through from the front and back while he holds it, without stopping him
-- Shots of the original fighters turn round by the game's own rule: a blow on them starts their frame 30, which throws a new
-- one back. The pack's shots only burst in that frame, so those are turned round here.
local attach = require("multiverse-pack/lib/attach")
local constants = require("base/game/constants")
local world = require("multiverse-pack/lib/world")
local prism = {}
local states = constants.frame_states
local rebounding = constants.ball_frames.rebounding

local function send_back(match, value, move, kit)
    local direction, sent = world.direction(value), false
    for index = 0, constants.item_slots - 1 do
        local other = match.items[index]
        if other and other.team ~= value.team and other.record.kind == constants.record_kinds.ball
            and world.state(other) == states.flying_ball and other.record.frame(rebounding).opoint.kind == 0 then
            local ahead = (other.x - value.x) * direction
            if ahead >= -10 and ahead <= (move.reach or 62) * kit.scale + math.abs(other.vx) and math.abs(other.z - value.z) <= (move.depth or 24)
                and other.y >= value.y - (move.height or 78) * kit.scale - 10 and other.vx * direction <= 0 then
                other.team, other.owner, other.hp = value.team, value.owner, constants.points.full
                other.facing, other.vx, other.vz = 1 - other.facing, -other.vx, 0.0
                local memory = world.memory(other)
                memory.age, memory.caster = 0, value
                world.forget_hits(match, index)
                sent = true
            end
        end
    end
    if sent then world.sound(match, value, move.return_sound or "fx-clank") end
end

function prism.build(kit, move)
    local cells, sprite = move.cells or {"guard", "cast"}, move.sprite
    local reach, high = (move.reach or 62) * kit.scale, (move.height or 78) * kit.scale
    local shown, held = {}, {x = (move.x or 34) * kit.scale, y = (move.y or -40) * kit.scale}
    local shield = attach.object(kit, "shield", move.name, sprite, move.id, shown, held)
    local list = {{cell = cells[1], wait = move.windup or 2, mp = move.mp}}
    for cell = 1, sprite.rows do
        list[#list + 1] = {cell = cells[2], wait = (move.hold or 7) - 1, resist = move.resist or 30,
            tick = function(match, value) send_back(match, value, move, kit) end,
            hits_with = {{box = {4, -high, reach - 4, high}, damage = move.damage or 10, push = move.push or 15, fall = move.fall or 30,
                guard = move.guard or 20, depth = move.depth or 24, rest = 14}},
            event = cell == 1 and function(match, value)
                attach.show(match, value, shield, held)
                world.sound(match, value, move.sound or "fx-clank")
            end or nil}
    end
    list[#list + 1] = {cell = move.after or cells[1], wait = move.recover or 5}
    local first = kit:frames(list)
    for cell = 1, sprite.rows do shown[first + cell] = cell - 1 end
    return first
end

return prism

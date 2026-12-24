-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Grip: holds one enemy in place for a moment, then lets go with a blow. Snares, stuns, stares and telekinesis.
--   seconds = 1      how long he is held; being hit by anyone ends it at once
--   lift = 0         pulls him this many pixels off the ground and slams him down at the end
--   sprite = {file, w, h, rows}      around him, its cells in turn; y = 0: pixels above his feet
--   blow = {...}     what comes at the end, see lib/blast.lua; nothing: he is just free again
--
-- kind = "grip": takes the nearest enemy in front.
--   keys, mp, name, range = 220, around = false (behind him too), depth = 60
--   cell = "guard", release = "cast", recover = 6
local blast = require("multiverse-pack/lib/blast")
local constants = require("base/game/constants")
local data = require("multiverse-pack/lib/data")
local world = require("multiverse-pack/lib/world")
local grip = {}
local states = constants.frame_states
local dizzy, last_dizzy = 226, 229 -- the common frames of standing helpless
local fits = {[states.standing] = true, [states.walking] = true, [states.running] = true, [states.attacking] = true,
    [states.defending] = true, [states.broken_defend] = true, [states.injured] = true, [states.dizzy] = true}
local slam = 4

local function can_hold(enemy) return enemy.y > -4 and fits[world.state(enemy)] end

function grip.object(kit, name, settings)
    local sprite, life = settings.sprite, math.floor((settings.seconds or 1) * 30)
    local blow = settings.blow and blast.object(kit, name .. "-blow", settings.blow)
    local lift = settings.lift or 0
    local function hold(match, value, memory)
        local target = memory.target
        if not world.alive(match, target) or world.memory(target).held_by ~= value then return world.remove(value) end
        local held = world.memory(target)
        -- Somebody hit him out of it.
        if memory.age > 1 and (target.frame < dizzy or target.frame > last_dizzy) then
            held.held_by = nil
            return world.remove(value)
        end
        -- Before he would come to himself, it starts over.
        if memory.age <= 1 or target.frame == last_dizzy then world.show(target, dizzy) end
        target.vx, target.vy, target.vz = 0.0, 0.0, 0.0
        if lift > 0 then
            local up = math.min(1, memory.age / 8)
            if memory.age > life - slam then up = math.max(0, (life - memory.age) / slam) end
            target.y = -lift * up + 0.0
        end
        value.x, value.y, value.z = target.x, target.y - (settings.y or 0), target.z + 1
        if memory.age < life then return end
        held.held_by, target.y = nil, 0.0
        if blow then blast.at(match, value, blow, {y = -value.y}) else world.show(target, 0) end
        world.remove(value)
    end
    local list = {}
    for cell = 0, sprite.rows - 1 do
        list[cell + 1] = {picture = cell, state = 3005, wait = 2, center = {math.floor(sprite.w / 2), sprite.h - 3}}
    end
    return kit:object(name, data.object(settings.name or name, sprite, (data.sequence(1, list, 1)), {hold}))
end

-- Takes hold of `enemy`; returns whether that was possible. One who is held already stays with the first.
function grip.on(match, value, object, enemy)
    local memory = world.memory(enemy)
    if not can_hold(enemy) or world.present(match, memory.held_by) then return false end
    local thing = world.spawn(match, value, object.id, {x = (enemy.x - value.x) * world.direction(value),
        y = enemy.y - value.y, z = enemy.z - value.z + 1, frame = 1})
    if not thing then return false end
    world.memory(thing).target, memory.held_by = enemy, thing
    return true
end

function grip.build(kit, move)
    local object = grip.object(kit, "grip", move)
    return kit:frames({
        {cell = move.cell or "guard", wait = move.windup or 4, mp = move.mp},
        {cell = move.release or "cast", wait = move.recover or 6, event = function(match, value)
            world.sound(match, value, move.sound or "fx-puff")
            for _, enemy in ipairs(world.nearest_enemies(match, value, move.range or 220, 8)) do
                local ahead = (enemy.x - value.x) * world.direction(value)
                if (move.around or ahead >= -10) and math.abs(enemy.z - value.z) <= (move.depth or 60)
                   and grip.on(match, value, object, enemy) then return end
            end
        end},
        {cell = move.release or "cast", wait = 4},
    })
end

return grip

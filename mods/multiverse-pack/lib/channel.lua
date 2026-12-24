-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Channel: stands still for a while, and any hit breaks it off. Whoever gets through it marks the nearest enemy, who
-- clutches his chest and a moment later takes a blow that no guard stops.
--   keys, mp, name
--   seconds = 2.5    how long it takes
--   range = 700      how far away the enemy may be
--   delay = 24       frames from the mark to the blow
--   damage = 180
--   finish_below = 0.35      below this share of his health the blow is deadly
--   sprite = {file, w, h, rows}      the mark above his head, its cells in turn
--   blow = {sprite = ...}            the picture of the blow and more, see lib/blast.lua
--   aura = {file, w, h, rows}        a picture around the fighter while he is at it
--   cells = {"guard", "cast"}
local attach = require("multiverse-pack/lib/attach")
local blast = require("multiverse-pack/lib/blast")
local constants = require("base/game/constants")
local data = require("multiverse-pack/lib/data")
local world = require("multiverse-pack/lib/world")
local channel = {}
local states = constants.frame_states
local dizzy = 226 -- the first frame of standing helpless
local fits = {[states.standing] = true, [states.walking] = true, [states.running] = true, [states.attacking] = true,
    [states.defending] = true}

function channel.build(kit, move)
    local function blow(name, damage)
        local settings = data.copy(move.blow)
        settings.damage, settings.guard, settings.fall = damage, 100, 70
        settings.width, settings.depth = settings.width or 44, 12
        return blast.object(kit, name, settings)
    end
    local hard, deadly = blow("blow", move.damage or 180), blow("deadly", 900)
    local sprite = move.sprite
    local function strike(match, value, memory)
        local target = memory.target
        if not world.alive(match, target) or memory.age > 240 then return world.remove(value) end
        value.x, value.y, value.z = target.x, target.y - 84, target.z + 1
        value.vx, value.vy, value.vz = 0.0, 0.0, 0.0
        -- Whoever lies on the ground or blinks cannot be hit: wait until he is up again.
        if memory.age < (move.delay or 24) or target.blink ~= 0 or world.state(target) == states.lying then return end
        local share = target.hp / math.max(1, target.max_hp)
        blast.at(match, value, share < (move.finish_below or 0.35) and deadly or hard, {y = 84})
        world.remove(value)
    end
    local list = {}
    for cell = 0, sprite.rows - 1 do
        list[cell + 1] = {picture = cell, state = 3005, wait = 3, center = {math.floor(sprite.w / 2), sprite.h}}
    end
    local mark = kit:object("mark", data.object(move.name, sprite, (data.sequence(1, list, 1)), {strike}))

    local shown, around = {}, {y = -34 * kit.scale}
    local aura = move.aura and attach.object(kit, "aura", move.name .. " aura", move.aura, move.id, shown, around)
    local cells, steps = move.cells or {"guard", "cast"}, math.floor((move.seconds or 2.5) * 30 / 5)
    local frames = {{cell = cells[1], wait = 2, mp = move.mp}}
    for step = 1, steps do
        frames[#frames + 1] = {cell = cells[(step - 1) % #cells + 1], wait = 4, event = function(match, value)
            if step == 1 and aura then attach.show(match, value, aura, around) end
            if step % 3 == 1 then world.sound(match, value, move.sound or "fx-puff") end
        end}
    end
    frames[#frames + 1] = {cell = move.release or "power", wait = 10, event = function(match, value)
        local enemy = world.nearest_enemy(match, value, move.range or 700)
        world.sound(match, value, "fx-thunder")
        if not enemy then return end
        local thing = world.spawn(match, value, mark.id, {x = (enemy.x - value.x) * world.direction(value),
            y = enemy.y - value.y - 84, z = enemy.z - value.z + 1, frame = 1})
        if not thing then return end
        world.memory(thing).target = enemy
        if enemy.y == 0 and fits[world.state(enemy)] then
            world.show(enemy, dizzy)
            enemy.vx = 0.0
        end
    end}
    local first = kit:frames(frames)
    for step = 1, steps do shown[first + step] = (step - 1) % (move.aura and move.aura.rows or 1) end
    return first
end

return channel

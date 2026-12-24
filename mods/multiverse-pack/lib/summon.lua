-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Two kinds of help that go away by themselves.
--
-- kind = "turret": stands still and shoots at the nearest enemy. One hit from an enemy breaks it.
--   seconds = 8, every = 24 (frames between shots), range = 420, limit = 1
--   shot = {damage = 14, speed = 13, push = 2, fall = 16, sprite = {file, w, h, rows}}     cells: two in flight, burst
--   sprite = {file, w, h, rows}      cells: waiting (two), shooting, broken
-- kind = "ally": another fighter of the pack, played by the computer on the same team.
--   fighter = name of its file in fighters/, seconds = 10, hp = 120, limit = 1
local data = require("multiverse-pack/lib/data")
local world = require("multiverse-pack/lib/world")
local smoke = require("multiverse-pack/lib/smoke")
local constants = require("base/game/constants")
local states = constants.frame_states
local summon = {}

local function cast(kit, move, event)
    return kit:frames({
        {cell = move.cell or "crouch", wait = 3, mp = move.mp},
        {cell = move.release or "cast", wait = 4, event = event},
        {cell = move.release or "cast", wait = 4},
    })
end

function summon.turret(kit, move)
    local shot = move.shot or {}
    local bolt = shot.sprite or {file = "fx-ember", w = 29, h = 19, rows = 3}
    local bolt_center = {math.floor(bolt.w / 2), math.floor(bolt.h / 2)}
    local flying = {}
    for cell = 0, 1 do
        flying[cell] = data.frame({picture = cell, state = 3000, wait = 1, next = 1, center = bolt_center,
            hits = {a = 12, d = 20}, body = {-bolt.w * 0.3, -bolt.h * 0.4, bolt.w * 0.6, bolt.h * 0.8},
            hits_with = {{box = {-bolt.w * 0.4, -bolt.h * 0.45, bolt.w * 0.9, bolt.h * 0.9}, damage = shot.damage or 14,
                push = shot.push or 2, fall = shot.fall or 16, guard = 10, rest = 12}}})
    end
    for _, struck in ipairs({{10, 3001}, {20, 3002}, {30, 3003}, {40, 3004}}) do
        flying[struck[1]] = data.frame({picture = 2, state = struck[2], wait = 4, next = 1000, center = bolt_center})
    end
    local bolt_object = kit:object("shot", data.object(move.name .. " shot", bolt, flying))

    local sprite = move.sprite or {file = "fx-stove", w = 59, h = 59, rows = 4}
    local center, life = {math.floor(sprite.w / 2), sprite.h - 3}, math.floor((move.seconds or 8) * 30)
    local body = {-sprite.w * 0.3, -sprite.h * 0.75, sprite.w * 0.6, sprite.h * 0.75}
    local muzzle, speed = sprite.h * 0.45, shot.speed or 13
    local function fire(match, value, memory)
        local enemy = world.nearest_enemy(match, value, move.range or 420)
        if not enemy then return end
        local steps = math.max(1, math.abs(enemy.x - value.x) / speed)
        world.spawn(match, value, bolt_object.id, {x = sprite.w * 0.4, y = -muzzle, vx = speed,
            vz = math.max(-3, math.min(3, (enemy.z - value.z) / steps)),
            vy = math.max(-4, math.min(4, (enemy.y - 30 + muzzle) / steps))})
        world.sound(match, value, move.shot_sound or "fx-shot")
        memory.next_shot = memory.age + (move.every or 24)
    end
    local function watch(match, value, memory)
        if value.frame >= 10 then return end -- broken
        if memory.age >= life or not world.alive(match, memory.caster) then
            smoke.at(match, value, "fx-puff")
            return world.remove(value)
        end
        local enemy = world.nearest_enemy(match, value, move.range or 420)
        if not enemy then return end
        value.facing = enemy.x >= value.x and 0 or 1
        if value.frame < 5 and memory.age >= (memory.next_shot or 15) then world.show(value, 5) end
    end
    local frames = data.sequence(1, {{picture = 0, state = 3002, wait = 7, center = center, body = body},
        {picture = 1, state = 3002, wait = 7, center = center, body = body}}, 1)
    frames[5] = data.frame({picture = 2, state = 3002, wait = 5, next = 1, center = center, body = body, event = fire})
    for _, struck in ipairs({10, 20, 30, 40}) do
        frames[struck] = data.frame({picture = 3, state = 3004, wait = 14, next = 1000, center = center,
            event = function(match, value) smoke.at(match, value, "fx-hit") end})
    end
    local object = kit:object("turret", data.object(move.name, sprite, frames, {watch}))

    return cast(kit, move, function(match, value, memory)
        local turret = world.spawn(match, value, object.id, {x = move.ahead or 52, frame = 1})
        kit.keep(match, memory, move.id, turret, move.limit or 1, world.remove)
        if turret then smoke.at(match, turret, move.sound or "fx-puff") end
    end)
end

-- Leaves the match without taking anything along.
local function dismiss(match, value)
    if value.weapon > 0 then
        local held = match.items[value.held_item]
        if held then
            held.weapon, held.frame, held.vy = constants.weapon_holder_codes.none, 0, -1.0
        end
        value.weapon = constants.weapon_holder_codes.none
    end
    smoke.at(match, value, "fx-puff")
    world.remove(value)
end

-- Runs for every fighter of the pack; only one that was summoned has an end.
function summon.ally_tick(match, value, memory)
    if not memory.leaves_at or value.hp <= 0 then return end
    local state = world.state(value)
    if memory.age < memory.leaves_at and world.alive(match, memory.caster) then
        -- The computer stops at 60 pixels, too far for short arms: go the rest of the way.
        if state == states.standing or state == states.walking then
            local enemy = world.nearest_enemy(match, value, 100)
            if enemy and math.abs(enemy.x - value.x) > 30 * value.record.data.pack.scale and value.y == 0 then
                value.vx = enemy.x > value.x and 4.0 or -4.0
                value.facing = value.vx > 0 and 0 or 1
            end
        end
        return
    end
    if state ~= states.catching and state ~= states.caught then dismiss(match, value) end -- not out of a hold
end

function summon.ally(kit, move)
    return cast(kit, move, function(match, value, memory)
        local id = require("multiverse-pack/registry").fighter_id(move.fighter)
        local ally = world.spawn(match, value, id, {x = move.ahead or 50, z = 2})
        if not ally then return end
        ally.hp, ally.dark_hp, ally.max_hp = move.hp or 120, move.hp or 120, move.hp or 120
        ally.follow, ally.blink, ally.human = world.index(match, value), 20, false
        world.memory(ally).leaves_at = math.floor((move.seconds or 10) * 30)
        kit.keep(match, memory, move.id, ally, move.limit or 1, function(old) world.memory(old).leaves_at = 0 end)
        smoke.at(match, ally, move.sound or "fx-puff")
    end)
end

return summon

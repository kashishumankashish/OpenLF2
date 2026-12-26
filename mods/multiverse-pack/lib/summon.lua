-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Two kinds of help that go away by themselves.
--
-- kind = "turret": stands still and shoots at the nearest enemy. One hit from an enemy breaks it.
--   seconds = 8, every = 24 (frames between shots), range = 420, limit = 1
--   aim = 5 (frames a shot takes, less one), sweep = 0 (swings its aim up and down the stage this fast)
--   shot = {damage = 14, speed = 13, push = 2, fall = 16, sprite = {file, w, h, rows}}     see lib/bolt.lua
--   sprite = {file, w, h, rows}      cells: waiting (two), shooting, broken
--   cell = "crouch", release = "cast"    the fighter's sprites; or cells = {up to four of them}, see data.release
-- kind = "ally": another fighter of the pack, played by the computer on the same team.
--   fighter = name of its file in fighters/, seconds = 10, hp = 120, limit = 1
--   count = 1        how many come at once, on either side of him
--   hits             gone after being hit this many times
--   box = {file, w, h, x = 40, stays = 16}   a picture of one cell that stands in front of him while he calls and `stays`
--                    frames longer. Nothing can touch it. It goes at once when he is interrupted before the call.
local bolt = require("multiverse-pack/lib/bolt")
local data = require("multiverse-pack/lib/data")
local world = require("multiverse-pack/lib/world")
local smoke = require("multiverse-pack/lib/smoke")
local constants = require("base/game/constants")
local states = constants.frame_states
local summon = {}

local function cast(kit, move, event)
    move.cell = move.cell or "crouch"
    return kit:frames(data.release(move, event))
end

function summon.turret(kit, move)
    local shot = move.shot or {}
    local bolt_object = bolt.object(kit, move.name .. " shot", shot)

    local sprite = move.sprite or {file = "fx-turret", w = 59, h = 59, rows = 4}
    local center, life = {math.floor(sprite.w / 2), sprite.h - 3}, math.floor((move.seconds or 8) * 30)
    local body = {-sprite.w * 0.3, -sprite.h * 0.75, sprite.w * 0.6, sprite.h * 0.75}
    local muzzle, speed = sprite.h * 0.45, shot.speed or 13
    local function fire(match, value, memory)
        local enemy = world.nearest_enemy(match, value, move.range or 420)
        if not enemy then return end
        local ahead = (enemy.x - value.x) * world.direction(value)
        local steps = math.max(1, math.abs(enemy.x - value.x) / speed)
        -- The muzzle is beyond an enemy who stands right at the turret: then the shot starts just short of him, at his
        -- depth, and does not sweep.
        local close = ahead < sprite.w * 0.4 + speed + 20 and math.abs(enemy.z - value.z) <= 40
        world.spawn(match, value, bolt_object.id, {x = close and ahead - speed or sprite.w * 0.4, y = -muzzle, vx = speed,
            z = close and enemy.z - value.z or 1,
            vz = close and 0 or math.max(-3, math.min(3, (enemy.z - value.z) / steps))
                + (move.sweep or 0) * math.sin(memory.age * 0.35),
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
    frames[5] = data.frame({picture = 2, state = 3002, wait = move.aim or 5, next = 1, center = center, body = body, event = fire})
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
    if not memory.leaves_at then return end
    if memory.hits_left then
        if value.hp < memory.last_hp then memory.hits_left = memory.hits_left - 1 end
        memory.last_hp = value.hp
        if memory.hits_left <= 0 or value.hp <= 0 then return dismiss(match, value) end
    end
    if value.hp <= 0 then return end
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

-- The picture an ally comes out of. Returns the event that puts it down.
local function box_event(kit, move)
    local box = move.box
    local function watch(match, value, memory)
        local caster = memory.caster
        memory.opened = memory.opened or world.memory(caster).box_open == value
        local calling = world.alive(match, caster) and caster.record.data.pack.move_frames[caster.frame] == move.id
        if not memory.opened and not calling then return world.remove(value) end
        if memory.opened then
            memory.stays = (memory.stays or box.stays or 16) - 1
            if memory.stays < 0 then world.remove(value) end
        end
    end
    local frames = data.sequence(0, {{picture = 0, state = 3005, wait = 30, center = {math.floor(box.w / 2), box.h - 3}}}, 0)
    local object = kit:object("box", data.object(move.name .. " box", box, frames, {watch}))
    return function(match, value, memory)
        memory.box = world.spawn(match, value, object.id, {x = box.x or 40})
    end
end

function summon.ally(kit, move)
    local put_down = move.box and box_event(kit, move)
    local function call(match, value, memory, x, z)
        local id = require("multiverse-pack/registry").fighter_id(move.fighter)
        local ally = world.spawn(match, value, id, {x = x, z = z})
        if not ally then return end
        ally.hp, ally.dark_hp, ally.max_hp = move.hp or 120, move.hp or 120, move.hp or 120
        ally.follow, ally.blink, ally.human = world.index(match, value), 20, false
        local remembered = world.memory(ally)
        remembered.leaves_at = math.floor((move.seconds or 10) * 30)
        remembered.hits_left, remembered.last_hp = move.hits, ally.hp
        kit.keep(match, memory, move.id, ally, move.limit or 1, function(old) world.memory(old).leaves_at = 0 end)
        smoke.at(match, ally, move.sound or "fx-puff")
    end
    move.cell = move.cell or "crouch"
    local list = data.release(move, function(match, value, memory)
        memory.box_open = memory.box
        for number = 1, move.count or 1 do
            call(match, value, memory, (number % 2 == 1 and 1 or -1) * (move.ahead or 50), 2)
        end
    end)
    list[1].event = put_down
    return kit:frames(list)
end

return summon

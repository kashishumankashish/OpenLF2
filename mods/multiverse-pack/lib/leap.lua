-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Leap: jumps up in an arc and comes down hard. Also uppercuts and bites, which are leaps that hit on the way up.
--   keys, mp, name
--   up = 15, forward = 8     how it takes off
--   pull = 0         extra weight on the way down
--   aim = 0          with a number: lands on the nearest enemy this many pixels away or nearer
--   wobble = 0       makes take-off unpredictable, 0.2 is a fifth
--   rising, falling = {damage =, push =, lift =, fall =, reach = 36, back = 14, height = 60, depth = 22}     what hurts
--   shock = {...}    a blast where it lands, see lib/blast.lua
--   slash = {damage = ...}   Attack in the air: a cut with these settings that lasts all the way down
--   (slash.dive = 9: how fast down it starts; slash.cell = "punch", slash.down = "dash": the cut and the rest of the way)
--   dive = {forward = 12, down = 10, aim = 260, damage = ...}     at the top he shoots down at a slant, as `falling`;
--                    towards the nearest enemy in front and up to `aim` away
--   cells = {"crouch", "rise", "dash", "crouch"}     take-off, up, down, landing
--   resist           as in lib/rush.lua
--   trail = {file, w, h, rows}, trail_x = 0, trail_y = -30     a picture that goes with him, one cell up, the next down
local attach = require("multiverse-pack/lib/attach")
local blast = require("multiverse-pack/lib/blast")
local world = require("multiverse-pack/lib/world")
local constants = require("base/game/constants")
local leap = {}
local gravity = constants.gravity.default

local function hits(kit, hit)
    if not hit then return nil end
    local up, back, reach = (hit.height or 60) * kit.scale, (hit.back or 14) * kit.scale, (hit.reach or 36) * kit.scale
    return {{box = {-back, -up, back + reach, up + 6}, damage = hit.damage or 30, push = hit.push or 6,
        lift = hit.lift or -8, fall = hit.fall or 70, guard = hit.guard or 30, depth = hit.depth or 22, rest = 30,
        effect = hit.effect}}
end

function leap.build(kit, move)
    local cells = move.cells or {"crouch", "rise", "dash", "crouch"}
    local up, pull = move.up or 15, move.pull or 0
    local shock = move.shock and blast.object(kit, "shock", move.shock)
    local drawn, trail_at = {}, {x = (move.trail_x or 0) * kit.scale, y = (move.trail_y or -30) * kit.lift}
    local trail = move.trail
        and attach.object(kit, "trail", move.name .. " trail", move.trail, move.id, drawn, trail_at)
    local first

    local function take_off(match, value)
        local wobble = move.wobble or 0
        local function uneven() return 1 + wobble * (engine.random(201) - 100) / 100 end
        local vy = up * uneven()
        value.vy, value.vx = -vy + 0.0, world.direction(value) * (move.forward or 8) * uneven() + 0.0
        local enemy = (move.aim or 0) > 0 and world.nearest_enemy(match, value, move.aim)
        if enemy then
            -- How long it is in the air, so that he comes down where the enemy stands now.
            local steps = vy / gravity + math.sqrt(vy * vy / gravity / (gravity + pull))
            value.facing = enemy.x >= value.x and 0 or 1
            value.vx, value.vz = (enemy.x - value.x) / steps, (enemy.z - value.z) / steps
        end
        if trail then attach.show(match, value, trail, trail_at) end
        world.sound(match, value, move.sound or "fx-throw")
    end
    local function rise(_, value) if value.vy > 0 then world.show(value, first + 2) end end
    local function fall(_, value) value.vy = value.vy + pull end
    local dive = move.dive
    local function swoop(match, value)
        world.forget_hits(match, world.index(match, value))
        local down = dive.down or 10
        value.vx, value.vy = world.direction(value) * (dive.forward or 12) + 0.0, down + 0.0
        local enemy = world.nearest_enemy(match, value, dive.aim or 260)
        local ahead = enemy and (enemy.x - value.x) * world.direction(value) or 0
        if ahead > 0 then
            local steps = math.max(3, (math.sqrt(down * down - 2 * gravity * value.y) - down) / gravity)
            value.vx = world.direction(value) * math.max(4, math.min(28, ahead / steps)) + 0.0
            value.vz = math.max(-4, math.min(4, (enemy.z - value.z) / steps)) + 0.0
        end
        world.sound(match, value, dive.sound or "fx-throw")
    end
    local function touch_down(match, value)
        value.vx, value.vz = 0.0, 0.0
        if shock then blast.at(match, value, shock, {y = 0}) end
    end

    local list = {
        {cell = cells[1], wait = move.windup or 3, mp = move.mp, resist = move.resist},
        {cell = cells[2], wait = 90, event = take_off, tick = rise, hits_with = hits(kit, move.rising)},
        {cell = cells[3], wait = 90, tick = fall, event = dive and swoop or nil,
            hits_with = hits(kit, dive or move.falling)},
        {cell = cells[4], wait = move.recover or 6, event = touch_down, resist = move.resist},
        {cell = cells[4], wait = 2, next = 999},
    }
    if move.slash then
        list[6] = {cell = move.slash.cell or "punch", wait = 3, tick = fall, hits_with = hits(kit, move.slash),
            event = function(match, value)
                world.forget_hits(match, world.index(match, value))
                value.vy = math.max(value.vy, move.slash.dive or 9) + 0.0
                world.sound(match, value, move.slash.sound or "fx-slash")
            end}
        list[7] = {cell = move.slash.down or "dash", wait = 90, tick = fall, hits_with = hits(kit, move.slash)}
    end
    first = kit:frames(list)
    for _, offset in ipairs({1, 2, 5, 6}) do
        local frame = kit.own[first + offset]
        if frame and (offset < 3 or move.slash) then
            frame.land, frame.resist = first + 3, move.resist
            if move.slash and offset < 3 then frame.hits.a = first + 5 end
            if offset ~= 5 then frame.next = first + offset end
        end
    end
    drawn[first + 1], drawn[first + 2] = 0, 1
    return first
end

return leap

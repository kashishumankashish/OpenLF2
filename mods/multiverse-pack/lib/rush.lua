-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Rush: a dash that hits again and again on the way: flying strikes, spinning blades, rolling, charging. With speed = 0
-- it is a flurry on the spot.
--   keys, mp, name
--   speed = 14       pixels a frame
--   beats = 8        how many steps it has, of `wait` + 1 frames each (wait = 1)
--   cells = {"dash"} the fighter's sprites, in turn; cell "none" hides him behind the trail
--   cell = "crouch", after = "crouch"      before and after it
--   damage = 12, push = 3, lift = 0, fall = 5, guard = 12, depth = 22       each hit
--   every = 8        frames between two hits on the same enemy
--   reach = 40, back = 20, height = 56     the area that hurts: forward, behind him, up
--   finish = {damage =, push =, lift =, fall = 70}     the last beat, stronger
--   grind = 0.3      how much of the speed is left while an enemy is in reach, so that all hits land on him; nothing:
--                    he goes straight through
--   resist = 60      percent of the damage that gets through while hits do not stop him; nothing: hits stop him
--   dodge = true     nothing can hit him on the way, and he hits nobody
--   fly = 0          pixels above the ground
--   bounce = 0       hops all the way, this fast
--   leaves = {every_beats = 3, ...}  leaves a cloud on the ground every so many beats, see lib/hazard.lua
--   shield = true    enemy shots burst on him
--   low = true       stays close to the ground, so that blows and shots at chest height go over him
--   images = {every_beats = 2, ...}  leaves pictures of himself behind that hurt, see lib/hops.lua
--   echo = {cells = {...}, x = 30, wait = 2}            someone like him helps while he winds up, see lib/echo.lua; the trail
--                    is there from then on
--   trail = {file, w, h, rows}, trail_x = 0, trail_y = -28          a picture that goes with him, its cells in turn
--   wire = {range = 260, speed = 24, limb = {file, w, h, rows}}    first throws a line and is then pulled to the nearest enemy in
--                    front, or along the whole line. The limb is drawn like the one of `reach`.
--                    wire.cell = "cast" while he throws it; wire.beats: how many beats it is seen for, if not all of them;
--                    wire.muzzle, wire.pull = {x, y}: pixels in front of him and above the ground where the line starts
--                    while he throws it and while it pulls him (12 and 42). They are for the picture only.
local attach = require("multiverse-pack/lib/attach")
local echo = require("multiverse-pack/lib/echo")
local hazard = require("multiverse-pack/lib/hazard")
local hops = require("multiverse-pack/lib/hops")
local world = require("multiverse-pack/lib/world")
local rush = {}

local function area(kit, move)
    local up, back, reach = (move.height or 56) * kit.scale, (move.back or 20) * kit.scale, (move.reach or 40) * kit.scale
    return {-back, -up, back + reach, up}
end

function rush.build(kit, move)
    local beats, speed = move.beats or 8, move.speed or 14
    local cells = move.cells or {"dash"}
    local finish = move.finish
    local drawn, thrown = {}, {}
    local trail_at = {x = (move.trail_x or 0) * kit.scale, y = (move.trail_y or -28) * kit.lift}
    local trail = move.trail
        and attach.object(kit, "trail", move.name .. " trail", move.trail, move.id, drawn, trail_at)
    local wire, line = move.wire, nil
    local line_at = {x = 12 * kit.scale, y = -34 * kit.lift, from_left = true, at = {}}
    local function line_from(frame, point)
        if point then line_at.at[frame] = {point[1] * kit.scale, -point[2] * kit.scale} end
    end
    if wire then line = attach.object(kit, "line", move.name .. " line", wire.limb, move.id, thrown, line_at) end

    local leaves = move.leaves
    local patch = leaves and hazard.object(kit, "patch", leaves)
    local image = move.images and hops.image(kit, move, move.images, cells[1])
    local flat = move.low and {-20 * kit.scale, -34 * kit.scale, 40 * kit.scale, 33 * kit.scale} or nil

    local function drive(match, value, memory)
        if move.shield then
            world.clear_shots(match, value, (move.reach or 40) * kit.scale + 22, {ahead = true, depth = move.depth})
        end
        local fast = speed
        if memory.line then -- pulled along the wire: quickly there, then on the spot
            fast = math.min(memory.line, wire.speed or 24)
            memory.line = memory.line - fast
        elseif move.grind then
            local enemy = world.nearest_enemy(match, value, (move.reach or 40) * kit.scale)
            if enemy and math.abs(enemy.z - value.z) < (move.depth or 22) then fast = fast * move.grind end
        end
        value.vx = world.direction(value) * fast + 0.0
        if (move.fly or 0) > 0 then
            value.y, value.vy = math.max(-move.fly, value.y - 6.0), 0.0
        end
    end
    local function hop(_, value) value.y, value.vy = -0.1, -move.bounce + 0.0 end

    local list = {{cell = move.cell or "crouch", wait = move.windup or 2, mp = move.mp}}
    if move.echo then
        local helper = echo.object(kit, "helper", {cells = move.echo.cells, wait = move.echo.wait, ends = "puff"})
        list[1].event = function(match, value)
            world.spawn(match, value, helper.id, {x = (move.echo.x or 30) * kit.scale, y = -value.y, z = -1, frame = 1, facing = 1 - value.facing})
            world.sound(match, value, move.echo.sound)
            if trail then attach.show(match, value, trail, trail_at) end
        end
    end
    if wire then
        for third = 1, 3 do
            list[#list + 1] = {cell = wire.cell or "cast", wait = third == 3 and 2 or 1, event = third == 1 and function(match, value)
                attach.show(match, value, line, line_at)
                world.sound(match, value, "fx-stretch")
            end or nil}
        end
    end
    local before = #list
    for beat = 1, beats do
        local cell = cells[(beat - 1) % #cells + 1]
        local last = beat == beats and finish or nil
        local hit = last or move
        list[#list + 1] = {cell = cell ~= "none" and cell or "crouch", unseen = cell == "none" or nil,
            wait = move.wait or 1, tick = drive, resist = move.resist, land = move.bounce and hop or nil,
            untouched = move.dodge, body = flat, hits_with = not move.dodge and {{box = area(kit, move), damage = hit.damage or 12, push = hit.push or 3, lift = hit.lift or 0,
                fall = hit.fall or (last and 70 or 5), guard = hit.guard or 12, depth = move.depth or 22,
                rest = last and 20 or move.every or 8, effect = move.effect}} or nil}
    end
    list[before + 1].event = function(match, value, memory)
        memory.line = nil
        if wire then
            local far, enemy = wire.range or 260, world.nearest_enemy(match, value, wire.range or 260)
            local ahead = enemy and (enemy.x - value.x) * world.direction(value) or 0
            if ahead > 0 then
                far = math.max(0, ahead - 28)
                value.vz = math.max(-4, math.min(4, (enemy.z - value.z) / 6)) + 0.0
            end
            memory.line = far
        end
        if move.bounce then hop(match, value) end
        if trail and not move.echo then attach.show(match, value, trail, trail_at) end
        world.sound(match, value, move.sound or "fx-throw")
    end
    if patch then
        for beat = 2, beats, leaves.every_beats or 3 do
            local other = list[before + beat].event
            list[before + beat].event = function(match, value, memory)
                if other then other(match, value, memory) end
                hazard.place(kit, match, value, patch, leaves, move.id .. "-patch", -24)
            end
        end
    end
    if image then
        for beat = 2, beats, move.images.every_beats or 2 do
            local other = list[before + beat].event
            list[before + beat].event = function(match, value, memory)
                if other then other(match, value, memory) end
                world.spawn(match, value, image.id, {frame = 1, z = -1})
            end
        end
    end
    if finish then
        -- The last blow lands even right after another one.
        local other = list[#list].event
        list[#list].event = function(match, value, memory)
            if other then other(match, value, memory) end
            world.forget_hits(match, world.index(match, value))
        end
    end
    list[#list + 1] = {cell = move.after or "crouch", wait = move.recover or 4, event = function(_, value, memory)
        memory.line, value.vx = nil, value.vx * 0.3
    end}
    local first = kit:frames(list)
    if move.echo then drawn[first] = 0 end
    for beat = 1, beats do
        if trail then drawn[first + before + beat - 1] = (beat - 1) % move.trail.rows end
        if wire and beat <= (wire.beats or beats) then
            thrown[first + before + beat - 1] = beat <= beats / 2 and 1 or 0
            line_from(first + before + beat - 1, wire.pull)
        end
    end
    if wire then
        for third = 1, 3 do
            thrown[first + third] = third - 1
            line_from(first + third, wire.muzzle)
        end
    end
    return first
end

return rush

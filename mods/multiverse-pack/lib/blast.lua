-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Blast: something that goes off once at one spot and hits everyone around it, pushing them away from its middle.
-- Lightning, shockwaves, explosions and roars are all blasts.
--   damage = 30, push = 9, lift = -7, fall = 70, guard = 40, depth = 24
--   sprite = {file, w, h, rows}      cells below each other, played once; its bottom middle stands on the spot
--   hot = 2          how many of the cells hurt, from the first one
--   wait = 2         frames each cell stays, less one
--   width, height    of the area that hurts, if it is not most of the picture
--   every = 60       frames until it can hit the same enemy again
--   sound = "fx-boom"
--   clears = true    enemy shots that come near burst while it lasts
--
-- kind = "blast": the fighter lets one off around himself (or `ahead` pixels in front).
--   keys, mp, name, cell = "crouch", release = "power", windup = 5, recover = 8, safe = true (nothing can hit him meanwhile)
--   cells = {four of them} in place of cell and release: two before it, one as it goes off, one after
-- kind = "strikes": one comes down on each of the nearest enemies.
--   keys, mp, name, range = 320, limit = 3, between = 5 (frames), ahead = 110 (where it strikes with nobody near)
local data = require("multiverse-pack/lib/data")
local world = require("multiverse-pack/lib/world")
local blast = {}
local waiting = 90

function blast.object(kit, name, settings)
    local sprite = settings.sprite
    local center = {math.floor(sprite.w / 2), sprite.h - 3}
    local width, height = settings.width or sprite.w * 0.86, settings.height or sprite.h * 0.9
    local list = {}
    for cell = 0, sprite.rows - 1 do
        local frame = {picture = cell, state = 3005, wait = settings.wait or 2, center = center}
        if cell < (settings.hot or 2) then
            frame.hits_with = {{box = {-width / 2, -height, width, height + 4}, damage = settings.damage or 30,
                -- Effect 23 pushes away from the middle, to either side, if the push is negative.
                push = -(settings.push or 9), effect = 23, lift = settings.lift or -7, fall = settings.fall or 70,
                guard = settings.guard or 40, depth = settings.depth or 24, rest = settings.every or 60}}
        end
        list[cell + 1] = frame
    end
    list[1].event = function(match, value) world.sound(match, value, settings.sound or "fx-boom") end
    local frames = data.sequence(1, list, 1000)
    frames[waiting] = data.frame({picture = -1, state = 3005, wait = 200, next = 1, center = center})
    local function start(match, value, memory)
        if value.frame == waiting and memory.age >= (memory.delay or 0) then world.show(value, 1) end
        if settings.clears and value.frame < waiting then
            world.clear_shots(match, value, width / 2 + 12, {height = height + 10, depth = settings.depth})
        end
    end
    return kit:object(name, data.object(settings.name or name, sprite, frames, {start}))
end

-- options: x (forward), y, or at = another object to stand on; delay in frames.
function blast.at(match, value, object, options)
    options = options or {}
    local x, y, z = options.x or 0, options.y or -value.y, 1
    if options.at then
        x, z = (options.at.x - value.x) * world.direction(value), options.at.z - value.z + 1
    end
    local delay = options.delay or 0
    local spawned = world.spawn(match, value, object.id, {x = x, y = y, z = z, frame = delay > 0 and waiting or 1})
    if spawned then world.memory(spawned).delay = delay end
    return spawned
end

function blast.build(kit, move)
    local object = blast.object(kit, "blast", move)
    local cells = move.cells or {move.cell or "crouch", nil, move.release or "power", move.release or "power"}
    local windup = move.windup or 5
    local list = {{cell = cells[1], wait = windup, mp = move.mp}}
    if cells[2] then -- the same time, in two pictures; a frame stays for its wait and one more
        list[1].wait = math.floor(windup / 2)
        list[2] = {cell = cells[2], wait = windup - list[1].wait - 1}
    end
    local release = #list
    for index, frame in ipairs({
        {cell = cells[3], wait = move.recover or 8, untouched = move.safe, event = function(match, value)
            blast.at(match, value, object, {x = move.ahead or 0})
        end},
        {cell = cells[4], wait = 3},
    }) do list[release + index] = frame end
    return kit:frames(list)
end

function blast.strikes(kit, move)
    local object = blast.object(kit, "strike", move)
    return kit:frames({
        {cell = move.cell or "crouch", wait = move.windup or 4, mp = move.mp},
        {cell = move.release or "rise", wait = move.recover or 12, event = function(match, value)
            local enemies = world.nearest_enemies(match, value, move.range or 320, move.limit or 3)
            for index, enemy in ipairs(enemies) do
                blast.at(match, value, object, {at = enemy, delay = (index - 1) * (move.between or 5)})
            end
            if #enemies == 0 then blast.at(match, value, object, {x = move.ahead or 110}) end
        end},
        {cell = move.release or "rise", wait = 3},
    })
end

return blast

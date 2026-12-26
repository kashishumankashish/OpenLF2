-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Shift: changes into one of the fighter's `forms` and stays that way. Health and MP go along as they are, nothing is healed.
-- A form that is entered like this says `lasting = true` in its config. The only ways out of it cost MP: another `shift`, or
-- a `finale`. Until then it lasts, whatever is left of the MP. lib/transform.lua is for a form that uses up MP and can be left.
--
-- kind = "shift"
--   keys, mp, name, form = name in the config's `forms`
--   cells = {"power", "power", "power"}      gathers himself, the flash, becomes the other one
--   cancel = true    also out of his common attacks and special moves on the ground, but not out of a finale; quicker
--   flash = {sprite = {file, w, h, rows}, width, depth, push = 8, sound}     light that pushes everyone near away and does not hurt
--   near, far        how far away the enemy is when the computer thinks of this form
-- kind = "finale": one big move, and then he is the fighter himself again, tired.
--   keys, mp, name, first = {kind = ..., ...}       the move
--   cells = {"power", "power", "power"}             the light goes out
--   flash = {...}    as above, with no push
-- In a form's config: lasting = true, arrive = {two cells}.
-- In the fighter's own config: tired = {cells = {"crouch", "crouch"}, time = 26}, how he comes back. Anyone can hit him then.
local blast = require("multiverse-pack/lib/blast")
local constants = require("base/game/constants")
local data = require("multiverse-pack/lib/data")
local objects = require("base/game/objects")
local world = require("multiverse-pack/lib/world")
local shift = {}
local states = constants.frame_states
-- He has himself under control again.
local calm = {[states.standing] = true, [states.walking] = true, [states.running] = true, [states.defending] = true}

local function flash_object(kit, flash, push)
    local settings = data.copy(flash)
    settings.damage, settings.lift, settings.fall, settings.guard, settings.push = 0, 0, 1, 0, push
    settings.hot = push > 0 and 1 or 0
    return blast.object(kit, "flash", settings)
end

-- Becomes the record with this id, in the frame its pack data calls `entry`.
local function become(match, value, memory, id, entry)
    local record = objects.record(match, id)
    value.record = record
    memory.spent, memory.shifted = nil, memory.age
    world.show(value, record.data.pack[entry])
end

function shift.build(kit, move)
    local flash = flash_object(kit, move.flash, move.flash.push or 8)
    local cells = move.cells or {"power", "power", "power"}
    local quick = move.cancel
    local function shine(match, value) blast.at(match, value, flash, {y = 0}) end
    local function dial(match, value) world.sound(match, value, move.sound or "fx-roar") end
    return kit:frames({
        {cell = cells[1], wait = quick and 1 or 3, mp = move.mp, event = dial},
        {cell = cells[2], wait = quick and 1 or 2, event = shine},
        {cell = cells[3], wait = 2},
        {cell = cells[3], wait = 1, event = function(match, value, memory)
            become(match, value, memory, kit:form_id(move.form), "intro")
        end},
    })
end

function shift.finale(kit, move)
    local settings = data.copy(move.first)
    settings.id, settings.name, settings.mp = move.id, move.name, move.mp
    local moves = require("multiverse-pack/lib/moves")
    local first = assert(moves[settings.kind], move.name .. ": there is no kind of move called " .. tostring(settings.kind))(kit, settings)
    local last = kit.next_frame - 1
    -- From here on the move has gone off: before that a hit stops it, and he stays as he is.
    local release = last
    for index = last, first + 1, -1 do
        if kit.own[index].event or #kit.own[index].interactions > 0 then release = index end
    end
    local flash = flash_object(kit, move.flash, 0)
    local cells = move.cells or {"power", "power", "power"}
    kit.move_id = move.id .. "-over"
    local over = kit:frames({
        {cell = cells[1], wait = 4, event = function(match, value)
            value.vx, value.vz = 0.0, 0.0
            blast.at(match, value, flash, {y = 0})
        end},
        {cell = cells[2], wait = 4},
        {cell = cells[3], wait = 4},
        {cell = cells[3], wait = 1, event = function(match, value, memory)
            become(match, value, memory, kit.registry.fighter_id(kit.owner), "tired")
        end},
    })
    kit.own[last].next = over
    -- A hit after it has gone off does not save him from changing back.
    kit:tick(function(_, value, memory)
        if value.hp <= 0 then memory.spent = nil
        elseif value.frame >= release and value.frame <= last then memory.spent = true
        elseif memory.spent and value.frame < data.first_own_frame and value.y >= 0 and calm[world.state(value)] then
            world.show(value, over)
        end
    end)
    return first
end

-- A form's first frames.
function shift.arrive(kit, config)
    local cells = config.arrive or {"power", "power"}
    return kit:frames({{cell = cells[1], wait = 3}, {cell = cells[2], wait = 3}, {cell = "idle", wait = 1}})
end

-- The fighter's own after a finale.
function shift.tired(kit, settings)
    local cells, half = settings.cells or {"crouch", "crouch"}, math.floor((settings.time or 26) / 2)
    return kit:frames({{cell = cells[1], wait = half - 1}, {cell = cells[2], wait = half - 1}})
end

return shift

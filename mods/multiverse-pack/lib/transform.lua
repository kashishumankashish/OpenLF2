-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Transform: turns into another form of the same fighter until the MP run out. The same keys turn back earlier.
--   keys = "ja", mp = 50 (to start), name
--   form = name of the form in the config's `forms`
--   cell = "power"   or cells = {three of them}: while he gathers himself, half way, and as it happens
--   pillar = {...}   a blast around him at that moment, see lib/blast.lua
-- The form itself has, besides size, speed and moves:
--   drain = 40       MP a second; MP do not refill meanwhile
--   armor = 2        damage taken is divided by this
--   arrive = {three cells}: getting up as this form; leave = "power": its cell when the keys turn him back
--   steady = true    hits do not interrupt standing, walking and attacks
local world = require("multiverse-pack/lib/world")
local objects = require("base/game/objects")
local constants = require("base/game/constants")
local blast = require("multiverse-pack/lib/blast")
local smoke = require("multiverse-pack/lib/smoke")
local transform = {}

local function change_record(value, record, frame)
    value.record = record
    if frame then world.show(value, frame)
    elseif value.frame >= 235 then -- the special moves of the two forms have nothing to do with each other
        world.show(value, value.y < 0 and constants.character_frames.jump + 2 or 0)
    end
end

function transform.revert(match, value, memory)
    local form = memory.form
    if not form then return end
    memory.form = nil
    value.armor = form.armor_before
    change_record(value, form.home)
    if value.hp > 0 then smoke.at(match, value, "fx-puff") end
end

function transform.build(kit, move)
    local pillar = move.pillar and blast.object(kit, "pillar", move.pillar)
    local cell = move.cell or "power"
    local cells = move.cells or {cell, cell, cell}
    return kit:frames({
        {cell = cells[1], wait = 3, mp = move.mp, event = function(match, value)
            world.sound(match, value, move.sound or "fx-roar")
        end},
        {cell = cells[2], wait = 3},
        {cell = cells[3], wait = 3, event = function(match, value, memory)
            local record = objects.record(match, kit:form_id(move.form))
            local form = record.data.pack.form
            memory.form = {home = value.record, mp = value.mp, debt = 0, armor_before = value.armor}
            value.armor = math.floor((value.armor > 0 and value.armor or 100) * (form.armor or 1))
            change_record(value, record, record.data.pack.intro)
            if pillar then blast.at(match, value, pillar) else smoke.at(match, value) end
        end},
    })
end

-- What a form does on its own: it arrives, uses up MP, and can be left.
function transform.setup_form(kit, form)
    local drain = (form.drain or 40) / 30
    local arrive, last = form.arrive or {"power", "power", "power"}, form.leave or "power"
    local intro = kit:frames({{cell = arrive[1], wait = 2}, {cell = arrive[2], wait = 2}, {cell = arrive[3], wait = 2},
        {cell = "idle", wait = 1}})
    local leave = kit:frames({{cell = last, wait = 3}, {cell = last, wait = 2, event = transform.revert}})
    local function tick(match, value, memory)
        local state = memory.form
        if not state then return end
        -- MP only go down here: what came back since the last frame is taken away again.
        local mp = math.min(value.mp, state.mp)
        state.debt = state.debt + drain
        local whole = math.floor(state.debt)
        state.debt = state.debt - whole
        value.mp = math.max(0, mp - whole)
        state.mp = value.mp
        if value.mp <= 0 or value.hp <= 0 then transform.revert(match, value, memory) end
    end
    return {intro = intro, leave = leave, tick = tick}
end

return transform

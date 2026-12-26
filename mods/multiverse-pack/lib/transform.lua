-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Transform: turns into another form of the same fighter until the MP run out. The same keys turn back earlier.
--   keys = "ja", mp = 50 (to start), name
--   form = name of the form in the config's `forms`
--   cell = "power"   or cells = {three of them}: while he gathers himself, half way, and as it happens
--   dear = {above = 0.35, mp = 500}      costs this much while he has more than this share of his health, and `mp` below it
--   tank = 0.6       the form starts with this share of the price as its MP, whatever he had left; nothing: with what is left
--   outburst = {...} a blast around him as he begins, to keep others away; windup = 3: frames of each of the three, less one
--   worn = {cell = "crouch", time = 34}  how he stands there after a move that ends the form, see lib/overload.lua
--   pillar = {...}   a blast around him at that moment, see lib/blast.lua
-- The form itself has, besides size, speed and moves:
--   drain = 40       MP a second; MP do not refill meanwhile
--   armor = 2        damage taken is divided by this
--   arrive = {three cells}: getting up as this form; leave = "power": its cell when the keys turn him back
--   aura = {file, w, h, rows}, aura_y = -40, aura_sound      a picture behind him all the while
--   steady = true    hits do not interrupt standing, walking and attacks
local data = require("multiverse-pack/lib/data")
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

-- worn: he needs a moment to recover.
function transform.revert(match, value, memory, worn)
    local form = memory.form
    if not form then return end
    memory.form = nil
    value.armor = form.armor_before
    change_record(value, form.home, worn and value.hp > 0 and form.home.data.pack.worn or nil)
    if value.hp > 0 then smoke.at(match, value, "fx-puff") end
end

function transform.price(move, value)
    local dear = move.dear
    return dear and value.hp > value.max_hp * dear.above and dear.mp or move.mp or 0
end

function transform.build(kit, move)
    local pillar = move.pillar and blast.object(kit, "pillar", move.pillar)
    local outburst = move.outburst and blast.object(kit, "outburst", move.outburst)
    if move.worn then
        kit.worn = kit:frames({{cell = move.worn.cell or "crouch", wait = (move.worn.time or 34) - 1, event = function(_, value)
            value.vx, value.vz = 0.0, 0.0
        end}})
    end
    local wait = move.windup or 3
    local cell = move.cell or "power"
    local cells = move.cells or {cell, cell, cell}
    return kit:frames({
        {cell = cells[1], wait = wait, mp = move.mp, event = function(match, value, memory)
            local price = transform.price(move, value)
            local more = price - (move.mp or 0)
            if more > 0 and match.running then
                if value.mp < more then -- not enough yet: as if nothing had been pressed
                    value.mp, value.mp_spent = value.mp + move.mp, value.mp_spent - move.mp
                    return world.show(value, 0)
                end
                value.mp, value.mp_spent = value.mp - more, value.mp_spent + more
            end
            memory.paid = price
            if outburst then blast.at(match, value, outburst) end
            world.sound(match, value, move.sound or "fx-roar")
        end},
        {cell = cells[2], wait = wait},
        {cell = cells[3], wait = wait, event = function(match, value, memory)
            local record = objects.record(match, kit:form_id(move.form))
            local form = record.data.pack.form
            if move.tank then value.mp = math.floor(memory.paid * move.tank) end
            memory.form = {home = value.record, mp = value.mp, debt = 0, armor_before = value.armor}
            value.armor = math.floor((value.armor > 0 and value.armor or 100) * (form.armor or 1))
            change_record(value, record, record.data.pack.intro)
            if record.data.pack.aura then world.spawn(match, value, record.data.pack.aura, {frame = 1}) end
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
    local aura
    if form.aura then
        local sprite, list = form.aura, {}
        for cell = 0, sprite.rows - 1 do
            list[cell + 1] = {picture = cell, state = 3005, wait = 2, center = {math.floor(sprite.w / 2), math.floor(sprite.h / 2)}}
        end
        aura = kit:object("aura", data.object(kit.name .. " aura", sprite, (data.sequence(1, list, 1)), {function(match, value, memory)
            local caster = memory.caster
            if not world.alive(match, caster) or not world.memory(caster).form then return world.remove(value) end
            value.facing = caster.facing
            value.x, value.y, value.z = caster.x, caster.y + (form.aura_y or -40), caster.z - 1
            if memory.age % 50 == 1 then world.sound(match, value, form.aura_sound) end
        end})).id
    end
    local function tick(match, value, memory)
        local state = memory.form
        if not state then return end
        if value.record.frame(value.frame).saves then value.mp = math.min(value.mp, state.mp) state.mp = value.mp return end
        -- MP only go down here: what came back since the last frame is taken away again.
        local mp = math.min(value.mp, state.mp)
        state.debt = state.debt + drain
        local whole = math.floor(state.debt)
        state.debt = state.debt - whole
        value.mp = math.max(0, mp - whole)
        state.mp = value.mp
        if value.mp <= 0 or value.hp <= 0 then transform.revert(match, value, memory) end
    end
    return {intro = intro, leave = leave, tick = tick, aura = aura}
end

return transform

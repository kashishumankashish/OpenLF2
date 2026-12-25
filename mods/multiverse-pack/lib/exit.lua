-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Exit: how a beaten fighter leaves. In place of lying there he sits up, panics and runs off the screen.
--   exit = {sit = "lying", panic = "panic", run = {"sprint", "sprint2"}, speed = 15, sound = "fx-gasp"}
-- The fighter himself stays where he fell, lying and unseen, so rounds end, stages count and lives work as for anyone. What
-- runs is only a picture from his own sheet: nothing can hit it, and it is gone once it is off the screen.
local constants = require("base/game/constants")
local data = require("multiverse-pack/lib/data")
local smoke = require("multiverse-pack/lib/smoke")
local world = require("multiverse-pack/lib/world")
local exit = {}
local lying = constants.frame_states.lying
local sitting, hopping, running = 1, 2, 4 -- frames of the picture
local margin = 320 -- pixels beyond the classic picture, so that he is gone on a wide screen too
local longest = 300

function exit.tick(kit, settings, sheet)
    kit.move_id = "exit"
    local function shown(cell, fields)
        fields.picture, fields.state, fields.center = kit.layout.cell(cell), 3005, kit.center
        return data.frame(fields)
    end
    local cells = settings.run or {"run"}
    local frames = {
        [sitting] = shown(settings.sit or "lying", {wait = 14, next = hopping}),
        [hopping] = shown(settings.panic or "hurt", {wait = 7, next = hopping + 1, event = function(match, value)
            value.vy = -5.0
            world.sound(match, value, settings.sound or "fx-squeak")
        end}),
        [hopping + 1] = shown(settings.panic or "hurt", {wait = 9, next = running}),
    }
    for step, cell in ipairs(cells) do
        frames[running + step - 1] = shown(cell, {wait = 2, next = running + step % #cells})
    end
    local function leave(match, value, memory)
        if value.y < 0 or value.vy < 0 then value.vy = value.vy + 1.3 end
        if value.y + value.vy >= 0 and value.vy > 0 then value.y, value.vy = 0.0, 0.0 end
        if value.frame < running then return end
        local left = value.x - (match.camera or 0)
        if not memory.off then -- the nearer edge of the screen
            memory.off = true
            value.facing = left < constants.screen.width / 2 and constants.facings.left or constants.facings.right
            smoke.at(match, value, "fx-throw")
        end
        value.vx = world.direction(value) * (settings.speed or 15) + 0.0
        if left < -margin or left > constants.screen.width + margin or memory.age > longest then world.remove(value) end
    end
    local picture = data.object(kit.name .. " leaving", {file = sheet, w = kit.cell, h = kit.cell, columns = kit.layout.columns,
        rows = kit.layout.rows}, frames, {leave})
    local object = kit:object("runner", picture)
    local gone = kit:frames({{cell = settings.sit or "lying", unseen = true, untouched = true, state = lying, wait = 200}})
    return function(match, value, memory)
        if value.hp <= 0 then
            if value.frame ~= gone and world.state(value) == lying then
                world.show(value, gone)
                if not memory.runner then memory.runner = world.spawn(match, value, object.id, {frame = sitting, z = 0}) end
            end
        elseif memory.runner or value.frame == gone then -- another life, or the next stage
            if world.present(match, memory.runner) then world.remove(memory.runner) end
            memory.runner = nil
            if value.frame == gone then world.show(value, constants.character_frames.lying) end
        end
    end
end

return exit

-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- A picture that belongs to a fighter for as long as one of his moves shows it: a rope, a swirl of blades, a ball.
local data = require("multiverse-pack/lib/data")
local world = require("multiverse-pack/lib/world")
local attach = {}

-- cell_of: table, frame of the fighter -> cell of the sprite (0 is the first); it may be filled in later.
-- options: x (forward), y, from_left = true (the picture starts at x instead of being centred on it), behind = true
-- (drawn behind him), at = {[frame of the fighter] = {x, y}} (another place in these frames; it may be filled in later)
function attach.object(kit, name, title, sprite, move_id, cell_of, options)
    local center = {options.from_left and 0 or math.floor(sprite.w / 2), math.floor(sprite.h / 2)}
    local function follow(match, value, memory)
        local caster = memory.caster
        local cell = world.alive(match, caster)
            and caster.record.data.pack.move_frames[caster.frame] == move_id and cell_of[caster.frame]
        if not cell then return world.remove(value) end
        value.facing = caster.facing
        local at = options.at and options.at[caster.frame]
        value.x, value.y, value.z = caster.x + world.direction(caster) * (at and at[1] or options.x or 0),
            caster.y + (at and at[2] or options.y or 0), caster.z + (options.behind and -1 or 1)
        if value.frame ~= cell + 1 then world.show(value, cell + 1) end
    end
    local pictures = {}
    for cell = 0, sprite.rows - 1 do
        pictures[cell + 1] = data.frame({picture = cell, state = 3005, wait = 90, next = cell + 1, center = center})
    end
    return kit:object(name, data.object(title, sprite, pictures, {follow}))
end

function attach.show(match, value, object, options)
    return world.spawn(match, value, object.id, {x = options.x or 0, y = options.y or 0, frame = 1})
end

return attach

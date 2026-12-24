-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Swing: one attack in steps, with a picture that goes with him, for whatever does not fit the other kinds: a limb that
-- goes up and slams down, a spirit that claws over his shoulder.
--   keys, mp, name
--   sprite = {file, w, h, rows}, x = 0, y = -40      its middle, from his feet; behind = true draws it behind him
--   steps = {{cell = "kick", wait = 2, show = 0, hit = {box = {x, up, width, height}, damage =, push =, lift =, fall =,
--             guard =, depth =}, sound =}, ...}
--       show: which cell of the picture, nothing: none. again = true: this step may hit someone a former one has hit.
local attach = require("multiverse-pack/lib/attach")
local world = require("multiverse-pack/lib/world")
local swing = {}

function swing.build(kit, move)
    local shown = {}
    local held = {x = move.x or 0, y = move.y or -40, behind = move.behind}
    local object = attach.object(kit, "swing", move.name, move.sprite, move.id, shown, held)
    local frames, begun = {{cell = move.cell or "crouch", wait = move.windup or 2, mp = move.mp}}, false
    for _, step in ipairs(move.steps) do
        local frame = {cell = step.cell or "cast", wait = step.wait or 2, dvx = step.step}
        local starts = step.show and not begun
        begun = begun or starts
        if starts or step.again or step.sound then
            frame.event = function(match, value)
                if starts then attach.show(match, value, object, held) end
                if step.again then world.forget_hits(match, world.index(match, value)) end
                world.sound(match, value, step.sound)
            end
        end
        local hit = step.hit
        if hit then
            frame.hits_with = {{box = {hit.box[1], -hit.box[2], hit.box[3], hit.box[4]}, damage = hit.damage or 30,
                push = hit.push or 6, lift = hit.lift or 0, fall = hit.fall or 40, guard = hit.guard or 30,
                depth = hit.depth or 24, rest = 25, effect = hit.effect}}
        end
        frames[#frames + 1] = frame
    end
    frames[#frames + 1] = {cell = move.after or "crouch", wait = move.recover or 4}
    local first = kit:frames(frames)
    for index, step in ipairs(move.steps) do shown[first + index] = step.show end
    return first
end

return swing

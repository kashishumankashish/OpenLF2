-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Cut-in: a wide picture of a fighter's face over his head while he winds up a big move. It goes with him, and goes away with
-- the wind-up, so a hit that stops the move takes it along.
--   cutin = {file, w, h, rows}      cells below each other, shown once in turn; the last one stays
local attach = require("multiverse-pack/lib/attach")
local cutin = {}
local above = 118 -- its middle, from the feet of a standard fighter

function cutin.object(kit, move)
    if not move.cutin then return nil end
    local shown, held = {}, {y = -above * kit.scale}
    return {shown = shown, held = held, rows = move.cutin.rows, sound = move.cutin.sound,
        object = attach.object(kit, "cutin", move.name .. " cut-in", move.cutin, move.id, shown, held)}
end

-- The wind-up of `time` frames in as many parts as the picture has cells. fields: what the frames have in common; its mp
-- are paid once.
function cutin.frames(face, fields, time)
    local parts = face and face.rows or 1
    local list = {}
    for part = 1, parts do
        local left = math.floor(time * part / parts) - math.floor(time * (part - 1) / parts)
        list[part] = {cell = fields.cell, mp = part == 1 and fields.mp or nil, wait = math.max(0, left - 1)}
    end
    if face then list[1].event = function(match, value) attach.show(match, value, face.object, face.held) end end
    return list
end

function cutin.show_in(face, first, parts)
    if not face then return end
    for part = 1, parts do face.shown[first + part - 1] = part - 1 end
end

return cutin

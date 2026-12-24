-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Combo: two moves in one go. The second begins where the first ends.
--   keys, mp, name
--   first = {kind = ..., ...}, second = {kind = ..., ...}     settings of the two; `mp` is paid once, at the start
local data = require("multiverse-pack/lib/data")
local combo = {}

function combo.build(kit, move)
    local moves = require("multiverse-pack/lib/moves")
    local function part(name, mp)
        local settings = data.copy(move[name])
        settings.id, settings.name, settings.mp = move.id .. "-" .. name, move.name, mp
        kit.move_id = settings.id
        return assert(moves[settings.kind], move.name .. ": there is no kind of move called " .. tostring(settings.kind))(kit, settings)
    end
    local first = part("first", move.mp)
    local last = kit.next_frame - 1
    kit.own[last].next = part("second", 0)
    return first
end

return combo

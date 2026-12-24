-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Haste: attacks play faster. `haste = 1.3` in a config is a third faster than usual, always; lib/buff.lua adds more
-- for a while.
local constants = require("base/game/constants")
local haste = {}
local attacking = constants.frame_states.attacking or 3

function haste.tick(usual)
    return function(_, value, memory)
        local times = usual * (memory.buff and memory.buff.haste or 1)
        -- Only the common attacks and the frames of moves on the ground: in the air the arc decides.
        if times <= 1 or value.y < 0 or value.record.frame(value.frame).state ~= attacking then return end
        memory.haste = (memory.haste or 0) + times - 1
        while memory.haste >= 1 do
            memory.haste = memory.haste - 1
            value.wait_counter = value.wait_counter + 1
        end
    end
end

return haste

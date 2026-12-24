-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Erratic: no two jumps are the same. `erratic = 0.3` in a config: up to 30 percent higher or lower, and sideways drift.
local constants = require("base/game/constants")
local erratic = {}
local in_the_air = constants.character_frames.jump + 2

function erratic.tick(amount)
    return function(_, value, memory)
        local jumped = value.frame == in_the_air and memory.last_frame ~= in_the_air
            and value.vy <= (value.record.movement.jump_height or 0) * 0.8
        memory.last_frame = value.frame
        if not jumped then return end
        value.vy = value.vy * (1 + amount * (engine.random(201) - 100) / 100)
        value.vx = value.vx + amount * (engine.random(41) - 20)
    end
end

return erratic

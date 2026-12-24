-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Regeneration: the dark part of the health bar (damage that can heal) comes back fast.
--   regen = {per_second = 12, delay = 1.5}     delay: seconds without being hit before it starts
local regen = {}

function regen.tick(settings)
    local each, delay = (settings.per_second or 12) / 30, (settings.delay or 1.5) * 30
    return function(_, value, memory)
        local state = memory.regen
        if not state then
            state = {hp = value.hp, calm = 0, part = 0}
            memory.regen = state
        end
        if value.hp < state.hp then state.calm, state.part = 0, 0 else state.calm = state.calm + 1 end
        if value.hp > 0 and value.hp < value.dark_hp and state.calm >= delay then
            state.part = state.part + each
            local whole = math.floor(state.part)
            state.part = state.part - whole
            value.hp = math.min(value.dark_hp, value.hp + whole)
        end
        state.hp = value.hp
    end
end

return regen

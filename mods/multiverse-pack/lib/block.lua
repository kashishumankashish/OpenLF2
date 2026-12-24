-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Block: a better guard. `block = {damage = 0.5, strain = 0.6}` in a config: while he guards, only this share of the
-- damage gets through, and of what each blow takes from his guard. `guard` still says how much he takes in all.
local constants = require("base/game/constants")
local world = require("multiverse-pack/lib/world")
local block = {}
local defending = constants.frame_states.defending

function block.tick(settings)
    local damage, strain = settings.damage or 0.5, settings.strain or 0.6
    return function(_, value, memory)
        local state = memory.block or {hp = value.hp, dark_hp = value.dark_hp, strain = value.timer_b8}
        memory.block = state
        if world.state(value) == defending and value.hp > 0 then
            local lost, dark, more = state.hp - value.hp, state.dark_hp - value.dark_hp, value.timer_b8 - state.strain
            if lost > 0 then value.hp = value.hp + math.floor(lost * (1 - damage)) end
            if dark > 0 then value.dark_hp = value.dark_hp + math.floor(dark * (1 - damage)) end
            if more > 0 then value.timer_b8 = value.timer_b8 - math.floor(more * (1 - strain)) end
        end
        state.hp, state.dark_hp, state.strain = value.hp, value.dark_hp, value.timer_b8
    end
end

return block

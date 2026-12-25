-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Voice: other sounds for one fighter's blows and guard. `voice = {hit = "fx-slap", block = "fx-thud"}` in a config:
-- hit replaces the game's own sound of a blow that lands, for his common attacks and for special moves whose frames say
-- `voiced = true`; block replaces the sound of a blow on his guard. Everyone else sounds as always.
local sounds = require("base/game/sounds")
local constants = require("base/game/constants")
local data = require("multiverse-pack/lib/data")
local voice = {}
local landed, blocked = {[0] = true, [2] = true}, 1 -- channels of base/game/sounds.lua

local function of(value)
    local pack = value and value.record.kind == constants.record_kinds.character and value.record.data.pack
    return pack and pack.voice
end

-- Runs base_apply, the hits of the object in slot `index`, with the sounds changed.
function voice.apply(base_apply, match, index)
    local attacker = match.items[index]
    local mine, guards = of(attacker), nil
    if mine then
        local frame = attacker.record.frame(attacker.frame_at_pass)
        if not mine.hit or attacker.frame_at_pass >= data.first_own_frame and not frame.voiced then mine = nil end
    end
    for position = 1, attacker.hit_list_count do
        local victim = match.items[attacker.hit_list[position]]
        local own = of(victim)
        if own and own.block then
            guards = guards or {}
            guards[victim.x_int] = own.block
        end
    end
    if not mine and not guards or attacker.hit_list_count == 0 then return base_apply(match, index) end
    local effect = sounds.effect
    function sounds.effect(state, x, channel)
        local other = mine and landed[channel] and mine.hit or guards and channel == blocked and guards[x]
        if other then return sounds.item(state, x, data.asset(other, "wav")) end
        return effect(state, x, channel)
    end
    base_apply(match, index)
    sounds.effect = effect
end

return voice

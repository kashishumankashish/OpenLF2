-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Blows: common attacks with a character of their own. Their timing, reach and pictures stay as they are.
--   blows = {light = {...}, heavy = {...}}       light: the two punches; heavy: the finishing blow and the kick out of a dash
--   times = 1        damage, on top of the config's `power`
--   push, fall, guard, effect        in place of the usual ones, see data.attack; effect 20 sets on fire and needs a fall of 70
--   twice = true     each blow lands two times
local data = require("multiverse-pack/lib/data")
local world = require("multiverse-pack/lib/world")
local blows = {}
local ranges = {light = {{60, 69}}, heavy = {{70, 79}, {90, 94}}}
local away_from_him = 23 -- this effect pushes to either side, for a negative push

local function strike_again(match, value) world.forget_hits(match, world.index(match, value)) end

local function change(attack, blow)
    attack.injury = data.round(attack.injury * (blow.times or 1))
    attack.dvx, attack.fall = blow.push or attack.dvx, blow.fall or attack.fall
    attack.bdefend, attack.effect = blow.guard or attack.bdefend, blow.effect or attack.effect
    if attack.effect == away_from_him then attack.dvx = -math.abs(attack.dvx) end
    if blow.twice then attack.arest, attack.vrest = 0, 20 end
end

function blows.frames(frames, settings)
    for kind, blow in pairs(settings) do
        for _, range in ipairs(ranges[kind]) do
            local struck = {}
            for index = range[1], range[2] do
                for _, attack in ipairs(frames[index] and frames[index].interactions or {}) do
                    if attack.kind == 0 then
                        change(attack, blow)
                        struck[#struck + 1] = index
                    end
                end
            end
            local index = struck[1]
            while blow.twice and index do
                local frame, following = frames[index], frames[frames[index].next]
                if following and #following.interactions == 0 then
                    following.interactions, following.interaction_bounds = {}, frame.interaction_bounds
                    for number, attack in ipairs(frame.interactions) do following.interactions[number] = data.copy(attack) end
                    following.event = strike_again
                end
                local later
                for _, other in ipairs(struck) do if other > index + 1 and not later then later = other end end
                index = later
            end
        end
    end
end

return blows

-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- When a fighter played by the computer uses his special moves. Walking, blocking and the common attacks stay with the
-- game's own computer player (base/game/ai.lua), which only knows the specials of the original fighters.
--
-- Every kind of move has a rule that reads the move's settings and returns
--   near, far    how far away the enemy has to be, in pixels
--   depth        how far up or down the stage he may be
--   weight = 1   how often it is picked when others fit too
--   around       true: which way the fighter faces does not matter
--   when         function(match, value, enemy, distance): anything else that has to be true
local constants = require("base/game/constants")
local data = require("multiverse-pack/lib/data")
local transform = require("multiverse-pack/lib/transform")
local world = require("multiverse-pack/lib/world")
local tactics = {}
local states = constants.frame_states
local combos = constants.combo_indices
local whole_stage = 1000

-- config keys -> the game's key sequence, by the side the enemy is on
local sequences = {
    Fa = {combos.right_attack, combos.left_attack}, Fj = {combos.right_jump, combos.left_jump},
    Ua = {combos.up_attack, combos.up_attack}, Uj = {combos.up_jump, combos.up_jump},
    Da = {combos.down_attack, combos.down_attack}, Dj = {combos.down_jump, combos.down_jump},
    ja = {combos.jump_attack, combos.jump_attack},
}

local function on_ground(_, _, enemy) return enemy.y > -20 end
local function none_left(id)
    return function(match, value) -- what he called or placed before is gone
        for _, thing in ipairs(world.memory(value)[id] or {}) do
            if world.present(match, thing) then return false end
        end
        return true
    end
end

local rules = {}

function rules.boomerang(move) return {near = 60, far = (move.range or 260) - 10, depth = move.depth or 14} end

function rules.teleport(move) return {near = 170, far = (move.range or 700) - 20, depth = whole_stage, around = true} end

function rules.hazard(move)
    local ahead, half = move.ahead or 70, (move.sprite and move.sprite.w or 159) * 0.4
    return {near = math.max(0, ahead - half), far = ahead + half, depth = (move.depth or 30) * 0.8, when = on_ground}
end

function rules.turret(move, id)
    return {near = 60, far = (move.range or 420) * 0.8, depth = 60, weight = 2, when = none_left(id)}
end

function rules.ally(_, id) return {near = 0, far = 500, depth = whole_stage, weight = 2, around = true, when = none_left(id)} end

function rules.reach(move)
    local limb = move.limb and move.limb.w or 379
    return {near = limb > 200 and 50 or 0, far = limb - 20, depth = move.depth or 16, weight = (move.mp or 0) >= 150 and 2 or 1}
end

function rules.rush(move)
    if move.dodge then -- away from a blow
        return {near = 0, far = 100, depth = 20, when = function(_, _, enemy)
            return world.state(enemy) == states.attacking
        end}
    end
    local depth, reach = (move.depth or 22) * 0.8, move.reach or 40
    if move.wire then return {near = 60, far = move.wire.range or 260, depth = depth} end
    local way = (move.speed or 14) * (move.beats or 8) * ((move.wait or 1) + 1)
    if way == 0 then return {near = 0, far = reach, depth = depth} end
    return {near = 40, far = math.min(400, reach + way * 0.8), depth = depth}
end

function rules.flurry(move) return {near = 0, far = move.reach or 40, depth = (move.depth or 22) * 0.8} end

function rules.leap(move)
    if (move.aim or 0) > 0 then return {near = 50, far = move.aim - 10, depth = 120, around = true, when = on_ground} end
    if move.dive then return {near = 90, far = move.dive.aim or 260, depth = 50, when = on_ground} end
    if move.slash then return {near = 50, far = 190, depth = 18, when = on_ground} end
    return {near = 0, far = (move.rising and move.rising.reach or 36) + 10, depth = 14}
end

function rules.burst(move)
    local shot = move.shot or {}
    local speed, height, rise, weight = shot.speed or 13, move.muzzle and move.muzzle[2] or (move.height or 34) * 1.25, shot.rise or 0, shot.weight or 0
    local far = math.min(480, speed * (shot.life or 90) * 0.8)
    if weight > 0 then -- until it is down again
        far = math.min(far, speed * (rise + math.sqrt(rise * rise + 2 * weight * height)) / weight)
    elseif rise > 0 then -- goes up at a slant, so it only hits whoever is on that line
        return {near = 0, far = 300, depth = 12, weight = 2, when = function(_, _, enemy, distance)
            local up = height + math.max(0, distance - 26) * rise / speed
            return up > -enemy.y and up < 66 - enemy.y
        end}
    end
    return {near = 70, far = far, depth = 12, when = on_ground}
end

function rules.lob(move)
    if move.contact then -- where it comes down
        local up, height, weight = move.up or 9, 52, 1.3
        local way = (move.near or 4) * (up + math.sqrt(up * up + 2 * weight * height)) / weight
        return {near = way - 80, far = way + 60, depth = 24, when = on_ground}
    end
    return {near = 60, far = 260, depth = 20, when = on_ground}
end

function rules.blast(move)
    local width = move.width or (move.sprite and move.sprite.w or 100) * 0.86
    return {near = 0, far = (move.ahead or 0) + width * 0.42, depth = (move.depth or 24) * 0.8, weight = 2,
        around = not move.ahead}
end

function rules.strikes(move) return {near = 60, far = move.range or 320, depth = whole_stage, around = true} end

function rules.buff() -- not while it lasts
    return {near = 0, far = 220, depth = 80, around = true, when = function(_, value) return not world.memory(value).buff end}
end

function rules.grip(move)
    return {near = 0, far = (move.range or 220) - 10, depth = (move.depth or 60) * 0.8, around = move.around, when = on_ground,
        weight = (move.mp or 0) >= 150 and 2 or 1}
end

function rules.vortex(move)
    return {near = 0, far = (move.ahead or 110) + (move.range or 230) * 0.6, depth = (move.depth or 70) * 0.8, weight = 2}
end

function rules.assist(move)
    local start = move.toss and (move.toss.distance or 70) or move.ahead or 40
    local half = (move.sprite and move.sprite.w or 50) * 0.4
    local depth = (move.depth or 20) * 0.8
    if (move.speed or 0) == 0 then return {near = math.max(0, start - half), far = start + half, depth = depth} end
    return {near = start, far = math.min(450, start + move.speed * (move.seconds or 1.5) * 24), depth = depth}
end

function rules.drop(move)
    return {near = 0, far = (move.range or 500) - 20, depth = whole_stage, around = true, when = on_ground}
end

function rules.swing(move)
    local far = 0
    for _, step in ipairs(move.steps) do
        if step.hit then far = math.max(far, step.hit.box[1] + step.hit.box[3]) end
    end
    return {near = 0, far = far, depth = 18, when = on_ground}
end

function rules.channel(move) -- far enough from everyone to get through it
    return {near = 260, far = (move.range or 700) - 50, depth = whole_stage, weight = 3, around = true}
end

function rules.drink()
    return {near = 180, far = math.huge, depth = whole_stage, around = true, when = function(_, value) return value.mp < 250 end}
end

function rules.combo(move, id)
    local plan = tactics.plan(move.first, id)
    plan.weight = 2
    return plan
end

function rules.barrage(move) return {near = 0, far = (move.reach or 70) - 8, depth = 12} end

function rules.upheave(move)
    local first, half = move.ahead or 50, (move.debris.width or move.debris.sprite.w * 0.86) / 2
    return {near = move.both and 0 or math.max(0, first - half), around = move.both, far = first + ((move.count or 3) - 1) * (move.step or 60) + half * 0.6,
        depth = (move.debris.depth or 24) * 0.7, when = on_ground}
end

function rules.hops(move)
    if move.way == "across" then -- out of the way of a blow
        return {near = 0, far = 90, depth = 18, around = true, when = function(_, _, enemy)
            return world.state(enemy) == states.attacking
        end}
    end
    return {near = 120, far = (move.legs or 4) * (move.beats or 4) * (move.speed or 17) + 40, depth = 40, when = on_ground}
end

-- Only on somebody who cannot get away or has little left, since it is slow and costs everything.
function rules.finisher(move)
    return {near = 0, far = (move.reach or 78) - 10, depth = 10, weight = 3, when = function(_, _, enemy)
        local state = world.state(enemy)
        return enemy.y > -10 and (state == states.dizzy or state == states.broken_defend or state == states.frozen
            or enemy.hp <= (move.damage or 200) * 1.2)
    end}
end

function rules.transform(move) return {near = 0, far = 400, depth = whole_stage, around = true, when = function(_, value)
    if move.tank then return value.mp >= transform.price(move, value) end
    return value.mp >= 250 -- or it is over at once
end} end

-- The form whose distance this is. Another one out of a form only now and then, and only with MP to spare for its moves.
function rules.shift(move)
    local settled = 12 * 30
    return {near = move.near or 0, far = move.far or 400, depth = whole_stage, around = true, goal = move.cancel and "shift", when = move.cancel and function(_, value)
        local memory = world.memory(value)
        return value.mp >= move.mp + 100 and memory.age - (memory.shifted or 0) >= settled
    end or nil}
end

function rules.finale(move, id)
    local first = data.copy(move.first)
    first.mp = move.mp
    local plan = tactics.plan(first, id)
    plan.weight, plan.goal = 3, "finale"
    plan.when = function(match, value, enemy) -- a blow would stop it before it goes off
        return on_ground(match, value, enemy) and world.state(enemy) ~= states.attacking
    end
    return plan
end

function rules.roll(move) -- away from a blow
    return {near = 0, far = 90, depth = 18, around = true, weight = move.way == "across" and 1 or 2, when = function(_, _, enemy)
        return world.state(enemy) == states.attacking
    end}
end

function rules.zips(move) return {near = 0, far = (move.beats or 5) * (move.speed or 32) * 2, depth = 60, around = true, when = on_ground} end

function rules.prism(move)
    local balls = constants.record_kinds.ball
    return {near = 0, far = 700, depth = whole_stage, weight = 4, when = function(match, value, enemy, distance)
        if distance < 70 and world.state(enemy) == states.attacking then return true end
        for index = constants.first_spawned_slot, constants.item_slots - 1 do -- a shot on its way
            local other = match.items[index]
            if other and other.record.kind == balls and other.team ~= value.team and world.state(other) == states.flying_ball
                and math.abs(other.z - value.z) <= (move.depth or 24) then
                local ahead = (other.x - value.x) * world.direction(value)
                if ahead > 0 and ahead < 60 + 8 * math.abs(other.vx) and other.vx * world.direction(value) < 0 then return true end
            end
        end
        return false
    end}
end

function rules.clap(move)
    local wave = move.wave
    return {near = 0, far = (move.ahead or 40) + (wave.speed or 20) * (wave.seconds or 0.5) * 27, depth = (wave.depth or 70) * 0.8, weight = 2, when = on_ground}
end

function rules.peal(move) return {near = 0, far = (move.reach or 52) - 6, depth = 11, weight = 2, when = on_ground} end

function rules.swap(move) -- out of the way of a blow, if that leaves enough for something else
    return {near = 0, far = 100, depth = 24, around = true, when = function(_, value, enemy)
        return world.state(enemy) == states.attacking and value.mp >= math.min(400, (move.mp or 0) * 3)
    end}
end

-- Late in the form, or on somebody it would finish.
function rules.overload(move)
    return {near = 90, far = 420, depth = (move.ball.depth or 40) * 0.6, weight = 3, when = function(_, value, enemy)
        return enemy.y > -20 and (value.mp < 110 or enemy.hp <= (move.burst.damage or 100))
    end}
end

local function fits(plan, match, value, enemy)
    local ahead = (enemy.x - value.x) * world.direction(value)
    local distance = math.abs(ahead)
    return value.mp >= plan.mp and distance >= plan.near and distance <= plan.far
        and math.abs(enemy.z - value.z) <= plan.depth and (plan.around or ahead >= 0)
        and (not plan.when or plan.when(match, value, enemy, distance))
end

-- Both halves with the MP share between them.
function rules.by_mp(move, id)
    local low, high = tactics.plan(move.low, id), tactics.plan(move.high, id)
    return {near = 0, far = math.huge, depth = whole_stage, around = true, when = function(match, value, enemy)
        return fits(value.mp < 500 * (move.below or 0.8) and low or high, match, value, enemy)
    end}
end

-- move: from a fighter's config; id: what the move keeps in the fighter's memory under.
function tactics.plan(move, id)
    local rule = assert(rules[move.kind], "multiverse-pack: lib/tactics.lua has no rule for " .. tostring(move.kind))
    local plan = rule(move, id)
    plan.keys, plan.mp, plan.weight = move.keys, move.mp or 0, plan.weight or 1
    return plan
end

-- In a form that only ends with a finale he would spend his MP as they come and never have enough for it. So once he is hurt,
-- when MP come back fast, and has some already, he now and then saves up for the finale or for another form. Until then he
-- fights with common blows, which costs him more than it brings: hence not every time.
local spending_time, hurt, begun = 10 * 30, 300, 240
local one_in_five = {[0] = "finale", "shift"}
local function saving_for(value, pack)
    local memory, ends = world.memory(value), false
    for _, plan in ipairs(pack.plans) do ends = ends or plan.goal == "finale" end
    if not ends or value.hp > hurt or value.mp < begun or memory.age - (memory.shifted or 0) < spending_time then return nil end
    if memory.goal_since ~= memory.shifted then
        memory.goal_since, memory.goal = memory.shifted, one_in_five[engine.random(5)]
    end
    return memory.goal
end

local pointless = {[states.falling] = true, [states.lying] = true}

-- Once a frame for every fighter of the pack the computer plays, after the game has chosen his keys.
function tactics.step(match, value)
    local pack = value.record.data.pack
    if #pack.plans == 0 or value.hp <= 0 or value.order_x > constants.no_order
       or value.weapon == constants.record_kinds.heavy_item then return end
    local hits = value.record.frame(value.frame).hits
    local enemy = world.nearest_enemy(match, value, 900)
    if not enemy then return end
    -- In stage mode only the stage's own fighters are enemies.
    if match.mode == constants.modes.stage and (value.team == constants.teams.enemies) == (enemy.team == constants.teams.enemies) then return end
    if pack.move_frames[value.frame] then -- the second half of a leap: a cut on the way down
        if hits.a ~= 0 and value.vy > -8 and math.abs(enemy.x - value.x) < 70 and math.abs(enemy.z - value.z) < 24 then
            value.keys.attack, value.previous_keys.attack = true, false
        end
        return
    end
    if pointless[world.state(enemy)] then return end
    local possible, total, goal = {}, 0, saving_for(value, pack)
    for _, plan in ipairs(pack.plans) do
        if hits[plan.keys] ~= 0 and (not goal or plan.goal == goal) and fits(plan, match, value, enemy) then
            possible[#possible + 1], total = plan, total + plan.weight
        end
    end
    -- About a third of a second on average at the hardest level, more than a second at the easiest.
    if total == 0 or engine.random(10 + (match.ai_skill or 0) * 12) ~= 0 then return end
    local pick = engine.random(total)
    for _, plan in ipairs(possible) do
        pick = pick - plan.weight
        if pick < 0 then
            value.sequences[sequences[plan.keys][enemy.x >= value.x and 1 or 2]] = constants.combo_states.complete
            return
        end
    end
end

return tactics

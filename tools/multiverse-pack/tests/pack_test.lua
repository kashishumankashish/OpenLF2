-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

package.path = ROOT .. "/tools/multiverse-pack/tests/?.lua;" .. package.path
local harness = require("engine")
local need = harness.require
local passed, failed = 0, 0
local function test(name, run)
    harness.seed(7)
    local ok, problem = xpcall(run, debug.traceback)
    if ok then passed = passed + 1 else failed = failed + 1; print("FAILED  " .. name .. "\n" .. tostring(problem)) end
end

local catalog, match, objects = need("base/game/catalog"), need("base/game/match"), need("base/game/objects")
local modes = need("base/game/constants").modes
local world, registry = need("multiverse-pack/lib/world"), need("multiverse-pack/registry")
local fighters = catalog.load()
local place = {}
for index, fighter in ipairs(fighters) do place[fighter.path:match("([^/]+)$")] = index end
local newcomers = {"hellfire-rider", "feral-claws", "star-sentinel", "wand-duelist", "mystic-sorcerer", "chaos-mage"}
local combo = {Fa = 1, Ua = 3, Da = 4, Fj = 5, Uj = 7, Dj = 8, ja = 9}

-- A match of `name` in slot 0 against stand-ins (or `others`) at the given distances to his right.
local function begin(name, distances, others)
    local slots = {[0] = {kind = "human", fighter = place[name], team = 1}}
    for number = 1, #distances do slots[number] = {kind = "human", fighter = place[others or "original1.txt"], team = 2} end
    local state = match.create({mode = modes.versus, difficulty = 1, background = 0, fighters = fighters, backgrounds = catalog.backgrounds(), slots = slots})
    for _ = 1, 12 do match.step(state, {functions = ""}) end -- they start with a small landing
    for index = 0, #distances do
        local value = state.items[index]
        value.frame, value.wait_counter, value.vy = 0, 0, 0.0
        value.x, value.z, value.y, value.vx, value.vz, value.blink = 500.0 + (index > 0 and distances[index] or 0), 400.0, 0.0, 0.0, 0.0, 0
        value.x_int, value.z_int, value.facing = value.x, 400, index == 0 and 0 or 1
        value.mp = 500
    end
    return state, state.items[0], state.items[1], state.items[2]
end
local function step(state, held)
    held = held or {}
    held.functions = ""
    return match.step(state, held)
end
local function use(state, keys) state.items[0].sequences[combo[keys]] = 3 end
-- Runs `count` frames; each(frame) may look at them.
local function run(state, count, each)
    for frame = 1, count do
        step(state)
        if each then each(frame) end
    end
end
local function config(name) return need("multiverse-pack/fighters/" .. name) end
local function special(name, keys, distances, frames, each, others)
    local state, me, enemy, second = begin(name, distances, others)
    use(state, keys)
    run(state, frames or 90, each and function(frame) each(frame, state, me, enemy, second) end)
    return state, me, enemy, second
end
local function lost(value) return value.max_hp - value.hp end

local roster = 22
test("the roster has twenty-two playable fighters, the six new ones among them", function()
    local playable = registry.playable()
    assert(#playable == roster, #playable)
    for _, name in ipairs(newcomers) do assert(place[name], name) end
end)

test("every fighter of the pack does every move without an error, and pays for it", function()
    for _, entry in ipairs(registry.entries()) do
        if entry.fighter and config(entry.fighter).playable ~= false then
            for _, move in ipairs(config(entry.fighter).moves) do
                local state, me = begin(entry.fighter, {90, 200})
                use(state, move.keys)
                local started = false
                run(state, 260, function() started = started or me.record.data.pack.move_frames[me.frame] ~= nil end)
                assert(started, entry.fighter .. ": " .. move.name .. " does not start")
                assert(me.frame < 235 or me.record.data.pack.form or me.y < 0, entry.fighter .. ": " .. move.name .. " does not end")
            end
        end
    end
end)

test("the new fighters have the five moves of the brief, with their price", function()
    for _, name in ipairs(newcomers) do
        local found = {}
        for _, move in ipairs(config(name).moves) do
            found[move.keys] = move
            local state, me = begin(name, {})
            use(state, move.keys)
            step(state) step(state)
            assert(me.mp <= 500 - move.mp + 3 and me.mp >= 500 - move.mp, name .. " " .. move.keys .. " " .. me.mp)
        end
        for _, keys in ipairs({"Fa", "Fj", "Da", "Ua", "ja"}) do assert(found[keys], name .. " " .. keys) end
    end
end)

test("special moves start from real key presses", function()
    for _, name in ipairs(newcomers) do
        local letters = {Fa = {"f", "r", "c"}, Fj = {"f", "r", "b"}, Da = {"f", "d", "c"}, Ua = {"f", "u", "c"}, ja = {"f", "b", "c"}}
        for keys, presses in pairs(letters) do
            local state, me = begin(name, {})
            local id
            for _, letter in ipairs(presses) do
                for _ = 1, 2 do step(state, {[0] = letter}) end
                for _ = 1, 2 do step(state) end
                id = id or me.record.data.pack.move_frames[me.frame]
            end
            assert(id, name .. " " .. keys)
        end
    end
end)

test("every damaging special of the new fighters hurts an enemy it should reach", function()
    local distance = {["hellfire-rider"] = {Fa = 300, Fj = 200, Da = 130, Ua = 50, ja = 90}, ["feral-claws"] = {Fa = 90, Fj = 150, Da = 30, Ua = 110},
        ["star-sentinel"] = {Fa = 200, Fj = 150, Da = 60, Ua = 30, ja = 120}, ["wand-duelist"] = {Fa = 250, Fj = 180, Da = 250, Ua = 40, ja = 400},
        ["mystic-sorcerer"] = {Fa = 250, Fj = 350, Ua = 60, ja = 150}, ["chaos-mage"] = {Fa = 250, Da = 150, Ua = 100, ja = 90}}
    for name, moves in pairs(distance) do
        for keys, away in pairs(moves) do
            local most = 0
            special(name, keys, {away}, 130, function(_, _, _, enemy) most = math.max(most, lost(enemy)) end)
            assert(most >= 10, name .. " " .. keys .. " took " .. most)
        end
    end
end)

test("Sausage Lash pulls closer", function()
    local nearest = 1000
    local _, me, enemy = special("hellfire-rider", "Fa", {280}, 40, function(_, _, a, b) nearest = math.min(nearest, b.x - a.x) end)
    assert(nearest < 270 and enemy.x > me.x, nearest)
end)

local function count_objects(state, part)
    local count = 0
    for index = 0, 399 do
        local value = state.items[index]
        local entry = value and catalog.objects().by_id[value.record.id]
        if entry and entry.path:find(part, 1, true) then count = count + 1 end
    end
    return count
end

test("Flaming Trolley knocks down and leaves fire that goes out", function()
    local fires, down = 0, false
    local state = special("hellfire-rider", "Fj", {150}, 70, function(_, state, _, enemy)
        fires = math.max(fires, count_objects(state, "-patch"))
        down = down or enemy.frame >= 180 and enemy.frame <= 191
    end)
    assert(fires >= 3, fires) assert(down)
    run(state, 90)
    assert(count_objects(state, "-patch") == 0)
end)

test("a fire patch hurts more than once", function()
    local state, _, enemy = special("hellfire-rider", "Da", {130}, 30)
    local first = lost(enemy)
    run(state, 60)
    assert(first > 0 and lost(enemy) >= first + 20, first .. " " .. lost(enemy))
end)

test("Lasso Special hits an enemy in the air several times", function()
    local state, _, enemy = begin("hellfire-rider", {30})
    enemy.y, enemy.vy = -60.0, -6.0
    enemy.frame = 212
    use(state, "Ua")
    local hits, last = 0, enemy.hp
    run(state, 40, function() if enemy.hp < last then hits = hits + 1 end last = enemy.hp end)
    assert(hits >= 2, hits)
end)

test("Pressure Cooker holds, then bursts and knocks down", function()
    local held, down = 0, false
    local _, _, enemy = special("hellfire-rider", "ja", {90}, 90, function(_, _, _, enemy)
        if world.memory(enemy).held_by then held = held + 1 end
        down = down or enemy.frame >= 180 and enemy.frame <= 191
    end)
    assert(held > 30, held) assert(down) assert(lost(enemy) >= 120, lost(enemy))
end)

test("Wolverine's red health heals faster than anyone's", function()
    local function healed(name)
        local state, me = begin(name, {})
        me.hp, me.dark_hp = 200, 400
        run(state, 90)
        return me.hp - 200
    end
    assert(healed("feral-claws") > healed("chaos-merc") and healed("chaos-merc") > healed("storm-god"))
end)

test("Cross Rake goes through two enemies", function()
    local _, _, first, second = special("feral-claws", "Fa", {80, 130}, 60)
    assert(lost(first) > 0 and lost(second) > 0)
end)

test("Spring Fever: faster for eight seconds, heavy blows are not stopped, then all as before", function()
    local state, me = begin("feral-claws", {})
    local usual, walk = me.record, me.record.movement.walking_speed
    use(state, "ja")
    run(state, 40)
    assert(me.record ~= usual and me.record.movement.walking_speed > walk * 1.25)
    assert(me.record.frame(72).resist == 60 and usual.frame(72).resist == nil)
    assert(me.record.frame(61).resist == nil, "light blows can still be stopped")
    assert(count_objects(state, "-aura") == 1)
    run(state, 200)
    assert(me.record ~= usual, "still on after eight seconds less a bit")
    run(state, 30)
    assert(me.record == usual and me.record.movement.walking_speed == walk and count_objects(state, "-aura") == 0)
end)

test("Captain America blocks better", function()
    local function blocks(name)
        local state, me, enemy = begin(name, {45})
        local count = 0
        for _ = 1, 40 do
            me.frame, me.wait_counter, me.vx = 110, 0, 0.0
            enemy.x, enemy.frame, enemy.wait_counter = me.x + 45, 72, 0
            enemy.timer_ec = 0
            me.pair_rest[1], me.hit_lag, enemy.hit_lag = 0, 0, 0
            step(state)
            if me.frame >= 112 and me.frame <= 114 then break end
            count = count + 1
        end
        return count, lost(me)
    end
    local usual, hurt = blocks("mystic-sorcerer")
    local better, less = blocks("star-sentinel")
    assert(better >= usual * 3, usual .. " " .. better)
    assert(less / better < hurt / usual * 0.7, less .. "/" .. better .. " " .. hurt .. "/" .. usual)
end)

test("Revolving Door hits on the way out and back", function()
    local hits, last = 0, 500
    local state = special("star-sentinel", "Fa", {150}, 90, function(_, _, _, enemy)
        if enemy.hp < last then hits = hits + 1 end
        last = enemy.hp
    end)
    assert(hits == 2, hits) assert(count_objects(state, "-boomerang") == 0)
end)

local function shots_get_through(name, keys, wait)
    local state, me, enemy = begin(name, {330}, "portal-scientist")
    enemy.sequences[2] = 3
    run(state, wait)
    if keys then use(state, keys) end
    run(state, 40)
    return lost(me)
end
test("Door to Door, Light Shield and Bubble Burst stop shots", function()
    assert(shots_get_through("star-sentinel", nil, 8) > 0)
    assert(shots_get_through("star-sentinel", "Fj", 8) == 0)
    assert(shots_get_through("wand-duelist", nil, 12) > 0)
    assert(shots_get_through("wand-duelist", "Ua", 12) == 0)
    assert(shots_get_through("mystic-sorcerer", "Ua", 12) == 0)
end)

test("Slammed Door breaks a guard", function()
    local state, _, enemy = begin("star-sentinel", {60})
    use(state, "Da")
    run(state, 30, function() if enemy.frame < 112 and enemy.hp == 500 then enemy.frame, enemy.wait_counter = 110, 0 end end)
    assert(lost(enemy) >= 50, lost(enemy))
end)

test("House Warming goes from the rush into the leap", function()
    local seen, _, me, enemy = {}
    _, me, enemy = special("star-sentinel", "ja", {110}, 130, function(_, _, a)
        local id = a.record.data.pack.move_frames[a.frame]
        if id then seen[id] = true end
    end)
    local count = 0
    for _ in pairs(seen) do count = count + 1 end
    assert(count == 2, count) assert(lost(enemy) > 100, lost(enemy))
end)

test("Helper Box: the box stands there first, the helper comes out of it, and it goes; a hit before the call takes it away", function()
    local function there(state, name)
        for index = 1, 399 do
            local value = state.items[index]
            if value and value.record.data.name == name and value.frame ~= 399 then return value end
        end
    end
    for _, facing in ipairs({0, 1}) do
        local state, me = begin("portal-scientist", {300})
        me.facing = facing
        use(state, "Da")
        step(state) step(state)
        local box = there(state, "Helper Box box")
        assert(box and not there(state, "Jack") and (box.x - me.x) * (facing == 0 and 1 or -1) == 40)
        assert(#box.record.frame(box.frame).bodies == 0 and #box.record.frame(box.frame).interactions == 0)
        run(state, 8)
        local helper = there(state, "Jack")
        assert(helper and there(state, "Helper Box box") and helper.z > box.z and helper.max_hp == 300)
        run(state, 14)
        assert(there(state, "Jack") and not there(state, "Helper Box box"))
    end
    local state, me = begin("portal-scientist", {300})
    use(state, "Da")
    step(state) step(state)
    me.frame, me.wait_counter = 220, 0
    run(state, 3)
    assert(not there(state, "Helper Box box") and not there(state, "Jack"))
end)

test("Red Bolt makes the enemy drop what he holds", function()
    local state, me, enemy = begin("wand-duelist", {200})
    local item = objects.create(state, registry.fighter_id("jack-box"), 1, 0, 2, 900, 0, 480, 0.0, 0.0, 0.0, 0)
    enemy.weapon, enemy.held_item = 1, item
    state.items[item].weapon, state.items[item].holder = -1, 1
    assert(world.disarm(state, enemy) and enemy.weapon == 0 and state.items[item].weapon == 0)
    assert(not world.disarm(state, enemy))
    local called, before = 0, world.disarm
    world.disarm = function(...) called = called + 1 return before(...) end
    use(state, "Fa")
    run(state, 40)
    world.disarm = before
    assert(called == 1 and me.hp == me.max_hp, called)
end)

local function held_for(name, keys, away)
    local count, high = 0, 0
    local _, _, enemy = special(name, keys, {away}, 120, function(_, _, _, enemy)
        if world.memory(enemy).held_by then count = count + 1 end
        high = math.min(high, enemy.y)
    end)
    return count, high, enemy
end
test("Stun Orb stuns for about a second, Kelp Bands for about one and a half", function()
    local rest = held_for("wand-duelist", "Da", 200)
    local kelp = held_for("mystic-sorcerer", "Da", 200)
    assert(rest >= 28 and rest <= 36, rest) assert(kelp >= 40 and kelp <= 48, kelp)
end)

test("being hit frees whoever is held", function()
    local state, _, enemy = special("mystic-sorcerer", "Da", {150}, 25)
    assert(world.memory(enemy).held_by)
    enemy.frame, enemy.wait_counter = 180, 0
    run(state, 3)
    assert(not world.memory(enemy).held_by and count_objects(state, "-grip") == 0)
end)

test("Puppet Drop lifts and slams", function()
    local _, high, enemy = held_for("chaos-mage", "Da", 150)
    assert(high < -80, high) assert(lost(enemy) >= 60, lost(enemy))
end)

test("Silver Stampede throws everyone in the lane", function()
    local _, _, first, second = special("wand-duelist", "ja", {200, 500}, 90)
    assert(lost(first) >= 80 and lost(second) >= 80)
end)

test("Waterspout drags enemies in before it goes off", function()
    local start, closest, before
    special("mystic-sorcerer", "ja", {300}, 90, function(_, _, me, enemy)
        start = start or math.abs(enemy.x - me.x - 120)
        if not before then closest = math.abs(enemy.x - me.x - 120) end
        if lost(enemy) > 0 then before = true end
    end)
    assert(before and closest < start - 100, start .. " " .. closest)
end)

test("Homing Needles find an enemy off the line", function()
    local state, _, enemy = begin("chaos-mage", {260})
    enemy.z, enemy.z_int = 430.0, 430
    use(state, "Fa")
    run(state, 60)
    assert(lost(enemy) > 0)
end)

test("Silk Slip passes through enemies unhurt", function()
    local _, me, enemy = special("chaos-mage", "Fj", {80}, 40)
    assert(me.x > enemy.x and lost(enemy) == 0)
end)

test("Unravel breaks a guard and throws everyone near far away", function()
    local state, _, first, second = begin("chaos-mage", {70, 110})
    use(state, "ja")
    run(state, 26, function() if first.hp == 500 then first.frame, first.wait_counter = 110, 0 end end)
    assert(lost(first) >= 110 and lost(second) >= 110, lost(first) .. " " .. lost(second))
end)

for _, fighter in ipairs({"hellfire-rider", "portal-scientist", "shadow-vigilante", "titan-shifter", "titan-shifter-giant", "wand-duelist", "monster-trainer", "notebook-strategist",
    "crystal-chemist", "echo-ringer", "echo-ringer-beast"}) do
test("the 70 cells of " .. fighter .. ": the config and the packers' layout agree, and every cell is shown somewhere", function()
    local home, form = fighter, nil
    for _, name in ipairs({"titan-shifter", "echo-ringer"}) do
        if fighter:sub(1, #name + 1) == name .. "-" then home, form = name, fighter:sub(#name + 2) end
    end
    local owner, settings = {}, form and config(home).forms[form] or config(fighter)
    for name, list in assert(harness.read(ROOT .. "/mods/multiverse-pack/layouts/" .. fighter .. ".json")):gmatch('"name": "([%w-]+)", "cells": %[([%d, ]+)%]') do
        for cell in list:gmatch("%d+") do
            assert(not owner[tonumber(cell)], cell .. " is in two groups")
            owner[tonumber(cell)] = name
        end
    end
    for cell = 0, 69 do assert(owner[cell], "no group has cell " .. cell) end
    local _, me = begin(home, {})
    if form then _, me = special(home, "ja", {}, 40) end
    local sheet = me.record.data.sheets[1]
    assert(sheet.columns == 10 and sheet.rows == 7)
    local shown = {}
    for index, frame in pairs(me.record.data.frames) do
        assert(frame.picture >= -1 and frame.picture < 70, index)
        shown[frame.picture] = true
    end
    local spare = {} -- the cells of standing that his config leaves out
    if settings.idle then
        for cell = 0, 3 do spare[cell] = true end
        for _, cell in ipairs(settings.idle) do spare[cell] = nil end
        for index = 0, 3 do assert(not spare[me.record.data.frames[index].picture], "he stands in a cell his config leaves out") end
    end
    for cell = 0, 69 do assert(shown[cell] or spare[cell], "nothing shows cell " .. cell) end
    for name, cell in pairs(settings.cells) do assert(cell >= 40 and cell <= 52, name) end
end)
end

test("Rick Sanchez's shots leave the muzzles, and his specials show their own cells", function()
    local shown = {}
    local function look(_, _, me) shown[me.record.frame(me.frame).picture] = true end
    for _, keys in ipairs({"Fa", "Fj", "Da", "Ua", "ja"}) do special("portal-scientist", keys, {200}, 60, look) end
    local state, me = begin("portal-scientist", {})
    me.mp = 100
    use(state, "ja")
    run(state, 60, function() look(nil, nil, me) end)
    for cell = 40, 52 do assert(shown[cell], "cell " .. cell) end
    assert(me.mp >= 300, me.mp)
end)

test("Batman's specials show their own cells, his boomerang leaves his hand and his line starts at the grapple gun", function()
    local shown = {}
    local function look(_, _, me) shown[me.record.frame(me.frame).picture] = true end
    for _, keys in ipairs({"Fa", "Fj", "Da", "Ua", "Uj"}) do special("shadow-vigilante", keys, {250}, 90, look) end
    for cell = 40, 52 do assert(shown[cell], "cell " .. cell) end

    local function find(state, part)
        for index = 0, 399 do
            local value = state.items[index]
            local entry = value and catalog.objects().by_id[value.record.id]
            if entry and entry.path:find(part, 1, true) then return value end
        end
    end
    local first, furthest
    special("shadow-vigilante", "Fa", {}, 90, function(_, state, me)
        local moon = find(state, "boomerang")
        if moon then
            first = first or {moon.x - me.x, me.y - moon.y}
            furthest = math.max(furthest or 0, moon.x - me.x)
        end
    end)
    assert(first[1] >= 36 and first[1] <= 36 + 17 and first[2] == 46, first[1] .. " " .. first[2])
    assert(furthest > 240 and furthest < 330, furthest)

    local starts, kicks = {}, 0
    special("shadow-vigilante", "Fj", {250}, 60, function(_, state, me)
        local line, cell = find(state, "line"), me.record.frame(me.frame).picture
        if line then starts[cell] = me.y - line.y end
        if line and cell == 44 then kicks = kicks + 1 end
    end)
    assert(kicks <= 1, "the line is still there when he kicks")
    assert(starts[42] == 58 and starts[43] == 51, tostring(starts[42]) .. " " .. tostring(starts[43]))
end)

test("Eren Yeager's specials show their own cells, his wire starts at his blades, and he turns into the giant and back", function()
    local shown = {}
    local function look(_, _, me)
        if me.record.data.pack.form then return end
        shown[me.record.frame(me.frame).picture] = true
    end
    for _, keys in ipairs({"Fa", "Fj", "ja"}) do special("titan-shifter", keys, {250}, 90, look) end
    local state, me = begin("titan-shifter", {250})
    use(state, "Uj")
    for frame = 1, 60 do
        step(state, frame > 24 and me.y < 0 and frame % 4 == 0 and {[0] = "c"} or nil)
        look(frame, state, me)
    end
    for cell = 40, 52 do assert(shown[cell], "cell " .. cell) end

    local starts = {}
    special("titan-shifter", "Fa", {250}, 60, function(_, now, value)
        for index = 0, 399 do
            local line = now.items[index]
            local entry = line and catalog.objects().by_id[line.record.id]
            if entry and entry.path:find("line", 1, true) then
                starts[value.record.frame(value.frame).picture] = {line.x - value.x, value.y - line.y}
            end
        end
    end)
    assert(starts[40][1] == 53 and starts[40][2] == 45, starts[40][1] .. " " .. starts[40][2])
    assert(starts[41][1] == 14 and starts[41][2] == 33, starts[41][1] .. " " .. starts[41][2])
    assert(not starts[44] and not starts[49], "the wire is still there when he spins")

    state, me = special("titan-shifter", "ja", {}, 40)
    local giant = me.record
    assert(giant.data.pack.form and giant.data.sheets[1].columns == 10 and giant.data.sheets[1].cell_width == 159)
    me.mp = 10
    run(state, 40)
    local home = me.record
    assert(not home.data.pack.form and home.data.sheets[1].columns == 10 and home.data.sheets[1].cell_width == 119)
    assert(home.frame(me.frame).picture <= 3, home.frame(me.frame).picture)
end)

test("the giant's change and specials show his own cells, and the keys that made him turn him back", function()
    local shown, me = {}, nil
    for _, keys in ipairs({"Ua", "Fj", "ja"}) do
        local state
        state, me = begin("titan-shifter", {250})
        local function look()
            if me.record.data.pack.form then shown[me.record.frame(me.frame).picture] = true end
        end
        use(state, "ja")
        run(state, 40, look)
        assert(me.record.data.pack.form, "he is no giant")
        use(state, keys)
        run(state, 60, look)
    end
    for cell = 40, 52 do assert(shown[cell], "cell " .. cell) end
    assert(not me.record.data.pack.form, "he is still a giant")
end)

test("Harry Potter's specials show their own cells, and his bolts leave the tip of his wand", function()
    local shown = {}
    for _, keys in ipairs({"Fa", "Fj", "Da", "Ua", "ja"}) do
        special("wand-duelist", keys, {}, 90, function(_, _, me) shown[me.record.frame(me.frame).picture] = true end)
    end
    for cell = 40, 52 do assert(shown[cell], "cell " .. cell) end
    for keys, wand in pairs({Fa = {51, 45, 41, 21}, Da = {47, 39, 47, 14}}) do
        local first
        special("wand-duelist", keys, {}, 30, function(_, state, me)
            for index = 0, 399 do
                local shot = state.items[index]
                local entry = shot and catalog.objects().by_id[shot.record.id]
                if entry and entry.path:find("-shot", 1, true) and not first then
                    first = {shot.x - me.x, me.y - shot.y, me.record.frame(me.frame).picture}
                end
            end
        end)
        assert(first and first[1] >= wand[1] and first[1] <= wand[1] + wand[4], keys .. " " .. tostring(first and first[1]))
        assert(first[2] == wand[2] and first[3] == wand[3], first[2] .. " " .. first[3])
    end
end)

test("Light Yagami's specials show their own cells, he writes until the last stroke, and his apple leaves his hand", function()
    local shown = {}
    for _, keys in ipairs({"Fa", "Fj", "Da", "Ua", "ja"}) do
        special("notebook-strategist", keys, {200}, 100, function(_, _, me) shown[me.record.frame(me.frame).picture] = true end)
    end
    for cell = 40, 52 do assert(shown[cell], "cell " .. cell) end
    local order = {}
    special("notebook-strategist", "ja", {200}, 100, function(_, _, me)
        local cell = me.record.frame(me.frame).picture
        if cell >= 40 and order[#order] ~= cell then order[#order + 1] = cell end
    end)
    local count = #order
    assert(order[1] == 48 and order[2] == 49 and order[count - 1] == 51 and order[count] == 52, table.concat(order, " "))
    local first
    special("notebook-strategist", "Da", {}, 30, function(_, state, me)
        for index = 0, 399 do
            local shot = state.items[index]
            local entry = shot and catalog.objects().by_id[shot.record.id]
            if entry and entry.path:find("-shot", 1, true) then
                first = first or {shot.x - me.x, me.y - shot.y, me.record.frame(me.frame).picture}
            end
        end
    end)
    assert(first[1] >= 26 and first[1] <= 39 and first[2] >= 45 and first[2] <= 48 and first[3] == 45, table.concat(first, " "))
end)

test("Ash Ketchum's specials show their own cells, and his capsules leave his hand and open where they always did", function()
    local shown = {}
    -- keys = {hand x, hand y, the cell he throws in, how far he throws, how high it opens, what comes out}
    for keys, want in pairs({Fa = {36, 41, 42, 54, 0, "-assist"}, Fj = {40, 25, 44, 54, 0, "-assist"}, Da = {34, 48, 45, 64, 0, "-assist"},
        Ua = {22, 8, 47, 69, 0, "-assist"}, ja = {14, 78, 50, 54, 150, "-drop"}}) do
        local first, last, came
        special("monster-trainer", keys, {}, 90, function(_, state, me)
            shown[me.record.frame(me.frame).picture] = true
            for index = 0, 399 do
                local value = state.items[index]
                local entry = value and catalog.objects().by_id[value.record.id]
                if entry and entry.path:find("-toss", 1, true) then
                    last = {value.x - me.x, me.y - value.y, me.record.frame(me.frame).picture}
                    first = first or last
                elseif entry and entry.path:find(want[6], 1, true) then came = came or value.x - me.x end
            end
        end)
        -- It may have flown for one frame when it is first seen.
        assert(first and math.abs(first[1] - want[1]) <= 8 and math.abs(first[2] - want[2]) <= 16 and first[3] == want[3],
            keys .. " " .. table.concat(first or {}, " "))
        assert(math.abs(last[1] - want[4]) <= 8 and math.abs(last[2] - want[5]) <= 16, keys .. " " .. table.concat(last, " "))
        assert(came and came >= want[4] - 1 and came <= want[4] + 18, keys .. " " .. tostring(came))
    end
    for cell = 40, 52 do assert(shown[cell], "cell " .. cell) end
end)

test("Ash Ketchum's vines hurt while they are tall, and every picture of what he calls is seen", function()
    for keys, pictures in pairs({Fa = 4, Fj = 4, Da = 4, Ua = 5, ja = 2}) do
        local seen, count, hurt = {}, 0, nil
        special("monster-trainer", keys, {75}, 90, function(_, state, _, enemy)
            for index = 0, 399 do
                local value = state.items[index]
                local entry = value and catalog.objects().by_id[value.record.id]
                if entry and (entry.path:find("-assist", 1, true) or entry.path:find("-drop", 1, true)) then
                    local picture = value.record.frame(value.frame).picture
                    if picture >= 0 and not seen[picture] then seen[picture], count = true, count + 1 end
                    if keys == "Ua" and not hurt and lost(enemy) > 0 then hurt = picture end
                end
            end
        end)
        assert(count == pictures, keys .. " shows " .. count)
        assert(keys ~= "Ua" or hurt and hurt >= 3, tostring(hurt))
    end
end)

test("Heisenberg's specials show their own cells, let go in the right one, and his flask leaves his hand", function()
    local shown = {}
    -- keys = {the cell something first appears in, what, pixels in front of him, pixels above the ground}
    for keys, want in pairs({Fa = {42, "-lob", 20, 52}, Fj = {44, "-assist", 34, 0}, Da = {46, "-toss", 36, 43}, Ua = {48, "-shot", 26, 45},
        ja = {51, "-turret", 52, 0}}) do
        local first
        special("crystal-chemist", keys, {}, 90, function(_, state, me)
            shown[me.record.frame(me.frame).picture] = true
            for index = 0, 399 do
                local value = state.items[index]
                local entry = value and catalog.objects().by_id[value.record.id]
                if not first and entry and entry.path:find(want[2], 1, true) then
                    first = {me.record.frame(me.frame).picture, value.x - me.x, me.y - value.y}
                end
            end
        end)
        -- It may have moved for one frame when it is first seen.
        assert(first and first[1] == want[1] and math.abs(first[2] - want[3]) <= 13 and math.abs(first[3] - want[4]) <= 12,
            keys .. " " .. table.concat(first or {}, " "))
    end
    for cell = 40, 52 do assert(shown[cell], "cell " .. cell) end
end)

test("the two floating fighters glide in one picture", function()
    for _, name in ipairs({"mystic-sorcerer", "chaos-mage"}) do
        local _, me = begin(name, {})
        for index = 9, 11 do
            local frame = me.record.frame(index)
            assert(frame.picture == 3 and frame.center_y > me.record.frame(0).center_y, name)
        end
    end
end)

test("the computer plays every new fighter for a minute and uses all kinds of moves", function()
    for number, name in ipairs(newcomers) do
        harness.seed(100 + number)
        local slots = {[0] = {kind = "computer", fighter = place[name], team = 1},
            {kind = "computer", fighter = place[newcomers[number % 6 + 1]], team = 2}}
        local state = match.create({mode = modes.versus, difficulty = 0, background = 0, fighters = fighters, backgrounds = catalog.backgrounds(), slots = slots})
        local me, seen, count = state.items[10], {}, 0
        for _ = 1, 1800 do
            for _, index in ipairs({10, 11}) do
                local value = state.items[index]
                if value then value.hp, value.dark_hp, value.mp = value.max_hp, value.max_hp, 500 end
            end
            step(state)
            local id = me.record.data.pack.move_frames[me.frame]
            if id and not seen[id] then seen[id], count = true, count + 1 end
        end
        assert(count >= 4, name .. " used " .. count)
        assert(state.items[10] == me and me.x == me.x, name)
    end
end)

test("nothing piles up in a match of eight", function()
    local slots = {}
    for number = 0, 7 do slots[number] = {kind = "computer", fighter = place[newcomers[number % 6 + 1]], team = number % 2 + 1} end
    local state = match.create({mode = modes.versus, difficulty = 0, background = 0, fighters = fighters, backgrounds = catalog.backgrounds(), slots = slots})
    local most, began = 0, os.clock()
    for _ = 1, 1800 do
        for index = 10, 17 do
            local value = state.items[index]
            if value then value.hp, value.mp = value.max_hp, 500 end
        end
        step(state)
        local count = 0
        for index = 0, 399 do if state.items[index] then count = count + 1 end end
        most = math.max(most, count)
    end
    print(string.format("eight fighters: at most %d things at once, %.2f ms a frame", most, (os.clock() - began) / 1.8))
    assert(most < 150, most)
end)

-- ---- The off-duty hero ---------------------------------------------------------------------------------------------
-- Everything here goes by his folder name, so that his name and his pictures can change.
local hero = "off-duty-hero"
local function heard(state, part)
    for _, sound in ipairs(state.sound_order or {}) do
        if tostring(sound.resource):find(part, 1, true) then return true end
    end
    return false
end
-- The sounds of one frame, before they are played.
local function listen(state, seen)
    for _, sound in ipairs(state.sound_order or {}) do seen[tostring(sound.resource):match("([^/]+)%.wav$")] = true end
    state.sound_queue, state.sound_order = nil, nil
end

test("the off-duty hero is as sturdy as any fighter: health, MP, speed, stagger, falls and getting up", function()
    local _, me, other = begin(hero, {100})
    assert(me.max_hp == other.max_hp and me.max_hp == 500 and me.mp == 500)
    assert(me.record.data.guard_limit == nil, "his guard is better than the usual one")
    for index, frame in pairs(me.record.data.frames) do assert(not frame.resist, "a hit does not stop him in frame " .. index) end
    for index = 110, 234 do
        local mine, usual = me.record.data.frames[index], other.record.data.frames[index]
        assert((mine == nil) == (usual == nil), index)
        if mine then
            assert(mine.wait == usual.wait and mine.next == usual.next and mine.state == usual.state, "frame " .. index)
            assert(#mine.bodies == #usual.bodies, "frame " .. index)
        end
    end
    for index = 60, 79 do
        local mine, usual = me.record.data.frames[index], other.record.data.frames[index]
        assert(mine.wait == usual.wait, index)
        for number, attack in ipairs(mine.interactions) do
            assert(attack.injury == usual.interactions[number].injury and attack.zwidth == usual.interactions[number].zwidth, index)
        end
    end
end)

test("his lunge does one and a half punches and makes the enemy skid on his feet", function()
    local function strike(name, frame)
        local state, me, enemy = begin(name, {45})
        me.frame = frame
        local lowest = 0
        run(state, 50, function() lowest = math.min(lowest, enemy.y) end)
        return 500 - enemy.hp, enemy.x - 545, lowest
    end
    local _, me = begin(hero, {})
    local punch, lunge = me.record.frame(61).interactions[1], me.record.frame(86).interactions[1]
    assert(lunge.injury == math.floor(punch.injury * 1.5 + 0.5), lunge.injury)
    local _, pushed = strike(hero, 60)
    local _, skid, lowest = strike(hero, 85)
    assert(skid > 150 and skid > pushed * 4, skid .. " after a punch " .. pushed)
    assert(lowest == 0, "he is off his feet")
end)

test("his flurry goes on for as long as Attack is tapped, for more MP, and only in front of him", function()
    local function flurry(tapping, distance, z)
        local state, me, enemy = begin(hero, {distance})
        enemy.z, enemy.z_int = 400.0 + (z or 0), 400 + (z or 0)
        use(state, "Fa")
        local damage, last, frames = 0, enemy.hp, 0
        for frame = 1, 260 do
            step(state, tapping and frame > 6 and frame % 4 < 2 and {[0] = "c"} or nil)
            damage, last = damage + math.max(0, last - enemy.hp), enemy.hp
            if me.record.data.pack.move_frames[me.frame] then frames = frame
            elseif frame > 8 then break end
        end
        return damage, me.mp_spent, frames
    end
    local short, cheap, brief = flurry(false, 40)
    local long, dear, lasting = flurry(true, 40)
    assert(cheap == 40 and dear == 40 + 3 * 12, cheap .. " " .. dear)
    assert(long > short * 1.5 and lasting > brief, short .. " " .. long)
    assert(long <= 175, "too much for " .. dear .. " MP: " .. long)
    assert(flurry(false, -40) == 0, "it hits behind him")
    assert(flurry(false, 40, 17) == 0, "a step to the side does not help")
end)

test("his gust of air bursts together with an enemy's shot", function()
    local state, me, enemy = begin(hero, {300}, "wand-duelist")
    use(state, "Ua")
    enemy.sequences[combo.Fa + 1] = 3
    local gust, bolt, met = false, false, false
    run(state, 60, function()
        for index = 0, 399 do
            local value = state.items[index]
            local entry = value and catalog.objects().by_id[value.record.id]
            if entry and entry.path:find("-shot", 1, true) then
                local mine = entry.path:find(hero, 1, true) ~= nil
                gust, bolt = gust or mine, bolt or not mine
                if value.frame >= 10 then met = true end
            end
        end
    end)
    assert(gust and bolt and met, tostring(gust) .. tostring(bolt) .. tostring(met))
    assert(lost(me) == 0 and lost(enemy) == 0)
end)

test("Floor Flip throws a whole group high into the air", function()
    local state, _, first, second = begin(hero, {70, 150})
    use(state, "Da")
    local high = {0, 0}
    run(state, 70, function() high = {math.min(high[1], first.y), math.min(high[2], second.y)} end)
    assert(high[1] < -60 and high[2] < -60, high[1] .. " " .. high[2])
    assert(lost(first) > 0 and lost(first) <= 170 and lost(second) > 0, lost(first))
end)

test("Side Hops go down the lane or across the stage, leave pictures that hurt a little, and end with a pause", function()
    local state, me, enemy = begin(hero, {120})
    use(state, "Fj")
    local images, damage, last = 0, 0, enemy.hp
    run(state, 90, function()
        images = math.max(images, count_objects(state, "-image"))
        damage, last = damage + math.max(0, last - enemy.hp), enemy.hp
    end)
    assert(me.x > 700 and math.abs(me.z - 400) < 30, me.x .. " " .. me.z)
    assert(images >= 3 and damage > 0 and damage <= 60, images .. " " .. damage)
    assert(count_objects(state, "-image") == 0)
    state, me = begin(hero, {})
    use(state, "Dj")
    run(state, 60)
    assert(math.abs(me.z - 400) > 60 and math.abs(me.x - 500) < 90, me.x .. " " .. me.z)
    -- He can be hit on the way.
    state, me, enemy = begin(hero, {60})
    use(state, "Dj")
    run(state, 8)
    enemy.x, enemy.z, enemy.frame = me.x + 35, me.z, 61
    enemy.x_int, enemy.z_int = math.floor(enemy.x), math.floor(enemy.z)
    run(state, 3)
    assert(lost(me) > 0)
end)

test("the big punch: all his MP, no guard stops it, a full enemy survives it, and those behind take the wave", function()
    local state, me, enemy, behind = begin(hero, {50, 170})
    behind.z, behind.z_int = 455.0, 455
    use(state, "ja")
    local face, froze, least, at = false, 0, 500, 0
    run(state, 110, function(frame)
        enemy.keys.defend = true
        if enemy.frame < 110 and enemy.y == 0 and lost(enemy) == 0 then enemy.frame, enemy.wait_counter = 110, 0 end
        face = face or count_objects(state, "-cutin") == 1
        if frame == 3 then assert(me.mp <= 5, me.mp) end
        if enemy.hit_lag ~= 0 then froze = froze + 1 end
        if enemy.hp < least then least, at = enemy.hp, frame end
    end)
    assert(face and count_objects(state, "-cutin") == 0)
    assert(500 - least == 240, 500 - least)
    assert(at >= 34, "too quick: " .. at)
    assert(froze >= 7, froze)
    assert(lost(behind) > 30 and lost(behind) <= 45, lost(behind))
    assert(behind.x > 600)
    state, me = begin(hero, {})
    me.mp = 499
    use(state, "ja")
    step(state) step(state)
    assert(me.frame < 235, "he can do it with less")
end)

test("the big punch is stopped by a hit and misses whoever steps aside", function()
    local state, me, enemy = begin(hero, {50})
    use(state, "ja")
    run(state, 15)
    enemy.frame, enemy.x = 61, me.x + 40
    enemy.x_int = math.floor(enemy.x)
    run(state, 4)
    assert(lost(me) > 0 and me.record.data.pack.move_frames[me.frame] == nil)
    run(state, 80)
    assert(lost(enemy) == 0 and count_objects(state, "-cutin") == 0)
    state, me, enemy = begin(hero, {50})
    use(state, "ja")
    run(state, 30)
    enemy.z, enemy.z_int = 418.0, 418
    local least = 500
    run(state, 6, function() least = math.min(least, enemy.hp) end)
    assert(least == 500, "the punch itself is too deep")
end)

test("his blows and his guard have their own sounds, and nobody else's change", function()
    local function sounds_of(name, frame, guarded)
        local state, me, enemy = begin(guarded and "original1.txt" or name, {40}, guarded and name or nil)
        if guarded then enemy.frame = 110 end
        me.frame = frame
        local seen = {}
        listen(state, {})
        run(state, 6, function() listen(state, seen) end)
        return seen
    end
    local mine, other = sounds_of(hero, 60), sounds_of("wand-duelist", 60)
    assert(mine["fx-slap"] and not mine["001"] and other["001"] and not other["fx-slap"])
    mine, other = sounds_of(hero, 60, true), sounds_of("wand-duelist", 60, true)
    assert(mine["fx-thud"] and not mine["002"] and other["002"] and not other["fx-thud"])
end)

-- Beats `value` as the game does: a blow with nothing left.
local function beat(value) value.hp, value.dark_hp, value.frame, value.vy, value.y, value.wait_counter = 0, 0, 180, -4.0, -1.0, 0 end

test("beaten, he sits up, panics and runs off the screen, and the round ends as always", function()
    local ended = {}
    for number, name in ipairs({hero, "wand-duelist"}) do
        local state, me = begin(name, {200})
        beat(me)
        local cells, most, away = {}, 0, 0
        for frame = 1, 400 do
            step(state)
            most = math.max(most, count_objects(state, "-runner"))
            for index = 0, 399 do
                local value = state.items[index]
                local entry = value and catalog.objects().by_id[value.record.id]
                if entry and entry.path:find("-runner", 1, true) then
                    cells[value.record.frame(value.frame).picture], away = true, math.abs(value.x - 500)
                end
            end
            if state.round_counter >= 100 and not ended[number] then ended[number] = frame end
        end
        assert(world.state(me) == 14 and state.winner == 2, name .. " " .. tostring(state.winner))
        assert(count_objects(state, "-runner") == 0)
        if name == hero then
            assert(most == 1 and cells[66] and cells[50] and cells[51] and cells[52] and away > 400, away)
            assert(me.record.frame(me.frame).picture == -1)
        else
            assert(most == 0 and me.record.frame(me.frame).picture >= 0)
        end
    end
    assert(ended[1] and ended[1] == ended[2], tostring(ended[1]) .. " " .. tostring(ended[2]))
end)

test("two of him run off without mixing up, and one who gets another chance comes back", function()
    local state, me, other = begin(hero, {150}, hero)
    beat(me) beat(other)
    local most = 0
    run(state, 60, function() most = math.max(most, count_objects(state, "-runner")) end)
    assert(most == 2, most)
    run(state, 200)
    assert(count_objects(state, "-runner") == 0)
    state, me = begin(hero, {150})
    beat(me)
    run(state, 40)
    assert(count_objects(state, "-runner") == 1)
    me.hp, me.dark_hp = 5, 5 -- as survival stages do
    run(state, 60)
    assert(count_objects(state, "-runner") == 0 and me.frame < 235 and me.record.frame(me.frame).picture >= 0, me.frame)
    beat(me)
    run(state, 40)
    assert(count_objects(state, "-runner") == 1, "the second time")
end)

test("all his own cells are seen", function()
    local shown = {}
    for _, keys in ipairs({"Fa", "Ua", "Da", "Fj", "ja"}) do
        special(hero, keys, {}, 120, function(_, _, me) shown[me.record.frame(me.frame).picture] = true end)
    end
    for cell = 40, 49 do assert(shown[cell], "cell " .. cell) end
end)

test("the computer plays him, and in stage mode's teams his moves do not hurt his friends", function()
    harness.seed(5)
    local slots = {[0] = {kind = "computer", fighter = place[hero], team = 1}, {kind = "computer", fighter = place["wand-duelist"], team = 2}}
    local state = match.create({mode = modes.versus, difficulty = 0, background = 0, fighters = fighters, backgrounds = catalog.backgrounds(), slots = slots})
    local me, seen, count = state.items[10], {}, 0
    for _ = 1, 2400 do
        for _, index in ipairs({10, 11}) do
            local value = state.items[index]
            if value then value.hp, value.dark_hp, value.mp = 150, value.max_hp, 500 end
        end
        step(state)
        local id = me.record.data.pack.move_frames[me.frame]
        if id and not seen[id] then seen[id], count = true, count + 1 end
    end
    assert(count >= 5, count)
    for _, keys in ipairs({"Fa", "Ua", "Da", "Fj", "ja"}) do
        local friends, _, friend = begin(hero, {60})
        friend.team = 1
        use(friends, keys)
        run(friends, 110)
        assert(lost(friend) == 0, keys)
    end
end)

-- ---- The lamplighter and his four forms -----------------------------------------------------------------------------
local lamp = "lamplighter"
local form_names = {"calder", "whisk", "dunmore", "agate"}
local way_in = {calder = "Fa", whisk = "Ua", dunmore = "Da", agate = "ja"}
-- Which of the five he is, by his sheet: "" for himself.
local function body_of(value) return value.record.data.sheets[1].path:match("lamplighter%-?(%a*)%.bmp$") end
local function move_id(value) return value.record.data.pack.move_frames[value.frame] end
-- As `begin`, but already in one of his forms.
local function begin_as(form, distances, others)
    local state, me, enemy, second = begin(lamp, distances, others)
    if form then me.record, me.frame = objects.record(state, registry.form_id(lamp, form)), 0 end
    return state, me, enemy, second
end
local function found(list, keys) for _, move in ipairs(list) do if move.keys == keys then return move end end end

test("the lamplighter turns into each form with its own keys for 150 MP, and nothing heals or fills up", function()
    for form, keys in pairs(way_in) do
        local state, me = begin(lamp, {})
        me.hp, me.dark_hp = 137, 300
        use(state, keys)
        local spent
        run(state, 14, function(frame) if frame == 2 then spent = 500 - me.mp end end)
        assert(spent == 150, form .. " costs " .. tostring(spent))
        assert(body_of(me) == form, form .. ": he is " .. body_of(me))
        run(state, 20)
        assert(me.hp <= 137 + 3 and me.dark_hp == 300 and me.max_hp == 500 and me.mp < 420, form .. " " .. me.hp .. " " .. me.mp)
        assert(me.frame < 235, form .. ": he does not come to a stand")
        state, me = begin(lamp, {})
        me.mp = 149
        use(state, keys)
        step(state)
        assert(me.frame < 235, form .. " for less than 150 MP")
    end
end)

test("the light of the change pushes everyone near away and does not hurt", function()
    local state, _, before, behind = begin(lamp, {50, -50})
    use(state, "Fa")
    run(state, 30)
    assert(lost(before) == 0 and lost(behind) == 0, lost(before) .. " " .. lost(behind))
    assert(before.x > 570 and behind.x < 430, before.x .. " " .. behind.x)
    local _, _, far = special(lamp, "Fa", {260}, 30)
    assert(far.x == 760)
end)

test("a form lasts with no MP left, and no key brings him back for free", function()
    for _, form in ipairs(form_names) do
        local state, me = begin_as(form, {})
        for _, keys in ipairs({"Fa", "Ua", "Da", "Fj", "Uj", "Dj", "ja"}) do
            me.mp = 0
            use(state, keys)
            run(state, 25)
            assert(body_of(me) == form, form .. " " .. keys)
        end
        me.mp = 0
        run(state, 300)
        assert(body_of(me) == form and me.mp > 60, form .. ": MP do not come back: " .. me.mp)
        for _, move in ipairs(config(lamp).forms[form].moves) do
            assert(move.mp >= 100 and (move.kind ~= "shift" or move.mp == 250) and (move.keys ~= "ja" or move.kind == "finale" and move.mp == 400), move.name)
        end
    end
end)

test("the last move of a form costs 400 MP and brings him back, tired for a moment and open to a blow", function()
    for _, form in ipairs(form_names) do
        local state, me = begin_as(form, {80})
        me.hp = 200
        use(state, "ja")
        local back, tired, red
        run(state, 170, function(frame)
            if frame == 2 then assert(me.mp <= 102, form .. " " .. me.mp) end
            if not back and body_of(me) == "" then back = frame end
            if body_of(me) == "" and me.frame >= 235 then
                tired = (tired or 0) + 1
                assert(#me.record.frame(me.frame).bodies == 1, "nothing can hit him")
            end
            for _, sound in ipairs(state.sound_order or {}) do red = red or tostring(sound.resource):find("fx-lamp-off", 1, true) ~= nil end
        end)
        assert(back, form .. ": he does not come back")
        assert(tired >= 20 and tired <= 40, form .. ": tired for " .. tostring(tired))
        assert(red, form .. ": the lantern does not go out")
        assert(me.frame < 235 and me.hp >= 200 and me.hp <= 220 and me.mp < 300, form .. " " .. me.hp .. " " .. me.mp)
    end
end)

test("a hit stops the last move before it goes off, but not the way back once it has", function()
    for _, form in ipairs(form_names) do
        local state, me = begin_as(form, {})
        use(state, "ja")
        run(state, 10)
        assert(move_id(me), form)
        me.frame, me.wait_counter = 220, 0
        run(state, 60)
        assert(body_of(me) == form, form .. ": he is back without having done anything")
        state, me = begin_as(form, {})
        use(state, "ja")
        for _ = 1, 60 do
            step(state)
            if world.memory(me).spent then break end
        end
        assert(world.memory(me).spent, form .. " never goes off")
        me.frame, me.wait_counter = 220, 0
        run(state, 90)
        assert(body_of(me) == "", form .. ": a hit saved him from the way back")
    end
end)

test("250 MP turn one form straight into another, also out of a blow or a move, but not out of the last one", function()
    local quick = {calder = {Uj = "whisk", Dj = "dunmore", Fj = "agate"}, whisk = {Fj = "calder", Dj = "dunmore", Uj = "agate"},
        dunmore = {Fj = "calder", Uj = "whisk", Dj = "agate"}, agate = {Fj = "calder", Uj = "whisk", Dj = "dunmore"}}
    for from, ways in pairs(quick) do
        for keys, to in pairs(ways) do
            local state, me = begin_as(from, {})
            me.hp = 90
            use(state, keys)
            run(state, 3)
            assert(me.mp_spent == 250, me.mp_spent)
            run(state, 12)
            assert(body_of(me) == to and me.hp < 95, from .. " " .. keys .. " " .. body_of(me))
            state, me = begin_as(from, {})
            me.mp = 249
            use(state, keys)
            run(state, 12)
            assert(body_of(me) == from)
            state, me = begin_as(from, {})
            me.frame = 61
            use(state, keys)
            run(state, 14)
            assert(body_of(me) == to, "out of a punch: " .. from .. " " .. keys)
            state, me = begin_as(from, {})
            use(state, "Fa")
            run(state, 6)
            assert(move_id(me), from)
            use(state, keys)
            run(state, 14)
            assert(body_of(me) == to, "out of a move: " .. from .. " " .. keys)
            state, me = begin_as(from, {})
            use(state, "ja")
            run(state, 6)
            me.mp = 500
            use(state, keys)
            run(state, 12)
            assert(body_of(me) == from, "out of the last move: " .. from .. " " .. keys)
        end
    end
end)

test("every move of the four forms starts, costs what it says, ends, and hurts whom it should reach", function()
    local reaches = {calder = {Fa = 250, Da = 90, ja = 120}, whisk = {Fa = 180, Da = 150, ja = 250}, dunmore = {Fa = 220, Da = 120, ja = 70},
        agate = {Fa = 250, Ua = 45, Da = 130, ja = 160}}
    local prices = {calder = {Fa = 100, Da = 150, ja = 400}, whisk = {Fa = 125, Da = 150, ja = 400}, dunmore = {Fa = 150, Da = 150, ja = 400},
        agate = {Fa = 100, Ua = 125, Da = 150, ja = 400}}
    for form, moves in pairs(reaches) do
        for keys, away in pairs(moves) do
            assert(found(config(lamp).forms[form].moves, keys).mp == prices[form][keys], form .. " " .. keys)
            local state, me, enemy = begin_as(form, {away})
            use(state, keys)
            local most, spent = 0, nil
            run(state, 180, function(frame)
                if frame == 2 then spent = 500 - me.mp end
                most = math.max(most, lost(enemy))
            end)
            assert(spent and math.abs(spent - prices[form][keys]) <= 1, form .. " " .. keys .. " costs " .. tostring(spent))
            assert(most >= 10 and most <= 290, form .. " " .. keys .. " took " .. most)
            assert(me.frame < 235, form .. " " .. keys .. " does not end")
        end
    end
end)

test("he and his forms trade speed, weight, reach and guard against each other", function()
    local state = begin(lamp, {})
    local data_of = {[""] = state.items[0].record.data}
    for _, form in ipairs(form_names) do data_of[form] = objects.record(state, registry.form_id(lamp, form)).data end
    local function speed(form) return data_of[form].movement.running_speed end
    assert(speed("whisk") > speed("") and speed("") > speed("calder") and speed("calder") > speed("agate") and speed("agate") > speed("dunmore"))
    local function blow(form) return data_of[form].frames[61].interactions[1] end
    assert(blow("whisk").injury < blow("").injury and blow("").injury < blow("calder").injury and blow("dunmore").injury > blow("agate").injury)
    assert(blow("agate").width > blow("calder").width)
    local function width(form) return data_of[form].frames[0].bodies[1].width end
    assert(width("dunmore") > width("") * 1.2 and width("agate") == width(""))
    assert(data_of.dunmore.guard_limit >= 75 and data_of.agate.guard_limit >= 75 and data_of[""].guard_limit == nil and data_of.whisk.guard_limit < 31)
    for form, data in pairs(data_of) do assert(data.max_hp == nil, form .. " has other health") end
end)

test("his roll cannot be hit on the way, and can before and after", function()
    for _, keys in ipairs({"Fj", "Dj"}) do
        local state, me = begin(lamp, {})
        use(state, keys)
        local safe, open = 0, 0
        for _ = 1, 40 do
            step(state)
            if move_id(me) then
                if #me.record.frame(me.frame).bodies == 0 then safe = safe + 1 else open = open + 1 end
            end
        end
        assert(safe >= 8 and safe <= 14 and open >= 5, safe .. " " .. open)
        assert(me.mp == 500 and math.abs(me.x - 500) + math.abs(me.z - 400) > 50, me.x .. " " .. me.z)
    end
end)

test("running and Attack: the skid goes under a shot at chest height, and each form has a run of its own", function()
    for _, form in ipairs({false, "calder", "whisk", "dunmore", "agate"}) do
        local state, me, enemy = begin_as(form, {150})
        me.frame, me.vx = 9, 10.0
        step(state, {[0] = "c"}) step(state, {[0] = "c"})
        assert(move_id(me) == "charge", tostring(form))
        local embers = 0
        run(state, 40, function() embers = math.max(embers, count_objects(state, "charge-patch")) end)
        assert(lost(enemy) > 0 and me.x > 600 and me.mp == 500, tostring(form) .. " " .. me.x)
        assert((embers >= 2) == (form == "calder"), tostring(form) .. " " .. embers)
    end
    local state, me = begin(lamp, {})
    me.frame = 85
    run(state, 6)
    assert(me.record.frame(me.frame).body_bounds.height < 40)
end)

test("Spit Sparks: one shot, and up to three for as long as Attack is tapped, for the same MP", function()
    local function volley(tapping)
        local state, me = begin_as("calder", {})
        use(state, "Fa")
        local shots, seen = 0, {}
        for frame = 1, 50 do
            step(state, tapping and frame % 4 < 2 and move_id(me) and {[0] = "c"} or nil)
            for index = 0, 399 do
                local value = state.items[index]
                local entry = value and catalog.objects().by_id[value.record.id]
                if entry and entry.path:find("-shot", 1, true) and not seen[value] then seen[value], shots = true, shots + 1 end
            end
        end
        return shots, me.mp_spent
    end
    local few, price = volley(false)
    local many, same = volley(true)
    assert(few == 1 and many == 3 and price == 100 and same == 100, few .. " " .. many .. " " .. price .. " " .. same)
end)

test("the third fiery blow sets on fire, the first two do not", function()
    local _, _, enemy = begin_as("calder", {})
    local state, me
    for _, frame in ipairs({60, 65, 70}) do
        state, me, enemy = begin_as("calder", {40})
        me.frame = frame
        local burning = false
        run(state, 12, function() burning = burning or enemy.frame >= 203 and enemy.frame <= 206 end)
        assert(lost(enemy) > 0 and burning == (frame == 70), "frame " .. frame)
    end
end)

test("the speed form leaves blue and black pictures of itself", function()
    local function seen(state, frames)
        local cells = {}
        run(state, frames, function()
            for index = 0, 399 do
                local value = state.items[index]
                local file = value and value.record.data.sheets[1] and value.record.data.sheets[1].path:match("fx%-lamp%-%a+")
                if file then cells[file .. value.record.frame(value.frame).picture] = true end
            end
        end)
        return cells
    end
    for keys, first in pairs({Fa = 0, ja = 2}) do
        local state = begin_as("whisk", {})
        use(state, keys)
        local cells = seen(state, 60)
        assert(cells["fx-lamp-shade" .. first] and cells["fx-lamp-shade" .. first + 1], keys)
    end
end)

test("Dust Devil drags in from both sides, then throws up", function()
    local state, me, before, behind = begin_as("whisk", {170, -170})
    use(state, "Da")
    run(state, 28)
    assert(before.x - me.x < 90 and me.x - behind.x < 90, before.x - me.x .. " " .. me.x - behind.x)
    local high = 0
    run(state, 30, function() high = math.min(high, before.y, behind.y) end)
    assert(high < -50 and lost(before) > 0 and lost(behind) > 0, high)
end)

test("Double Applause bursts a shot on its way and throws back", function()
    local state, me, enemy = begin_as("dunmore", {330}, "portal-scientist")
    enemy.sequences[2] = 3
    run(state, 2)
    use(state, "Fa")
    run(state, 45)
    assert(lost(me) == 0, lost(me))
    local _, _, near = begin_as("dunmore", {})
    state, me, near = begin_as("dunmore", {120})
    use(state, "Fa")
    run(state, 60)
    assert(near.x > 720 and lost(near) > 0, near.x)
end)

test("Return to Sender: shots fly back and hurt the one who fired them", function()
    local state, me, enemy = begin_as("agate", {330}, "wand-duelist")
    enemy.sequences[2] = 3
    run(state, 9)
    use(state, "Ua")
    run(state, 70)
    assert(lost(me) == 0 and lost(enemy) > 0, lost(me) .. " " .. lost(enemy))
    -- Without the shield they hit him.
    state, me, enemy = begin_as("agate", {330}, "wand-duelist")
    enemy.sequences[2] = 3
    run(state, 60)
    assert(lost(me) > 0 and lost(enemy) == 0)
    -- The later shots of a volley burst on the ones already on their way back, and none gets through.
    state, me, enemy = begin_as("agate", {330}, "portal-scientist")
    enemy.sequences[2] = 3
    run(state, 9)
    use(state, "Ua")
    run(state, 70)
    assert(lost(me) == 0, lost(me))
    -- Whoever runs into it is pushed away.
    state, me, enemy = begin_as("agate", {45})
    use(state, "Ua")
    run(state, 40)
    assert(enemy.x > 580 and lost(enemy) > 0 and lost(enemy) < 20, enemy.x .. " " .. lost(enemy))
end)

test("The Anvil goes through a guard, and Cathedral hits more than once", function()
    local state, me, enemy = begin_as("dunmore", {70})
    use(state, "ja")
    local at
    run(state, 60, function(frame)
        if lost(enemy) == 0 then enemy.frame, enemy.wait_counter = 110, 0 elseif not at then at = frame end
    end)
    assert(at and at >= 30 and lost(enemy) >= 200, tostring(at) .. " " .. lost(enemy))
    assert(body_of(me) == "" or move_id(me))
    local hits, last = 0, 500
    state, me, enemy = begin_as("agate", {150})
    use(state, "ja")
    run(state, 90, function() if enemy.hp < last - 2 then hits = hits + 1 end last = enemy.hp end)
    assert(hits >= 3, hits)
end)

test("all the own cells of the five are seen", function()
    for _, form in ipairs({false, "calder", "whisk", "dunmore", "agate"}) do
        local shown = {}
        local function watch(value) if body_of(value) == (form or "") then shown[value.record.frame(value.frame).picture] = true end end
        local settings = form and config(lamp).forms[form] or config(lamp)
        for _, move in ipairs(settings.moves) do
            local state, me = begin_as(form, {})
            use(state, move.keys)
            run(state, 130, function() watch(me) end)
        end
        local state, me = begin_as(form, {})
        me.frame = 85
        run(state, 40, function() watch(me) end)
        if form then
            state, me = begin(lamp, {})
            use(state, way_in[form])
        else
            state, me = begin_as("agate", {})
            use(state, "ja")
        end
        run(state, 130, function() watch(me) end)
        for cell = 40, 52 do assert(shown[cell], (form or "himself") .. ": cell " .. cell) end
    end
end)

test("the computer plays him and all four forms, changes for a reason and never in a loop", function()
    local visited, changes, used = {}, 0, {}
    for round = 1, 6 do
        harness.seed(40 + round)
        local slots = {[0] = {kind = "computer", fighter = place[lamp], team = 1},
            {kind = "computer", fighter = place[({"wand-duelist", "chaos-merc", "storm-god", "portal-scientist", "feral-claws", "star-sentinel"})[round]], team = 2}}
        local state = match.create({mode = modes.versus, difficulty = 0, background = 0, fighters = fighters, backgrounds = catalog.backgrounds(), slots = slots})
        local me, enemy, body, since = state.items[10], state.items[11], "", 0
        for frame = 1, 3000 do
            me.hp, me.dark_hp, enemy.hp, enemy.dark_hp = 300, 300, 300, 300
            step(state)
            local now = body_of(me)
            if now ~= body then
                visited[now], changes = true, changes + 1
                assert(frame - since > 15, "two changes within " .. frame - since .. " frames")
                body, since = now, frame
            end
            if move_id(me) then used[now .. move_id(me)] = true end
        end
        assert(state.items[10] == me)
    end
    local count = 0
    for _ in pairs(used) do count = count + 1 end
    for _, form in ipairs(form_names) do assert(visited[form], "the computer never becomes " .. form) end
    assert(changes >= 12 and changes <= 100, changes .. " changes in ten minutes")
    assert(count >= 14, count)
end)

test("beaten in a form he goes down as anyone does, and his moves spare his friends", function()
    for _, form in ipairs(form_names) do
        local state, me = begin_as(form, {200})
        me.hp, me.dark_hp, me.frame, me.vy, me.y, me.wait_counter = 0, 0, 180, -4.0, -1.0, 0
        run(state, 200)
        assert(world.state(me) == 14 and state.winner == 2, form)
        for _, move in ipairs(config(lamp).forms[form].moves) do
            local friends, _, friend = begin_as(form, {60})
            friend.team = 1
            use(friends, move.keys)
            run(friends, 120)
            assert(lost(friend) == 0, form .. " " .. move.keys)
        end
    end
end)

-- ---- Tolliver, his echoes and the beast ------------------------------------------------------------------------------
local ringer = "echo-ringer"
local function is_beast(value) return value.record.data.pack.form ~= nil end
-- As the beast, with everyone back in place.
local function as_beast(distances)
    local state, me, enemy, second = begin(ringer, distances)
    use(state, "ja")
    for _ = 1, 60 do if is_beast(me) and me.frame < 235 then break end step(state) end
    assert(is_beast(me), "he does not turn")
    for index = 0, #distances do
        local value = state.items[index]
        value.x, value.z, value.y, value.vx, value.vy, value.vz = 500.0 + (distances[index] or 0), 400.0, 0.0, 0.0, 0.0, 0.0
        value.x_int, value.z_int, value.y_int, value.frame, value.wait_counter, value.blink = value.x, 400, 0, 0, 0, 0
        if index > 0 then value.hp, value.dark_hp, value.timer_b0 = 500, 500, 0 end
    end
    return state, me, enemy, second
end
local function echoes(state)
    local list = {}
    for index = 0, 399 do
        local value = state.items[index]
        if value and value.record.id == registry.fighter_id("echo-double") then list[#list + 1] = value end
    end
    return list
end

test("Tolliver has the moves and prices of his brief, in both shapes", function()
    local own, beast = {Fa = 150, Ua = 125, Da = 250, Fj = 100, Dj = 100, ja = 300}, {Fa = 40, Ua = 50, Da = 60, Fj = 25, Dj = 25, ja = 0}
    local function check(moves, prices)
        local count = 0
        for _, move in ipairs(moves) do
            assert((move.mp or 0) == prices[move.keys], move.name)
            count = count + 1
        end
        assert(count == 6, count)
    end
    check(config(ringer).moves, own)
    check(config(ringer).forms.beast.moves, beast)
    local _, me, other = begin(ringer, {100})
    assert(me.max_hp == other.max_hp and me.mp == 500)
end)

test("Two Echoes: two frail helpers for the computer, gone at the first hit, who cannot call anybody", function()
    local state, me, enemy = begin(ringer, {400})
    use(state, "Da")
    run(state, 30)
    local list = echoes(state)
    assert(#list == 2 and me.mp <= 260, #list)
    for _, one in ipairs(list) do
        assert(one.hp >= 1 and one.hp <= 25 and one.team == me.team and not one.human)
        assert(#one.record.data.pack.plans == 0)
        for index, frame in pairs(one.record.data.frames) do
            for keys in pairs(combo) do assert(frame.hits[keys] == 0, "an echo has a special in frame " .. index) end
        end
    end
    me.mp = 500
    use(state, "Da") -- again: never more than two
    run(state, 40)
    list = echoes(state)
    assert(#list == 2, #list)
    local one = list[1]
    enemy.x, enemy.z, enemy.frame, enemy.facing, enemy.wait_counter = one.x - 40, one.z, 61, 0, 0
    enemy.x_int, enemy.z_int = math.floor(enemy.x), math.floor(enemy.z)
    one.blink, one.vx, one.frame, one.y = 0, 0.0, 0, 0.0
    run(state, 6)
    assert(#echoes(state) == 1, #echoes(state))
    run(state, 420)
    assert(#echoes(state) == 0, "they stay for ever")
end)

test("Ringing Drill stays on whoever it meets and throws him off at the end; Change Ringing keeps him in the air", function()
    local hits, last, damage = 0, 500, 0
    local _, me, enemy = special(ringer, "Fa", {60}, 90, function(_, _, _, foe)
        if foe.hp < last then hits, damage = hits + 1, damage + last - foe.hp end
        last = foe.hp
    end)
    assert(hits >= 6 and damage >= 100 and damage <= 170, hits .. " " .. damage)
    assert(enemy.x > me.x + 100, enemy.x - me.x)
    local high, up = 0, 0
    _, me, enemy = special(ringer, "Ua", {45}, 90, function(_, _, _, foe)
        high = math.min(high, foe.y)
        if foe.y < -10 then up = up + 1 end
    end)
    assert(lost(enemy) >= 80 and lost(enemy) <= 120 and high < -60 and up >= 18, lost(enemy) .. " " .. high .. " " .. up)
end)

test("every third blow brings an echo along, but not for the beast", function()
    local function blows(state, me)
        local seen = {}
        for blow = 1, 3 do
            me.frame, me.wait_counter = blow % 2 == 1 and 60 or 65, 0
            local most = 0
            run(state, 14, function() most = math.max(most, count_objects(state, "-encore-usual")) end)
            seen[blow] = most
        end
        return seen
    end
    local state, me = begin(ringer, {})
    local seen = blows(state, me)
    assert(seen[1] == 0 and seen[2] == 0 and seen[3] == 1, table.concat(seen, " "))
    state, me = as_beast({})
    seen = blows(state, me)
    assert(seen[3] == 0, "an echo beside the beast")
end)

test("Dropped Bell: gone for a moment, a bell falls where he stood, and he needs a moment after it", function()
    local state, me = begin(ringer, {60})
    use(state, "Fj")
    local unseen, bell, still = 0, 0, 0
    run(state, 40, function()
        local frame = me.record.frame(me.frame)
        if frame.picture == -1 and #frame.bodies == 0 then unseen = unseen + 1 end
        bell = math.max(bell, count_objects(state, "-left"))
        if frame.picture == 48 then still = still + 1 end
    end)
    assert(me.x == 650 and unseen >= 4 and bell == 1 and still >= 6, me.x .. " " .. unseen .. " " .. bell .. " " .. still)
    state, me = begin(ringer, {})
    use(state, "Dj")
    run(state, 40)
    assert(me.x == 500 and math.abs(me.z - 400) == 70, me.x .. " " .. me.z)
    run(state, 60)
    assert(count_objects(state, "-left") == 0)
end)

test("The Great Toll costs everything, or 300 below 35 percent health; it pushes off, heals nothing and ends by itself", function()
    local state, me, enemy = begin(ringer, {60})
    me.hp, me.dark_hp = 200, 200
    use(state, "ja")
    step(state) step(state)
    assert(me.mp <= 5, me.mp)
    run(state, 6)
    assert(lost(enemy) > 0 and enemy.x > 580, "nobody is pushed away as he begins")
    run(state, 30)
    assert(is_beast(me) and me.hp <= 201 and me.mp <= 300, me.hp .. " " .. me.mp)
    assert(me.armor == 0 or me.armor == 100, "he takes less damage")
    local lasted = 0
    run(state, 900, function() if is_beast(me) then lasted = lasted + 1 end end)
    assert(not is_beast(me) and lasted > 400 and lasted < 640, lasted)

    state, me = begin(ringer, {})
    me.mp = 499
    use(state, "ja")
    run(state, 40)
    assert(not is_beast(me) and me.mp >= 499 and me.frame < 235, "he turns, or pays, with too little: " .. me.mp)
    me.mp, me.hp, me.dark_hp = 300, 174, 174
    use(state, "ja")
    run(state, 40)
    assert(is_beast(me) and me.mp <= 180, me.mp)
end)

test("the beast is no larger a target, and has the reach and the blows of its brief", function()
    local state, me = begin(ringer, {})
    local body = me.record.frame(0).bodies[1]
    state, me = as_beast({})
    local same = me.record.frame(0).bodies[1]
    assert(body.width == same.width and body.height == same.height)
    local _, _, enemy = as_beast({230})
    state, me, enemy = as_beast({230})
    use(state, "Fa")
    run(state, 40)
    assert(lost(enemy) >= 35, "Chain Clapper is short: " .. lost(enemy))
    local other
    state, me, enemy, other = as_beast({60, 90})
    other.z, other.z_int = 438.0, 438
    use(state, "Da")
    local high = 0
    run(state, 50, function() high = math.min(high, enemy.y) end)
    assert(lost(enemy) >= 40 and lost(other) >= 40 and high < -50, lost(enemy) .. " " .. lost(other) .. " " .. high)
end)

test("Bellow throws everyone around back and bursts what flies at the beast", function()
    local state, _, first, second = as_beast({70, -70})
    use(state, "Ua")
    run(state, 50)
    assert(first.x > 620 and second.x < 380, first.x .. " " .. second.x)
    local function shot_at(bellow)
        local me, enemy
        state, me, enemy = begin(ringer, {330}, "wand-duelist")
        use(state, "ja")
        run(state, 45)
        enemy.sequences[combo.Fa + 1] = 3
        for frame = 1, 70 do
            step(state)
            for index = 0, 399 do
                local value = state.items[index]
                local entry = value and catalog.objects().by_id[value.record.id]
                if bellow and entry and entry.path:find("wand-duelist-move1-shot", 1, true) and value.x - me.x < 200 then
                    use(state, "Ua")
                    bellow = false
                end
            end
        end
        return lost(me)
    end
    assert(shot_at(false) > 0 and shot_at(true) == 0)
end)

test("Last Stroke: slow, no guard stops it, a step aside does, and he is himself again and worn out either way", function()
    for _, aside in ipairs({false, true}) do
        local state, me, enemy = as_beast({180})
        use(state, "ja")
        local at, back, worn, most = nil, nil, 0, 0
        run(state, 200, function(frame)
            if aside and frame > 30 and frame < 90 then enemy.z, enemy.z_int = 470.0, 470 end
            if not aside and lost(enemy) == 0 then enemy.frame, enemy.wait_counter = 110, 0 end
            most = math.max(most, lost(enemy))
            if most > 0 then at = at or frame end
            if not is_beast(me) then back = back or frame end
            if me.record.frame(me.frame).picture == 52 and not is_beast(me) then worn = worn + 1 end
        end)
        assert(back and back > 40 and worn >= 30, tostring(back) .. " " .. worn)
        if aside then assert(most == 0, most) else assert(at > 45 and most >= 150, tostring(at) .. " " .. most) end
        assert(count_objects(state, "-ball") == 0 and count_objects(state, "-growing") == 0 and count_objects(state, "-aura") == 0)
    end
    -- A hit stops the wind-up, and then nothing flies.
    local state, me, enemy = as_beast({45})
    use(state, "ja")
    run(state, 20)
    enemy.frame, enemy.x, enemy.x_int = 61, me.x + 40, math.floor(me.x + 40)
    local flew = 0
    run(state, 60, function() flew = math.max(flew, count_objects(state, "-ball")) end)
    assert(lost(me) > 0 and flew == 0 and is_beast(me), flew)
    -- Even with next to nothing left the wind-up is not cut short.
    state, me = as_beast({})
    me.mp = 4
    use(state, "ja")
    flew = 0
    run(state, 90, function() flew = math.max(flew, count_objects(state, "-ball")) end)
    assert(flew == 1 and not is_beast(me))
end)

test("beaten as the beast he is himself again, and his echoes leave with him", function()
    local state, me = as_beast({200})
    beat(me)
    run(state, 60)
    assert(not is_beast(me) and world.state(me) == 14 and state.winner == 2, tostring(state.winner))
    state, me = begin(ringer, {300})
    use(state, "Da")
    run(state, 30)
    beat(me)
    run(state, 60)
    assert(#echoes(state) == 0)
end)

test("none of his moves hurts a friend, and the computer uses them in both shapes", function()
    for _, keys in ipairs({"Fa", "Ua", "ja"}) do
        local state, _, friend = begin(ringer, {50})
        friend.team = 1
        use(state, keys)
        run(state, 90)
        assert(lost(friend) == 0, keys)
    end
    for _, keys in ipairs({"Fa", "Ua", "Da", "ja"}) do
        local state, _, friend = as_beast({80})
        friend.team = 1
        use(state, keys)
        run(state, 110)
        assert(lost(friend) == 0, "beast " .. keys)
    end
    harness.seed(5)
    local slots = {[0] = {kind = "computer", fighter = place[ringer], team = 1}, {kind = "computer", fighter = place["wand-duelist"], team = 2}}
    local state = match.create({mode = modes.versus, difficulty = 0, background = 0, fighters = fighters, backgrounds = catalog.backgrounds(), slots = slots})
    local me, seen, count, most = state.items[10], {}, 0, 0
    for frame = 1, 5000 do
        for _, index in ipairs({10, 11}) do
            local value = state.items[index]
            if value then value.hp, value.dark_hp = 300, value.max_hp end
        end
        if not is_beast(me) and frame % 200 == 0 then me.mp = 500 end
        step(state)
        most = math.max(most, #echoes(state))
        local id = me.record.data.pack.move_frames[me.frame]
        id = id and (is_beast(me) and "beast " or "") .. id
        if id and not seen[id] then seen[id], count = true, count + 1 end
    end
    assert(count >= 9 and most == 2, count .. " " .. most)
end)

-- ---- The fighters with data files of their own ----------------------------------------------------------------------
local crafted = need("multiverse-pack/lib/crafted")

test("every move of the fighters in crafted/ starts and is paid for, and their cells are on the sheet", function()
    for _, name in ipairs(crafted.names) do
        for _, plan in ipairs(crafted.settings(name).plans) do
            local state, me = begin(name, {90})
            use(state, plan.keys)
            step(state) step(state)
            assert(me.record.data.pack.move_frames[me.frame], name .. " " .. plan.keys .. " does not start")
            assert(me.mp <= 500 - plan.mp + 3, name .. " " .. plan.keys .. " " .. me.mp)
            run(state, 60)
        end
        local _, me = begin(name, {})
        local sheet = me.record.data.sheets[1]
        for index, frame in pairs(me.record.data.frames) do
            assert(frame.picture >= 0 and frame.picture < sheet.columns * sheet.rows, name .. " " .. index)
            assert(frame.center_x == math.floor(sheet.cell_width / 2) and frame.center_y == sheet.cell_height,
                name .. ": the feet of frame " .. index .. " are not at the bottom of the cell")
        end
    end
end)

test("Spiderman's common moves hit as far as his size says, with the damage of the fighter they come from", function()
    local _, me, other = begin("web-slinger", {100})
    local scale = crafted.settings("web-slinger").body_scale
    local height = tonumber(harness.read(ROOT .. "/mods/multiverse-pack/crafted/web-slinger/sprites_layout.json"):match('"height": (%d+)'))
    assert(math.abs(height / 67 - scale) < 0.01, "the hit areas are for a fighter of " .. 67 * scale .. " pixels, he has " .. height)
    local function near(value, from) return math.abs(value - from * scale) <= 0.5 end
    for _, index in ipairs({0, 61, 72, 86, 91}) do
        local mine, original = me.record.frame(index), other.record.frame(index)
        for _, list in ipairs({"bodies", "interactions"}) do
            assert(#mine[list] == #original[list], index)
            for number, area in ipairs(mine[list]) do
                local from = original[list][number]
                assert(near(area.x - mine.center_x, from.x - original.center_x) and near(area.y - mine.center_y, from.y - original.center_y)
                    and near(area.width, from.width) and near(area.height, from.height), index .. " " .. list)
                assert(area.injury == from.injury, index)
            end
        end
    end
end)

test("Spiderman's specials reach as far as they show", function()
    -- The nearest and farthest enemy each one hurts, and one that is too far.
    for keys, away in pairs({Fa = {40, 380}, Fj = {40, 240, 280}, Da = {40, 260, 300}, Ua = {20, 50, 90}}) do
        for number, distance in ipairs(away) do
            local _, _, enemy = special("web-slinger", keys, {distance}, 60)
            assert((lost(enemy) > 0) == (number < 3), keys .. " at " .. distance .. " took " .. lost(enemy))
        end
    end
    local _, me = begin("web-slinger", {})
    local yank, thread = me.record.frame(262), catalog.objects().by_id[261]
    local line = need("base/game/object_data").load(thread.path)
    local start, shown = me.record.frame(261).opoint, line.sheets[2].cell_width
    local reach = yank.interaction_bounds.x + yank.interaction_bounds.width
    assert(math.abs(start.x + shown - reach) <= 2, "the line ends at " .. start.x + shown .. ", the attack at " .. reach)
end)

test("Web Yank pulls closer, Web Shot holds, and the swing line stays in his hands", function()
    local _, me, enemy = special("web-slinger", "Da", {220}, 40)
    assert(enemy.x - me.x < 130 and enemy.x > me.x, enemy.x - me.x)
    local dizzy = 0
    special("web-slinger", "Fa", {150}, 60, function(_, _, _, enemy) if world.state(enemy) == 16 then dizzy = dizzy + 1 end end)
    assert(dizzy >= 20, dizzy)
    local seen = 0
    special("web-slinger", "Uj", {}, 14, function(_, state, me)
        for index = 1, 399 do
            local rope = state.items[index]
            if rope and rope.record.id == 261 then
                seen = seen + 1
                local x, y = rope.x - me.x, rope.y - me.y
                assert(x > -2 and x < 26 and y < -62 and y > -90, "the line starts at " .. x .. ", " .. y)
            end
        end
    end)
    assert(seen >= 8, seen)
end)

-- ---- The character menu ------------------------------------------------------------------------------------------
local grid = need("base/ui/fighter_grid")
local function touch_menu(count)
    local list = {}
    for number = 1, count do list[number] = {index = number, name = "Fighter " .. number, picture = "stand/small.bmp"} end
    local state = grid.create()
    grid.show(state, list, 1, "Choose your fighter")
    local function tap(x, y, to)
        grid.released(state, {touch_active = true, touches = {{id = 1, x = x, y = y}}})
        if to then grid.released(state, {touch_active = true, touches = {{id = 1, x = to, y = y}}}) end
        return grid.released(state, {touch_active = true, touches = {}})
    end
    return state, tap
end
local menu_sizes = {harness.original_count + 1 + roster, 45}

test("every fighter can be marked and taken by touch, whatever the number", function()
    for _, count in ipairs(menu_sizes) do
        local state, tap = touch_menu(count)
        local area = grid.area(state)
        local cell_width = (area.right - area.left) / grid.columns
        local pages, marked = math.ceil(count / grid.per_page), {}
        for page = 1, pages do
            for place_on_page = 0, grid.per_page - 1 do
                local x = area.left + (place_on_page % grid.columns + 0.5) * cell_width
                local y = area.top + grid.header + (math.floor(place_on_page / grid.columns) + 0.5) * grid.cell_height
                local fighter = grid.update(state, tap(x, y), nil)
                if fighter then marked[fighter] = page end
            end
            grid.update(state, tap(area.right - 60, area.top + 200, area.left + 100), nil)
        end
        for number = 1, count do assert(marked[number], count .. ": " .. number .. " cannot be reached") end
        assert(state.page == 1, "after the last page comes the first")
        local fighter, taken = grid.update(state, tap(area.left + cell_width / 2, area.top + grid.header + 20), 1)
        assert(fighter == 1 and taken, "a second tap takes him")
    end
end)

test("touch targets are at least 44 points on a small phone held sideways", function()
    local scale = 375 / 550 -- the game's 794 x 550 on a screen of 667 x 375 points
    local state = touch_menu(40)
    local area = grid.area(state)
    assert((area.right - area.left) / grid.columns * scale >= 44)
    assert(grid.cell_height * scale >= 44, grid.cell_height * scale)
    assert(grid.footer * scale >= 44, "the page buttons are " .. grid.footer * scale .. " points high")
    assert(area.top >= 0 and area.bottom <= 550 and area.left >= 0 and area.right <= 794)
end)

test("the page of a fighter picked with the keys opens", function()
    local state = grid.create()
    local list = {}
    for number = 1, 40 do list[number] = {index = number, name = "x", picture = "stand/small.bmp"} end
    grid.show(state, list, 39, "Choose your fighter")
    assert(state.page == math.ceil(39 / grid.per_page))
end)

test("the whole menu by touch: join, open, turn the page, take a new fighter", function()
    local selection = need("base/ui/character_select")
    local state = selection.create({mode = "versus"})
    local context = setmetatable({}, {__index = function() return function() end end})
    local function menu(touches)
        local held = {touch_active = true, touches = touches or {}, functions = ""}
        for slot = 0, 7 do held[slot] = "" end
        selection.update(state, held, context)
        selection.draw(state, context)
    end
    local function tap(x, y) menu({{id = 1, x = x, y = y}}) menu() menu() end
    menu()
    tap(207, 180)
    assert(state.slots[0].phase == 1 and state.grid.open, state.slots[0].phase)
    local wanted = place["chaos-mage"]
    local position
    for index, entry in ipairs(state.grid.entries) do if entry.index == wanted then position = index - 1 end end
    local area = grid.area(state.grid)
    for _ = 1, math.floor(position / grid.per_page) do tap(area.right - 40, area.bottom - 20) end
    local on_page = position % grid.per_page
    local x = area.left + (on_page % grid.columns + 0.5) * (area.right - area.left) / grid.columns
    local y = area.top + grid.header + (math.floor(on_page / grid.columns) + 0.5) * grid.cell_height
    tap(x, y)
    assert(state.slots[0].fighter == wanted)
    tap(x, y)
    assert(state.slots[0].phase == 2, "he is taken, now the team: " .. state.slots[0].phase)
end)

-- What Random gave in many draws: every pack fighter, every original one, and never the same one twice at once.
local function check_random(draw)
    local seen, pack_count = {}, 0
    for number = 1, 200 do
        harness.seed(number * 7919)
        local taken = {}
        for _, index in ipairs(draw()) do
            assert(not taken[index], "the same fighter twice")
            taken[index], seen[index] = true, true
        end
    end
    for index, fighter in ipairs(fighters) do
        -- Record 0 is the template in the real list, which Random leaves out.
        assert(seen[index] or fighter.record == 0, fighter.name .. " never comes up")
        if fighter.random then pack_count = pack_count + 1 end
    end
    assert(pack_count == #registry.playable() and pack_count == roster, pack_count)
end
local function fighters_of(slots)
    local list = {}
    for index = 0, 7 do list[index + 1] = slots[index].fighter end
    return list
end
local quiet = setmetatable({}, {__index = function() return function() end end})
local function no_keys()
    local held = {functions = ""}
    for index = 0, 7 do held[index] = "" end
    return held
end

test("Random in the character menu gives pack fighters too", function()
    local selection, constants = need("base/ui/character_select"), need("base/game/constants")
    local state = selection.create({mode = "versus"})
    for index = 0, 7 do
        state.slots[index].phase, state.slots[index].was_random = constants.character_slot_phases.ready, true
    end
    state.menu, state.last_menu = constants.character_menus.options, constants.character_menus.options
    check_random(function()
        state.slots[0].latched = false
        local held = no_keys()
        held[0] = "c"
        selection.update(state, held, quiet)
        selection.update(state, no_keys(), quiet)
        return fighters_of(state.slots)
    end)
end)

test("Random in the battle and championship menus gives pack fighters too", function()
    local constants = need("base/game/constants")
    local battle, selection = need("base/ui/battle_setup"), need("base/ui/character_select")
    local characters = selection.create({mode = "battle"})
    for index = 0, 7 do characters.slots[index].was_random = true end
    local setup = battle.create(characters, battle.create_config())
    check_random(function()
        setup.state = constants.battle_setup_states.random_fighters
        battle.update(setup, no_keys(), quiet)
        return fighters_of(characters.slots)
    end)
    local championship = need("base/ui/championship")
    check_random(function()
        local state = championship.create(characters.options, false)
        championship.update(state, no_keys(), quiet)
        state.state = constants.championship_states.randomizing
        championship.update(state, no_keys(), quiet)
        return fighters_of(state.entrants)
    end)
end)

test("on a wide screen a fight and its status bar reach both edges", function()
    local screen = need("base/ui/match_screen")
    local state = begin("wand-duelist", {200})
    step(state)
    local reach = {}
    local context = setmetatable({}, {__index = function() return function() end end})
    context.fill = function(x, y, width, height)
        if y < 108 and width > 0 then
            assert(height <= 54 and y + height <= 108, "it covers the battlefield")
            reach[x] = math.max(reach[x] or 0, x + width)
        end
    end
    local function area(name) context[name] = function(...) reach[name] = {...} end end
    area("render_area")
    local shown = {match = state, view = {camera = 0, items = {}, stage = {}, shake = 0}}
    screen.draw(shown, context, {left = -198, top = 0, right = 993, bottom = 550})
    assert(reach[-198] == 0 and reach[792] == 993, "the blue stops early")
    assert(reach.render_area[1] == -198 and reach.render_area[3] == 1191)
    reach = {}
    screen.draw(shown, context, {left = 0, top = 0, right = 794, bottom = 550})
    assert(next(reach) == nil, "the classic picture changed")
end)

test("the wide layout is the default, and an old config's classic is not a choice", function()
    local options = need("base/game/options")
    local read = harness.engine.read_settings
    local function loaded(saved)
        harness.engine.read_settings = function() return {options = saved} end
        local values = options.load()
        harness.engine.read_settings = read
        return values
    end
    assert(loaded(nil).battlefield_layout == "expand")
    assert(loaded({battlefield_layout = "classic"}).battlefield_layout == "expand")
    local chosen = loaded({battlefield_layout = "expand"})
    chosen.battlefield_layout = "classic"
    assert(loaded(chosen).battlefield_layout == "classic", "a choice made now is kept")
end)

print(passed .. " passed, " .. failed .. " failed")
if failed > 0 then os.exit(1) end

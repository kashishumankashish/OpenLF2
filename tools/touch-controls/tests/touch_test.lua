-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- The two sets of on-screen controls, played with fingers on a phone-shaped screen (see game.lua).
package.path = ROOT .. "/tools/touch-controls/tests/?.lua;" .. package.path
local game = require("game")
local slide, usual = game.slide, game.usual
local passed, failed = 0, 0
local function test(name, run)
    local ok, problem = xpcall(run, debug.traceback)
    if ok then passed = passed + 1 else failed = failed + 1; print("FAILED  " .. name .. "\n" .. tostring(problem)) end
end
local function equal(actual, wanted, what)
    assert(actual == wanted, (what and what .. ": " or "") .. "got " .. tostring(actual) .. ", wanted " .. tostring(wanted))
end
local ways = {r = {40, 0}, l = {-40, 0}, u = {0, -40}, d = {0, 40}}
local function beside(place, way) return {place[1] + ways[way][1], place[2] + ways[way][2]} end
local function steer(fight, way, frames)
    fight:touch(1, slide.stick)
    fight:frame()
    fight:touch(1, beside(slide.stick, way))
    fight:frame(frames or 3)
end

-- ---- The stick -----------------------------------------------------------------------------------------------------
test("the stick is under the finger wherever it comes down in the left half, and gone when it lifts", function()
    for _, place in ipairs({{-60, 400}, {-150, 120}, {200, 250}, {380, 540}, {-190, 545}}) do
        local fight = game.fight("hellfire-rider")
        local pad = fight.state.touch_gamepad
        fight:frame()
        equal(pad.finger, nil, "before the touch")
        fight:touch(1, place)
        fight:frame()
        equal(pad.finger, 1)
        equal(pad.base_x .. " " .. pad.base_y, place[1] .. " " .. place[2])
        equal(fight.letters[#fight.letters], "", "a touch alone goes nowhere")
        for way in pairs(ways) do
            fight:touch(1, beside(place, way))
            fight:frame(4)
            equal(fight.letters[#fight.letters], way)
        end
        fight:lift(1)
        fight:frame(3)
        equal(pad.finger, nil, "after the touch")
        equal(fight.letters[#fight.letters], "")
    end
end)

test("a far push runs, and turning around needs no long way back", function()
    local fight = game.fight("hellfire-rider")
    fight:touch(1, slide.stick)
    fight:frame()
    fight:swipe(1, {{slide.stick[1] + 160, slide.stick[2]}}, 60)
    fight:frame(12)
    equal(fight.me.record.frame(fight.me.frame).state, 2, "running")
    equal(fight.me.facing, 0)
    fight:touch(1, {slide.stick[1] + 70, slide.stick[2]}) -- 90 back, still far right of where it began
    fight:frame(4)
    assert(fight.letters[#fight.letters]:find("l"), "not turned: " .. fight:keys())
end)

test("the stick's finger presses no button on its way, and a finger on a button never steers", function()
    local fight = game.fight("hellfire-rider")
    fight:touch(1, slide.stick)
    fight:swipe(1, {slide.c, slide.f, slide.b}, 60)
    fight:frame(3)
    assert(not fight:keys():find("[cbf]"), fight:keys())
    fight = game.fight("hellfire-rider")
    fight:touch(1, slide.b)
    fight:frame(2)
    fight:swipe(1, {slide.stick}, 60)
    fight:frame(3)
    assert(not fight:keys():find("[udlr]"), fight:keys())
end)

-- ---- The buttons ---------------------------------------------------------------------------------------------------
test("three buttons of one size: Defend bottom right, Attack left of it, Jump above, and no chord buttons", function()
    local fight = game.fight("hellfire-rider")
    local seen = {}
    for _, button in ipairs(fight.state.touch_gamepad.buttons) do
        seen[button.action] = true
        equal(button.x .. " " .. button.y, slide[button.action][1] .. " " .. slide[button.action][2], button.action)
        equal(button.radius, 38, button.action)
    end
    assert(seen.f and seen.c and seen.b and not seen.da and not seen.dj and not seen.daj)
end)

test("Defend acts in the frame it is touched, Attack one later, Jump two, also as the shortest tap", function()
    for letter, wait in pairs({f = 0, c = 1, b = 2}) do
        local fight = game.fight("hellfire-rider")
        fight:touch(2, slide[letter])
        fight:frame(4)
        for frame = 1, 4 do equal(fight.letters[frame], frame > wait and letter or "", letter .. " in frame " .. frame) end
        fight = game.fight("hellfire-rider")
        fight:touch(2, slide[letter])
        fight:frame()
        fight:lift(2)
        fight:frame(5)
        equal(fight.letters[letter == "f" and 1 or 2], letter, "a tap over in a frame")
        equal(fight:keys():gsub("^ ", ""), letter .. " ", letter)
    end
end)

test("hitting Attack again and again, or without a move to wait for, or beside a held Defend, waits for nothing", function()
    local fight = game.fight("hellfire-rider")
    for tap = 1, 4 do
        fight:touch(2, slide.c)
        fight:frame(2)
        fight:lift(2)
        fight:frame(3)
        equal(fight.letters[tap * 5 - 4], tap > 1 and "c" or "", "tap " .. tap)
    end
    fight = game.fight("original1")
    fight:touch(2, slide.b)
    fight:frame()
    equal(fight.letters[1], "b", "no move")
    fight = game.fight("hellfire-rider")
    fight:touch(2, slide.f)
    fight:frame(3)
    fight:touch(3, slide.c)
    fight:frame()
    assert(fight.letters[4]:find("c"), "beside Defend: " .. fight:keys())
end)

test("Defend blocks at once and all along the slide", function()
    local fight = game.fight("hellfire-rider")
    fight:touch(2, slide.f)
    fight:frame(2)
    equal(fight.me.frame, 110)
    for share = 1, 8 do
        fight:touch(2, {slide.f[1] + (slide.c[1] - slide.f[1]) * share / 8, slide.f[2] + (slide.c[2] - slide.f[2]) * share / 8})
        fight:frame()
        equal(fight.me.frame, 110, "at " .. share .. " of 8")
        equal(fight.letters[#fight.letters], "f")
    end
end)

test("a tap or a hold on Defend is only Defend, though the thumb rolls a little", function()
    for _, roll in ipairs({{0, 0}, {10, 4}, {-9, -9}, {0, -17}}) do
        local fight = game.fight("hellfire-rider")
        fight:touch(2, {slide.f[1] + 5, slide.f[2] - 25})
        fight:frame(3)
        fight:swipe(2, {{slide.f[1] + 5 + roll[1], slide.f[2] - 25 + roll[2]}}, 10)
        fight:frame(6)
        fight:lift(2)
        equal(fight:await_move(20), nil)
        equal(fight:keys(), "f ")
    end
end)

test("Attack slid to Jump, or the other way, is no combo: both are pressed, one after the other", function()
    for _, way in ipairs({{"c", "b"}, {"b", "c"}}) do
        for _, stay in ipairs({0, 6}) do
            local fight = game.fight("hellfire-rider")
            fight:touch(2, slide[way[1]])
            fight:frame(1 + stay)
            fight:swipe(2, {slide[way[2]]}, 25)
            fight:frame(stay)
            fight:lift(2)
            equal(fight:await_move(12), nil)
            equal(fight:keys():gsub("^ ", ""):gsub("  +", " "), way[1] .. " " .. way[2] .. " ")
        end
    end
end)

-- ---- The slides ----------------------------------------------------------------------------------------------------
local names = {}
for name in pairs(game.places) do
    if not name:match("^original") then names[#names + 1] = name end
end
table.sort(names)
local part, parts = tonumber(arg and arg[1]) or 1, tonumber(arg and arg[2]) or 1

test("every fighter's every move comes out of its slide, whatever the timing", function()
    local fights, moves, slowest = 0, 0, 0
    for number, name in ipairs(names) do
        if number % parts == part - 1 then
            for _, hit in ipairs({"Fa", "Ua", "Da", "Fj", "Uj", "Dj", "ja"}) do
                if game.fight(name):start_of(hit) then
                    moves = moves + 1
                    local routes = hit == "ja" and {"fbc", "fcb", "cfb", "cbf", "bfc", "bcf"} or (hit:sub(2) == "a" and {"fc", "cf"} or {"fb", "bf"})
                    for _, direction in ipairs(({F = {"r", "l"}, U = {"u"}, D = {"d"}, j = {"r", ""}})[hit:sub(1, 1)]) do
                        -- When the stick is pushed: before Defend, on Defend, or on the way; two speeds; both read phases.
                        for _, order in ipairs({"before", "with", "after"}) do
                            for _, speed in ipairs({18, 90}) do
                                for number = 1, #routes * 2 do
                                    local phase, route = number % 2, routes[math.ceil(number / 2)]
                                    local fight = game.fight(name, {phase = phase, left = phase == 1})
                                    local text = table.concat({name, hit, route, direction, order, speed, phase}, " ")
                                    local function push() if direction ~= "" then fight:touch(1, slide.stick) fight:touch(1, beside(slide.stick, direction)) end end
                                    local early
                                    fight.watch = function() -- a punch or a jump
                                        local state = fight.me.frame < 235 and fight.me.record.frame(fight.me.frame).state
                                        if state == 3 or state == 4 then early = fight.me.frame end
                                    end
                                    if order == "before" then push() fight:frame(5) end
                                    if order == "with" then push() end
                                    fight:touch(2, slide[route:sub(1, 1)])
                                    fight:frame(order == "after" and route:sub(1, 1) == "f" and 4 or 1)
                                    if order == "after" then push() end
                                    local way = {}
                                    for letter in route:sub(2):gmatch(".") do way[#way + 1] = slide[letter] end
                                    fight:swipe(2, way, speed)
                                    fight:lift(2)
                                    local move, frames = fight:await_move(16)
                                    equal(move, hit, text .. " [" .. fight:keys() .. "]")
                                    equal(early, nil, text .. ": the button it started on came first")
                                    if hit:sub(1, 1) == "F" then equal(fight.me.facing, direction == "l" and 1 or 0, text) end
                                    slowest, fights = math.max(slowest, frames), fights + 1
                                end
                            end
                        end
                    end
                end
            end
        end
    end
    print(moves .. " moves in " .. fights .. " slides; the slowest started " .. slowest .. " frames after the finger lifted")
end)

-- One slide of a fighter with all kinds of moves: from Defend through `places`, the stick held `way` (or not touched).
local function slide_through(places, way, options)
    local fight = game.fight(options and options.name or "hellfire-rider", options)
    if way then steer(fight, way) end
    fight:touch(2, slide.f)
    fight:frame(3)
    fight:swipe(2, places, options and options.speed or 25)
    if options and options.stay then fight:frame(options.stay) end
    if options and options.meanwhile then options.meanwhile(fight) end
    fight:lift(2)
    return fight
end

test("without the stick the move goes to where the fighter looks", function()
    for _, left in ipairs({false, true}) do
        local fight = slide_through({slide.c}, nil, {left = left})
        equal(fight:await_move(4), "Fa")
        equal(fight.me.facing, left and 1 or 0)
        equal(slide_through({slide.b}, nil, {left = left}):await_move(4), "Fj")
    end
end)

test("nothing comes out before the finger lifts, however long it stays, and the stick walks again meanwhile", function()
    local fight = game.fight("hellfire-rider")
    steer(fight, "r")
    fight:touch(2, slide.f)
    fight:frame(3)
    fight:swipe(2, {slide.c}, 25)
    equal(fight:await_move(70), nil)
    assert(fight.letters[#fight.letters]:find("r"), fight:keys())
    fight:lift(2)
    equal(fight:await_move(6), "Fa")
end)

test("a slow drag that began with a punch or a jump still brings its move, right after it", function()
    for _, name in ipairs({"hellfire-rider", "web-slinger", "arc-striker", "portal-scientist"}) do
        for _, case in ipairs({{"cf", "Fa"}, {"bf", "Fj"}, {"cbf", "ja"}, {"bfc", "ja"}, {"bcf", "ja"}}) do
            if game.fight(name):start_of(case[2]) then
                local fight = game.fight(name)
                steer(fight, "r")
                fight:touch(2, slide[case[1]:sub(1, 1)])
                fight:frame(6)
                local first = fight.me.frame
                assert(first >= 60, name .. " " .. case[1] .. ": nothing at first, frame " .. first)
                local way = {}
                for letter in case[1]:sub(2):gmatch(".") do way[#way + 1] = slide[letter] end
                fight:swipe(2, way, 14)
                fight:lift(2)
                local move, frames = fight:await_move(75)
                if DEBUG then print(name, case[1], frames) end
                equal(move, case[2], name .. " " .. case[1] .. " [" .. fight:keys() .. "]")
            end
        end
    end
end)

test("a slide back onto Defend is taken back, and the finger can slide again", function()
    local fight = slide_through({slide.c, slide.f}, "r")
    equal(fight:await_move(20), nil)
    equal(slide_through({slide.c, slide.f, slide.b}, "r"):await_move(6), "Fj")
    fight = game.fight("hellfire-rider") -- the same from Attack, which is not pressed either
    fight:touch(2, slide.c)
    fight:frame()
    fight:swipe(2, {slide.f, slide.c}, 25)
    fight:frame(5)
    fight:lift(2)
    equal(fight:await_move(20), nil)
    assert(not fight:keys():find("c"), fight:keys())
end)

test("a slide that ends between two buttons means the nearest, and a swipe may go past or bend", function()
    local function part(place, share) return {slide.f[1] + (place[1] - slide.f[1]) * share, slide.f[2] + (place[2] - slide.f[2]) * share} end
    equal(slide_through({part(slide.c, 0.6)}, "r"):await_move(6), "Fa", "short of Attack")
    equal(slide_through({part(slide.b, 0.65)}, "r"):await_move(6), "Fj", "short of Jump")
    equal(slide_through({part(slide.c, 2)}, "r"):await_move(6), "Fa", "past Attack")
    equal(slide_through({part(slide.b, 2.2)}, "r"):await_move(6), "Fj", "past Jump")
    for bend = -25, 25, 10 do
        equal(slide_through({{(slide.f[1] + slide.c[1]) / 2 - bend * 0.5, (slide.f[2] + slide.c[2]) / 2 + bend}, slide.c}, "r"):await_move(6), "Fa", "bent by " .. bend)
        equal(slide_through({{slide.f[1] + bend, (slide.f[2] + slide.b[2]) / 2}, slide.b}, "r"):await_move(6), "Fj", "bent by " .. bend)
    end
end)

test("the fastest flicks count: over within a frame, or a button crossed between two", function()
    local fight = game.fight("hellfire-rider")
    steer(fight, "r")
    fight:frame(2)
    fight:touch(2, slide.f)
    for step = 1, 3 do fight:touch(2, {slide.f[1] + (slide.c[1] - slide.f[1]) * step / 3, slide.f[2] + (slide.c[2] - slide.f[2]) * step / 3}) end
    fight:frame()
    fight:lift(2)
    equal(fight:await_move(12), "Fa", "within a frame")
    fight = game.fight("hellfire-rider")
    steer(fight, "r")
    fight:touch(2, slide.f)
    fight:frame(2)
    for _, place in ipairs({slide.b, slide.c}) do fight:touch(2, place) end -- both reached after the last frame, then lifted
    fight:lift(2)
    equal(fight:await_move(8), "ja", "the end of the way")
    fight = game.fight("hellfire-rider") -- positions once a frame only, as in an input trace
    steer(fight, "r")
    fight:touch(2, slide.f, true)
    fight:frame(2)
    fight:touch(2, {slide.c[1] - 60, slide.c[2] - 40}, true)
    fight:frame()
    fight:lift(2)
    equal(fight:await_move(8), "Fa", "without the way")
end)

test("the stick counts when it was let go just before the finger lifts, and the last direction wins", function()
    equal(slide_through({slide.c}, "d", {meanwhile = function(fight) fight:lift(1) fight:frame(4) end}):await_move(6), "Da")
    equal(slide_through({slide.c}, "d", {meanwhile = function(fight) fight:touch(1, beside(slide.stick, "u")) fight:frame(2) end}):await_move(10), "Ua")
    equal(slide_through({slide.c}, "d", {meanwhile = function(fight) fight:lift(1) fight:frame(12) end}):await_move(10), "Fa", "long let go")
end)

test("a slide during a run, a jump or a punch is remembered until the fighter can start the move", function()
    for _, before in ipairs({"run", "punch"}) do
        local fight = game.fight("hellfire-rider")
        if before == "run" then
            fight:touch(1, slide.stick)
            fight:frame()
            fight:touch(1, {slide.stick[1] + 70, slide.stick[2]})
            fight:frame(11)
            equal(fight.me.record.frame(fight.me.frame).state, 2, "running")
        else
            fight:touch(3, slide.c)
            fight:frame(2)
            fight:lift(3)
            fight:frame(2)
        end
        fight:touch(2, slide.f)
        fight:frame(2)
        fight:touch(1, {slide.stick[1] + 45, slide.stick[2] + 45})
        fight:swipe(2, {slide.b}, 40)
        fight:lift(2)
        fight:touch(1, {slide.stick[1] + 70, slide.stick[2]})
        equal(fight:await_move(40), "Fj", before .. " [" .. fight:keys() .. "]")
    end
end)

test("a fighter without the move only defends; without a Defend, Jump, Attack move the last button counts", function()
    local fight = slide_through({slide.c}, "r", {name = "original1"})
    fight:frame(20)
    assert(not fight:keys():find("[cb]"), fight:keys())
    local tested = 0
    for _, name in ipairs(names) do
        local any = game.fight(name)
        if not any:start_of("ja") and any:start_of("Fa") and any:start_of("Fj") then
            tested = tested + 1
            equal(slide_through({slide.b, slide.c}, "r", {name = name}):await_move(6), "Fa", name)
            equal(slide_through({slide.c, slide.b}, "r", {name = name}):await_move(6), "Fj", name)
        end
    end
    print(tested .. " fighters have no Defend, Jump, Attack move")
end)

test("a pause, the switch and a second finger do not get in the way", function()
    local fight = game.fight("hellfire-rider")
    fight:touch(2, slide.f)
    fight:frame(2)
    fight:swipe(2, {slide.c}, 25)
    fight.slide = false -- switched to the usual controls while a slide is under way
    fight:frame()
    fight:lift(2)
    equal(fight:await_move(20), nil)
    equal(#fight.state.touch_gamepad.buttons, 6)
    fight.slide = true
    fight:frame(2)
    equal(#fight.state.touch_gamepad.buttons, 3)
    -- Defend held by one finger, Attack tapped by another, with the stick held: today's combo without a slide.
    fight = game.fight("hellfire-rider")
    steer(fight, "r")
    fight:touch(2, slide.f)
    fight:frame(3)
    fight:touch(3, slide.c)
    equal(fight:await_move(8), "Fa")
end)

test("a stick pushed and pulled back at once does not stop the game", function()
    local fight = game.fight("hellfire-rider")
    fight:touch(1, slide.stick)
    fight:frame()
    fight:touch(1, beside(slide.stick, "r"))
    fight:frame()
    fight:touch(1, {slide.stick[1] + 65, slide.stick[2]})
    fight:frame(2)
    fight:touch(1, slide.stick)
    fight:frame(4)
    equal(fight.letters[#fight.letters], "")
end)

-- ---- The usual controls --------------------------------------------------------------------------------------------
test("the usual controls stay as they were: the cross, six buttons, and the chords", function()
    local fight = game.fight("hellfire-rider", {usual = true})
    local pad = fight.state.touch_gamepad
    equal(pad.stick.fixed, true)
    for _, button in ipairs(pad.buttons) do
        equal(button.x .. " " .. button.y, usual[button.action][1] .. " " .. usual[button.action][2], button.action)
    end
    equal(#pad.buttons, 6)
    fight:touch(1, {-120, 120}) -- far from the cross
    fight:frame(3)
    equal(pad.finger, nil)
    for chord, hit in pairs({da = "Fa", dj = "Fj", daj = "ja"}) do
        fight = game.fight("hellfire-rider", {usual = true})
        fight:touch(1, beside(usual.stick, "r"))
        fight:touch(1, {usual.stick[1] + 70, usual.stick[2]})
        fight:frame(3)
        fight:touch(2, usual[chord])
        equal(fight:await_move(8), hit, chord)
    end
    fight = game.fight("hellfire-rider", {usual = true}) -- a finger rolling over the buttons presses each of them
    fight:touch(2, usual.f)
    fight:frame(3)
    fight:touch(2, usual.c)
    fight:frame(3)
    fight:touch(2, usual.b)
    fight:frame(3)
    fight:lift(2)
    fight:frame(3)
    equal(fight:keys(), "f c b ")
end)

print(passed .. " passed, " .. failed .. " failed")
assert(failed == 0)

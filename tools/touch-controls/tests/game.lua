-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- A fight driven through base/ui/flow with the input text the program sends, on a phone-shaped screen: fingers go in, the
-- letters that reach the match and what the fighter does come out. The stand-in game data is the fighter pack's
-- (tools/multiverse-pack/tests/engine.lua).
package.path = ROOT .. "/tools/multiverse-pack/tests/?.lua;" .. package.path
local harness = require("engine")
local engine = harness.engine
local read_resource = engine.read_resource
engine.read_resource = function(path)
    if path == "data/control.txt" then return string.rep("0 1 2 3 4 5 6 7 0 1 2\n", 4) .. "One Two Three Four\n0 0\n" end
    return read_resource(path)
end
engine.take_recording = function() end
engine.local_time = function() return {} end
local need = harness.require
local flow, match_screen, match = need("base/ui/flow"), need("base/ui/match_screen"), need("base/game/match")
local catalog, constants = need("base/game/catalog"), need("base/game/constants")
local fighters = catalog.load()

local game = {harness = harness, need = need, places = {}}
for index, fighter in ipairs(fighters) do game.places[fighter.path:match("([^/]+)$"):gsub("%.txt$", "")] = index end
-- A 2340x1080 phone held sideways, with a strip for its camera on the left: the page is 1139 of the picture's pixels wide.
game.screen = {left = -172, top = 0, right = 967, bottom = 550}
-- The buttons' places with the slide controls there, and the usual ones.
local function from_right(x, y) return {game.screen.right - x, game.screen.bottom - y} end
local pause, fast = {game.screen.right - 30, 30}, {game.screen.left + 30, 30}
game.slide = {f = from_right(188, 92), c = from_right(286, 146), b = from_right(184, 196), stick = {-40, 400}, pause = pause, fast = fast}
game.usual = {c = from_right(188, 92), f = from_right(282, 150), b = from_right(180, 186), da = from_right(72, 250),
    dj = from_right(72, 165), daj = from_right(72, 80), stick = {game.screen.left + 160, 390}, pause = pause, fast = fast}

local context = {}
for _, name in ipairs({"sound", "action", "rumble", "fill", "text", "music", "speed", "replay_drop", "touch_pad"}) do context[name] = function() end end
local player = {}
player.__index = player

-- A fight of `name` against one opponent, with the slide controls (default) or the usual ones.
function game.fight(name, options)
    options = options or {}
    harness.seed(options.seed or 7)
    local state = flow.create({menu_seed = 1})
    local place = assert(game.places[name], name)
    state.match = match_screen.create({mode = constants.modes.versus, difficulty = 1, background = 0, fighters = fighters,
        backgrounds = catalog.backgrounds(), slots = {[0] = {kind = "human", fighter = place, team = 1},
            [1] = {kind = "human", fighter = game.places.original1, team = 2}}})
    state.active = "match"
    local self = setmetatable({state = state, fingers = {}, trail = {}, letters = {}, slide = not options.usual, count = 0}, player)
    local step = match.step
    self.me = state.match.match.items[0]
    -- The stand-in's jump leaves the ground and comes down again, as the game's own do.
    local crouch, air, landing = self.me.record.frame(211), self.me.record.frame(212), self.me.record.frame(215)
    if crouch.next == 999 then crouch.next = 212 end
    if air.next == 212 then air.next = 999 end
    if landing.next == 216 then landing.next, landing.state = 219, 15 end
    for _ = 1, 12 + (options.phase or 0) do self:frame() end
    local me, other = self.me, state.match.match.items[1]
    for _, value in ipairs({me, other}) do
        value.frame, value.wait_counter, value.vy, value.vx, value.vz, value.y = 0, 0, 0.0, 0.0, 0.0, 0.0
    end
    me.x, me.x_int, me.z, me.facing, me.mp = 500.0, 500, 400.0, options.left and 1 or 0, 500
    other.x, other.x_int = 1100.0, 1100
    self.letters, self.count = {}, 0
    return self
end

-- One script frame. What reached the match is added to `letters`.
function player:frame(count)
    for _ = 1, count or 1 do
        local held, trail = {}, {}
        for id, at in pairs(self.fingers) do held[#held + 1] = "," .. id .. ":" .. at[1] .. ":" .. at[2] end
        table.sort(held)
        for _, point in ipairs(self.trail) do trail[#trail + 1] = table.concat(point, ":") end
        local screen = game.screen
        local raw = "k m-1,-1,0 h1" .. table.concat(held) .. (#trail > 0 and " q" .. table.concat(trail, ",") or "") .. (self.slide and " o1" or " o0")
            .. " e" .. table.concat({screen.left, screen.top, screen.right, screen.bottom}, ",") .. " s30 d60"
        self.trail = {}
        local before = match.step
        match.step = function(state, input)
            self.letters[#self.letters + 1] = input[0]
            return before(state, input)
        end
        local ok, problem = pcall(flow.update, self.state, raw, context)
        match.step = before
        assert(ok, problem)
        self.count = self.count + 1
        if self.watch then self.watch() end
    end
end
local function rounded(value) return math.floor(value + 0.5) end
-- Puts finger `id` at a place (or takes it there); `quiet` leaves the way out of the input, as an input trace does.
function player:touch(id, place, quiet)
    self.fingers[id] = {rounded(place[1]), rounded(place[2])}
    if not quiet then self.trail[#self.trail + 1] = {id, rounded(place[1]), rounded(place[2])} end
end
function player:lift(id) self.fingers[id] = nil end
-- Finger `id` through `places`, `speed` pixels a frame; between two frames it reports four positions, as a phone does.
function player:swipe(id, places, speed)
    local at = self.fingers[id]
    local part = 0
    for _, place in ipairs(places) do
        local dx, dy = place[1] - at[1], place[2] - at[2]
        local steps = math.max(1, math.ceil(math.sqrt(dx * dx + dy * dy) / (speed / 4)))
        for step = 1, steps do
            self:touch(id, {at[1] + dx * step / steps, at[2] + dy * step / steps})
            part = part + 1
            if part % 4 == 0 then self:frame() end
        end
        at = {place[1], place[2]}
    end
end
-- The letters the match got, one entry for each change.
function player:keys()
    local list = {}
    for _, letters in ipairs(self.letters) do
        if letters ~= list[#list] then list[#list + 1] = letters end
    end
    return table.concat(list, " ")
end
-- The frame a move starts with, from the defend stance's hit field ("Fa", "Uj", "ja" ...), or nil when there is no such move.
function player:start_of(hit)
    local target = self.me.record.frame(constants.character_frames.defend).hits[hit]
    return target ~= 0 and math.abs(target) or nil
end
-- Runs until the fighter enters a move, at most `count` frames: its hit field, and how many frames it took.
function player:await_move(count)
    local starts, names = {}, {}
    local pack = self.me.record.data.pack
    local frames = pack and pack.move_frames or {} -- a pack move may go on in another of its frames at once
    for _, hit in ipairs({"Fa", "Ua", "Da", "Fj", "Uj", "Dj", "ja"}) do
        local target = self:start_of(hit)
        if target then
            starts[target] = hit
            if frames[target] and frames[target] ~= "own" then names[frames[target]] = hit end
            local first = self.me.record.frame(target)
            if first.wait == 0 then starts[first.next] = starts[first.next] or hit end -- over before the frame is
        end
    end
    for frame = 0, count do
        local move = starts[self.me.frame] or names[frames[self.me.frame] or ""]
        if move then return move, frame end
        self:frame()
    end
    return nil
end
return game

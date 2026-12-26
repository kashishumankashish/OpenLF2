-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- OpenLF2 extension: special moves also work with the direction first. The original wants Defend,
-- then a direction, then Attack or Jump; here a direction that is already held (or was just let
-- go) counts when Defend and Attack or Jump follow quickly, together or one after the other.
--
-- It also clears what a special move leaves behind: other half-done sequences, which would swallow the next
-- Defend (see control.has_leftover).
--
-- And it plays the moves of the slide controls (see touch_gamepad.slide): a finger that went over Defend and Attack or
-- Jump. While it is on its way the fighter keeps defending and everything is put in order, so that the move starts with
-- the first keys the match reads after the finger lifts.
--
-- It only rewrites a local player's held letters into the original order, before a recording or a
-- network peer sees them, so replays and other OpenLF2 versions play them like any other keys.
local combo_assist = {}

-- In script frames (30 per second).
local action_window = 12  -- Attack or Jump at most this long after Defend
local early_action = 3    -- or this long before it (two thumbs rarely land together)
local release_window = 8  -- a direction let go at most this long before Defend still counts
-- A match reads its keys every other frame: each step lasts exactly one read.
local step_frames = 2

local directions = {"r", "l", "u", "d"} -- sideways first when two were pressed together
local letters = {"u", "d", "l", "r", "c", "b", "f"}
local hit_direction = {r = "F", l = "F", u = "U", d = "D"}
local hit_action = {c = "a", b = "j"}
local long_ago = -1000
-- Slides: how long the stick rests for a finger that stays on Attack or Jump, how long a lifted one may take to get its
-- move started, and how often Defend is pressed anew when other keys have cut its sequence short.
local slide_rest, slide_patience, slide_presses = 15, 30, 3
local slide_memory = 45 -- how long a move that cannot start yet keeps the stick quiet
local defended, directed, complete = 1, 2, 3 -- constants.combo_states

function combo_assist.create()
    local state = {frame = 0, held = {}, pressed = {}, released = {}, sent = "", same = 0}
    for _, letter in ipairs(letters) do state.pressed[letter], state.released[letter] = long_ago, long_ago end
    return state
end

-- The direction meant by a Defend pressed at `defend`: the one held longest, else the last let go.
local function pick_direction(state, held, defend)
    local best
    for _, letter in ipairs(directions) do
        if held[letter] and (not best or state.pressed[letter] < state.pressed[best]) then best = letter end
    end
    if best then return best end
    for _, letter in ipairs(directions) do
        if defend - state.released[letter] <= release_window
           and (not best or state.released[letter] > state.released[best]) then
            best = letter
        end
    end
    return best
end

-- Whether Defend, direction, action already came in the original's order.
local function in_order(state, defend, action)
    if state.pressed[action] < defend then return false end
    for _, letter in ipairs(directions) do
        if state.pressed[letter] >= defend then return true end
    end
    return false
end

local function find_move(state, held, can)
    local now, defend = state.frame, state.pressed.f
    for _, action in ipairs({"c", "b"}) do
        local pressed = state.pressed[action]
        if (pressed == now and now - defend <= action_window) or (defend == now and now - pressed <= early_action) then
            local direction = not in_order(state, defend, action) and pick_direction(state, held, defend)
            local hit = direction and hit_direction[direction] .. hit_action[action]
            if hit and can(hit) then
                -- A fighter with a Defend, Jump, Attack move gets one more read to see whether Attack follows.
                local wait = action == "b" and can("ja") and 2 or 1
                return {direction = direction, action = action, hit = hit, defend = defend, step = 1, left = wait * step_frames,
                    defending = held.f or now - defend < step_frames}
            end
        end
    end
end

local function play(state, raw, can, sliding)
    state.frame = state.frame + 1
    local held = {}
    for _, letter in ipairs(letters) do
        held[letter] = raw:find(letter, 1, true) ~= nil
        if held[letter] and not state.held[letter] then state.pressed[letter] = state.frame end
        if state.held[letter] and not held[letter] then state.released[letter] = state.frame end
    end
    state.held = held
    if not state.move and not sliding then
        state.move = find_move(state, held, can)
        if state.move then state.pressed.f = long_ago end -- one move for each Defend
    end
    if state.move and state.move.step == 1 and can("ja")
       and state.pressed.c >= state.move.defend and state.pressed.b >= state.move.defend then
        -- Defend, Jump, Attack is a move of its own; the held direction would cancel it.
        state.move.direction, state.move.action, state.move.hit = "", "bc", "ja"
    end
    local move = state.move
    if not move then return raw end
    if move.left == 0 then
        -- A frame that names the move starts it at once from a direction and a button pressed together. In any other
        -- (a punch, a roll) the button must come after the direction for the game to remember the move until it can start.
        move.step = move.step + 1
        if move.step == 2 and can(move.hit, true) then move.step = 3 end
        move.left = step_frames
    end
    move.left = move.left - 1
    local result = move.defending and "f" or ""
    -- Step 1 is only Defend for one read, so that the direction and the button are fresh presses afterwards. A Defend
    -- that was already let go is not repeated in any step: a second one cancels the sequence.
    if move.step == 2 then
        result = result .. move.direction
    elseif move.step == 3 then
        result = result .. move.direction .. move.action
        if move.left == 0 then state.move = nil end
    end
    return result
end

-- The move a slide means: {hit, direction, action}, or nil when the fighter has none for it. The stick's clearest direction
-- with a move wins; without a direction it is the move to where the fighter looks. Attack and Jump together are Defend,
-- Jump, Attack, or what the last of them means for a fighter without that move.
local function slide_move(slide, can, fighter)
    if slide.collected.b and slide.collected.c and (can("ja") or fighter.triple) then
        return {hit = "ja", direction = "", action = "bc"}
    end
    local choices = #slide.directions > 0 and slide.directions or {fighter.left and "l" or "r"}
    for _, direction in ipairs(choices) do
        local hit = hit_direction[direction] .. hit_action[slide.last]
        if can(hit) then return {hit = hit, direction = direction, action = slide.last} end
    end
    return nil
end

local function any(text, wanted) return wanted ~= "" and text:find("[" .. wanted .. "]") ~= nil end

-- One read's letters for a slide, going by how far the match's own sequence has come; `last` is what it read before.
-- Defend has to be a fresh press with nothing after it, then the direction, then the button; the last two may come together
-- when the fighter's frame starts the move at once. The second result says that these letters are the move itself.
local function slide_step(slide, move, last, can, fighter)
    local reached = fighter.sequence(move.hit, move.direction == "l")
    local defend = slide.lifted and "" or "f"
    if reached == directed and (slide.lifted or move.hit ~= "ja") then
        local first = move.hit == "ja" and "b" or move.direction
        if not slide.lifted then return defend .. first end
        if any(last, move.hit == "ja" and "c" or move.action) then return first end
        return move.direction .. move.action, true
    end
    if reached == defended then
        if not slide.lifted then return defend end
        if any(last, move.direction) or any(last, move.action) then return "" end
        if can(move.hit, true) or (move.hit == "ja" and fighter.triple and not can("ja")) then
            return move.direction .. move.action, true
        end
        -- In another frame (a punch, a jump, a roll) the game remembers a move whose keys come one after the other.
        return move.hit == "ja" and "b" or move.direction
    end
    if any(last, "f") then return "" end
    slide.presses = slide.presses + 1
    return "f"
end

-- The letters to play while a slide is under way or its move is being started; nil when there is none.
local function play_slide(state, raw, can, fighter, given)
    local slide = state.slide
    if given and fighter then
        slide = slide or {age = 0, presses = 0}
        if not slide.lifted then
            slide.move = slide_move(given, can, fighter)
            if given.lifted then slide.lifted, slide.age, slide.presses = true, 0, 0 end
        end
    elseif not (slide and slide.lifted and fighter) then slide = nil end
    state.slide = slide
    if not slide then return nil end
    if not slide.move then
        if slide.lifted then state.slide = nil end
        return nil
    end
    if state.move then return nil end -- a move from single presses ends first
    slide.age = slide.age + 1
    if slide.lifted and slide.age > slide_patience or slide.presses > slide_presses then
        if slide.lifted then state.slide = nil end
        return nil
    end
    -- The stick works again for a finger that stays where it is.
    if not slide.lifted and slide.age > slide_rest then return nil end
    -- What was played last has to be read first.
    if state.same < step_frames then return state.sent end
    local move = slide.move
    local result, final = slide_step(slide, move, state.sent, can, fighter)
    if final then
        state.slide, state.final = nil, {letters = result, left = step_frames}
        state.pressed.f = long_ago -- one move for each Defend
        state.waiting = {hit = move.hit, left = move.direction == "l", keep = move.direction, frames = slide_memory}
    end
    return result
end

-- A slide during a roll or a jump: the game remembers the move until it can start, but any fresh press ends that. So the
-- stick is left out until then, but for the move's own direction as long as it stays held.
local function wait_for_move(state, raw, fighter)
    local waiting = state.waiting
    if not waiting then return raw end
    waiting.frames = waiting.frames - 1
    if waiting.frames == 0 or not fighter
       or (not state.final and fighter.sequence(waiting.hit, waiting.left) ~= complete) then
        state.waiting = nil
        return raw
    end
    if not raw:find(waiting.keep, 1, true) then waiting.keep = "" end
    return (raw:gsub("[udlr]", function(letter) return letter == waiting.keep and letter or "" end))
end

-- raw: the letters a player holds this frame ("udlrcbf" subset). can(hit, now): whether the fighter
-- has the move named by a frame's hit field ("Fa", "Uj", "ja" ...); with `now`, whether its current
-- frame starts it. leftover: whether such a half-done sequence is waiting.
-- fighter: what a slide needs to know about the fighter (left: where it looks, triple: whether Defend, Jump, Attack does
-- something, sequence(hit, left): how far that sequence has come), or nil. slide: the player's slide, see
-- touch_gamepad.slide. Returns the letters to play.
function combo_assist.update(state, raw, can, leftover, fighter, slide)
    raw = wait_for_move(state, raw, fighter)
    local played = play(state, raw, can, slide ~= nil or state.slide ~= nil)
    local sliding = not state.final and play_slide(state, raw, can, fighter, slide)
    if state.final then
        sliding, state.final.left = state.final.letters, state.final.left - 1
        if state.final.left == 0 then state.final = nil end
    end
    if sliding then played, state.clear, leftover = sliding, nil, false end
    if leftover and not state.clear then
        -- Two different directions, one read each, end every sequence: the first ends all but its own, the second those.
        -- They do nothing else during the move that has just started.
        local clear = {left = step_frames}
        for _, letter in ipairs({"d", "u", "l", "r"}) do
            if #clear < 2 and not played:find(letter, 1, true) and not (state.played or ""):find(letter, 1, true) then
                clear[#clear + 1] = letter
            end
        end
        if #clear == 2 then state.clear = clear end
    end
    state.played = played
    local clear = state.clear
    if clear then
        if not played:find(clear[1], 1, true) then played = played .. clear[1] end
        clear.left = clear.left - 1
        if clear.left == 0 then
            table.remove(clear, 1)
            clear.left = step_frames
            if #clear == 0 then state.clear = nil end
        end
    end
    state.same = played == state.sent and state.same + 1 or 1
    state.sent = played
    return played
end

return combo_assist

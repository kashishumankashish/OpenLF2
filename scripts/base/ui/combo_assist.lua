-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- OpenLF2 extension: special moves also work with the direction first. The original wants Defend,
-- then a direction, then Attack or Jump; here a direction that is already held (or was just let
-- go) counts when Defend and Attack or Jump follow quickly, together or one after the other.
--
-- It also clears what a special move leaves behind: other half-done sequences, which would swallow the next
-- Defend (see control.has_leftover).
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

function combo_assist.create()
    local state = {frame = 0, held = {}, pressed = {}, released = {}}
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

local function play(state, raw, can)
    state.frame = state.frame + 1
    local held = {}
    for _, letter in ipairs(letters) do
        held[letter] = raw:find(letter, 1, true) ~= nil
        if held[letter] and not state.held[letter] then state.pressed[letter] = state.frame end
        if state.held[letter] and not held[letter] then state.released[letter] = state.frame end
    end
    state.held = held
    if not state.move then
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

-- raw: the letters a player holds this frame ("udlrcbf" subset). can(hit, now): whether the fighter
-- has the move named by a frame's hit field ("Fa", "Uj", "ja" ...); with `now`, whether its current
-- frame starts it. leftover: whether such a half-done sequence is waiting. Returns the letters to play.
function combo_assist.update(state, raw, can, leftover)
    local played = play(state, raw, can)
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
    return played
end

return combo_assist

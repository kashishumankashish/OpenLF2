-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- OpenLF2 extension: on-screen touch gamepad for player 1 during a live match. Shows only
-- when the last input was touch-driven; other pages already handle direct taps.
--
-- C++ only reports held fingers in viewport coordinates, plus the window's edges (letterbox
-- bars lie beyond the 794x550 picture); this module owns all hit-testing and draws as an
-- overlay so it can sit in the bars.
local constants = require("base/game/constants")
local font = require("base/ui/font")
local gamepad = {}

-- Left floating joystick: a finger down in the zone recenters the base; direction comes from
-- the knob's offset past a dead zone (8-way, diagonals set two). Keeps following that finger
-- outside the zone.
-- `run_distance`: running needs a double-tap, not a hold; past this distance the stick fakes
-- that double-tap itself (run_pulse), since a held stick never releases.
-- Position and size come from the configured layout (options.gamepad), measured from the
-- window's edges (`screen`: their viewport coordinates, beyond 0..794 / 0..550 in letterbox
-- bars); distances below are authored for radius 56 and scale with it.
local function build_stick(config, screen, digipad, slide)
    local x, y = screen.left + math.floor(config.left), screen.bottom - math.floor(config.bottom)
    local radius = math.floor(config.radius)
    local scale = radius / 56
    if digipad then
        -- A fixed cross: a finger within a margin of it steers, with 8 directions as on the stick, and
        -- running is the player's own double tap, so there is no run pulse.
        return {zone = {left = x - radius * 1.4, top = y - radius * 1.4, right = x + radius * 1.4, bottom = y + radius * 1.4},
            default_x = x, default_y = y, radius = radius, travel = radius, deadzone = 14 * scale, threshold = 0.4,
            run_distance = math.huge, run_rearm_distance = 0, knob = 0, knob_inner = 0, fixed = true}
    end
    if slide then
        -- Under the thumb wherever it comes down in the left half. The base follows a thumb that goes further than
        -- `leash`, so that turning around never needs a long way back.
        return {zone = {left = -math.huge, top = -math.huge, right = (screen.left + screen.right) / 2, bottom = math.huge},
            default_x = x, default_y = y, radius = radius, travel = 60 * scale, leash = 68 * scale,
            deadzone = 14 * scale, threshold = 0.4, run_distance = 51 * scale, run_rearm_distance = 30 * scale,
            knob = math.floor(24 * scale), knob_inner = math.floor(18 * scale)}
    end
    return {zone = {left = screen.left, top = y - 150 * scale, right = x + 205 * scale, bottom = y + 80 * scale},
        default_x = x, default_y = y, radius = radius, travel = 60 * scale,
        deadzone = 14 * scale, threshold = 0.4, run_distance = 51 * scale, run_rearm_distance = 30 * scale,
        knob = math.floor(24 * scale), knob_inner = math.floor(18 * scale)}
end
-- Right action buttons: attack is primary/biggest (thumb rests there); jump/defend are reached
-- by rolling the thumb.
-- Chords: pressing several buttons at once. Each is enabled only while the fighter has a move
-- for it (see `gamepad.set_available`).
local chords = {"da", "dj", "daj"}
local chord_letters = {da = {"f", "c"}, dj = {"f", "b"}, daj = {"f", "b", "c"}}
local chord_labels = {da = "D+A", dj = "D+J", daj = "D+J+A"}
local chord_fill, chord_pressed = {70, 55, 95}, {130, 105, 190}
-- The slide controls have three buttons of one size and no chords. Defend is where the thumb rests, Attack left of it,
-- Jump above; between any two there is room for a short slide that passes well clear of the third.
local slide_places = {f = {right = 188, bottom = 92, radius = 38}, c = {right = 286, bottom = 146, radius = 38},
    b = {right = 184, bottom = 196, radius = 38}}
local function build_buttons(layout, screen, slide)
    local function button(action, label, fill, pressed)
        local config = (slide and slide_places or layout)[action]
        local letters = chord_letters[action]
        label = label or chord_labels[action]
        return {action = action, letters = letters, label = label, x = screen.right - math.floor(config.right),
            y = screen.bottom - math.floor(config.bottom), radius = math.floor(config.radius),
            fill = fill, pressed = pressed}
    end
    local list = {button("c", "ATK", {90, 45, 40}, {170, 80, 65}), button("b", "JUMP", {40, 80, 50}, {80, 160, 100}),
        button("f", "DEF", {40, 55, 90}, {75, 105, 175})}
    if slide then return list end
    for _, button_action in ipairs(chords) do list[#list + 1] = button(button_action, nil, chord_fill, chord_pressed) end
    return list
end
local outline = {18, 18, 22}
local disabled_fill = {34, 34, 38}

-- A slide: a finger that comes down on a button and goes on to others without lifting. With Defend among them it is a
-- combo, whatever the order, which comes out when the finger lifts; until then Defend is held from the moment it is
-- reached. Distances are in viewport pixels, from a button's edge.
local slide_rules = {
    passing = 14,     -- a finger passing this close to a button collects it
    least = 20,       -- but only once it has gone this far from where it came down: a resting thumb rolls a little
    home = 6,         -- this far inside the button it started on again, the slide starts over: the way to take one back
    direction = 8,    -- frames a direction still counts after the stick was let go
}
-- Attack and Jump may be the start of a slide to Defend, and a punch or a jump would come before its move. So their press
-- waits this many frames, and as long as the finger is on its way. It does not wait when there is no such move, when
-- another finger holds Defend, or right after the same button (hitting it again and again).
local press_patience = {c = 1, b = 2}
local press_limits = {step = 1.4, distance = 2, longest = 10, again = 12}

-- The run pulse: release/press/release/press, mimicking a human double-tap within the dash
-- window. Each step holds two frames since input is only re-read every other frame.
local run_pulse_steps = {false, false, true, true, false, false, true, true}

-- A match reads its keys every other frame, so each press and each release lasts at least that long;
-- a shorter one could fall between two reads. `presses` marks letters pressed anew this frame.
local steady_frames = 2
local letter_order = {"u", "d", "l", "r", "c", "b", "f"}
local opposite = {l = "r", r = "l", u = "d", d = "u"}
local function steady(state, held, presses)
    local letters = {}
    for _, letter in ipairs(letter_order) do
        local key = state.keys[letter]
        if not key then
            key = {on = false, frames = steady_frames, queued = false, raw = false}
            state.keys[letter] = key
        end
        local wanted = held[letter] == true
        if wanted and (presses[letter] or not key.raw) then key.queued = true end
        key.raw = wanted
        local settled = key.frames >= steady_frames
        if key.on then
            -- Turning around releases the old direction at once.
            if (settled and (key.queued or not wanted)) or (not wanted and held[opposite[letter]]) then
                key.on, key.frames = false, 0
            end
        elseif key.queued and settled then
            key.on, key.frames, key.queued = true, 0, false
        end
        key.frames = key.frames + 1
        if key.on then letters[#letters + 1] = letter end
    end
    return table.concat(letters)
end

local default_screen = {left = 0, top = 0, right = constants.screen.width, bottom = constants.screen.height}

-- Rebuilds the stick and buttons when the window's edges moved (resize, fullscreen).
local function fit(state, screen)
    local old = state.screen
    if old and old.left == screen.left and old.top == screen.top and old.right == screen.right
       and old.bottom == screen.bottom then
        return
    end
    state.screen = screen
    local digipad = state.digipad and not state.slide_style
    state.stick = build_stick(digipad and state.layout.dpad or state.layout.stick, screen, digipad, state.slide_style)
    local pause = state.layout.pause
    state.tolerance = state.layout.touch.tolerance
    state.pause = {x = screen.right - math.floor(pause.right), y = screen.top + math.floor(pause.top),
        radius = math.floor(pause.radius)}
    local fast = state.layout.fast
    state.fast = {x = screen.left + math.floor(fast.left), y = screen.top + math.floor(fast.top),
        radius = math.floor(fast.radius)}
    state.buttons = build_buttons(state.layout, screen, state.slide_style)
    if not state.finger then
        state.base_x, state.base_y = state.stick.default_x, state.stick.default_y
        state.knob_x, state.knob_y = state.base_x, state.base_y
    end
end

function gamepad.create(layout, digipad)
    local state = {layout = layout, digipad = digipad == true, held = {}, available = {}, visible = false, run_pulse_step = 0,
        keys = {}, known = {}, fingers = {}, slide_style = false, queue = {}, queue_wait = 0,
        clock = 0, pressed_at = {}}
    fit(state, default_screen)
    return state
end

-- Forgets every finger and key.
local function release_all(state)
    state.finger, state.held, state.keys, state.known, state.fingers = nil, {}, {}, {}, {}
    state.queue, state.queue_wait = {}, 0
end

-- Switches between the usual controls and the slide controls (a stick wherever the thumb lands, moves by sliding from
-- button to button), which the page around the web build draws, see page_text. Fingers that are down start over.
function gamepad.set_slide(state, slide)
    slide = slide == true
    if state.slide_style == slide then return end
    local screen = state.screen
    state.slide_style, state.screen = slide, nil
    release_all(state)
    state.run_armed, state.run_pulse, state.heading, state.lifted = nil, nil, nil, nil
    fit(state, screen)
end

local function clamp(value, low, high) return math.max(low, math.min(high, value)) end
local function inside_zone(zone, x, y) return x >= zone.left and x <= zone.right and y >= zone.top and y <= zone.bottom end

-- Which chord buttons ("da", "dj", "daj") are enabled; the others cannot be pressed.
function gamepad.set_available(state, available) state.available = available end

-- state: from `create`. input: the frame's input; pass touch_active=false to release the held
-- finger and hide (paused/replaying/other screens).
-- The button (or the pause button) a finger presses: the one whose edge is nearest, as long as
-- the finger is within `tolerance` pixels of it, so a slightly missed press still counts.
local function target_at(state, touch, mode)
    local best, best_gap
    local function consider(target)
        local gap = math.sqrt((touch.x - target.x) ^ 2 + (touch.y - target.y) ^ 2) - target.radius
        if gap <= state.tolerance and (not best_gap or gap < best_gap) then best, best_gap = target, gap end
    end
    if mode ~= "full" then consider(state.pause); consider(state.fast) end
    if mode ~= "pause" then
        for _, button in ipairs(state.buttons) do consider(button) end
    end
    return best
end

local function edge_gap(button, x, y) return math.sqrt((x - button.x) ^ 2 + (y - button.y) ^ 2) - button.radius end
-- The nearest a finger came to `button` on its way from (ax, ay) to (bx, by): how far from the edge, and where.
local function passing_gap(button, ax, ay, bx, by)
    local dx, dy = bx - ax, by - ay
    local length = dx * dx + dy * dy
    local share = length > 0 and clamp(((button.x - ax) * dx + (button.y - ay) * dy) / length, 0, 1) or 0
    local x, y = ax + dx * share, ay + dy * share
    return edge_gap(button, x, y), x, y
end
-- The finger is on another button now.
local function reach(finger, button)
    local action = button.action
    finger.over, finger.age = button, 0
    finger.visited[action] = true
    if action == "f" then finger.waiting = {}
    else
        finger.last = action
        if not finger.visited.f then finger.waiting[#finger.waiting + 1] = action end
    end
end
-- Takes a sliding finger on to (x, y); a fast one may cross a whole button between two positions.
local function slide_to(state, finger, x, y)
    local reached = {}
    for _, button in ipairs(state.buttons) do
        if button ~= finger.over then
            local gap, near_x, near_y = passing_gap(button, finger.x, finger.y, x, y)
            if gap <= slide_rules.passing and gap < edge_gap(finger.over, near_x, near_y)
               and (near_x - finger.start_x) ^ 2 + (near_y - finger.start_y) ^ 2 >= slide_rules.least ^ 2 then
                reached[#reached + 1] = {button = button, way = (near_x - finger.x) ^ 2 + (near_y - finger.y) ^ 2}
            end
        end
    end
    table.sort(reached, function(a, b) return a.way < b.way end)
    for _, entry in ipairs(reached) do
        -- Back on the button it started on, a combo is taken back (once well inside, see below).
        if entry.button ~= finger.home or not finger.visited.f then reach(finger, entry.button) end
    end
    finger.x, finger.y = x, y
    if finger.visited.f and finger.over ~= finger.home and edge_gap(finger.home, x, y) <= -slide_rules.home then
        finger.visited, finger.waiting, finger.last = {[finger.home.action] = true}, {}, nil
        if finger.home.action ~= "f" then finger.last = finger.home.action end
        finger.over, finger.quiet = finger.home, true -- its own button is not pressed by that
    end
end
-- The directions a slide goes with, the clearest first: those of the stick, or those it had a moment ago.
local function slide_directions(state)
    local heading = state.heading
    return heading and heading.age <= slide_rules.direction and heading.letters or {}
end
-- Presses what the finger has been on, one button after the other.
local function press_waiting(state, finger)
    for _, letter in ipairs(finger.waiting) do state.queue[#state.queue + 1] = letter end
    finger.waiting = {}
end
-- A slide that ends short of a button still means the one it is nearest to.
local function slide_end(state, finger)
    if (finger.x - finger.start_x) ^ 2 + (finger.y - finger.start_y) ^ 2 >= slide_rules.least ^ 2 then
        local best, best_gap = nil, state.tolerance
        for _, button in ipairs(state.buttons) do
            local gap = edge_gap(button, finger.x, finger.y)
            if gap <= best_gap then best, best_gap = button, gap end
        end
        if best and best ~= finger.over and (finger.over == finger.home or (best.action == "f" and not finger.visited.f)) then
            reach(finger, best)
        end
    end
    if finger.visited.f and finger.last then
        state.lifted = {collected = finger.visited, last = finger.last, directions = {}, lifted = true} -- the stick is read later
    end
    press_waiting(state, finger)
end
-- Whether an Attack or Jump that has just been touched may wait for a slide to Defend.
local function may_wait(state, finger, letter)
    if not (state.available.daj or state.available[letter == "c" and "da" or "dj"]) then return false end
    if state.clock - (state.pressed_at[letter] or -1000) <= press_limits.again then return false end
    for _, other in pairs(state.fingers) do
        if other ~= finger and other.visited and other.visited.f then return false end
    end
    return true
end
-- What each finger does with the slide controls is settled where it came down: "stick" in the left half, "slide" on
-- Defend, Attack or Jump during a match, "button" on any other button and in the menus, where it works as with the usual
-- controls. A finger that came down beside the buttons takes on the first one it meets.
local function follow_finger(state, touch, trail, mode)
    local finger = state.fingers[touch.id]
    if not finger then
        local first = trail[1] or touch
        finger = {x = first.x, y = first.y}
        state.fingers[touch.id] = finger
        if not target_at(state, first, mode) and inside_zone(state.stick.zone, first.x, first.y) then finger.role = "stick" end
    end
    if finger.role == "stick" then return nil end
    if not finger.role then
        local met = target_at(state, finger, mode) or target_at(state, touch, mode)
        if not met then finger.x, finger.y = touch.x, touch.y; return nil end
        finger.role = met.action and mode == "match" and "slide" or "button"
        if finger.role == "slide" then
            finger.home, finger.start_x, finger.start_y = met, finger.x, finger.y
            finger.visited, finger.waiting = {}, {}
            reach(finger, met)
        end
    end
    if finger.role == "button" then return target_at(state, touch, mode) end
    local from_x, from_y = finger.x, finger.y
    for _, point in ipairs(trail) do slide_to(state, finger, point.x, point.y) end
    slide_to(state, finger, touch.x, touch.y)
    if finger.visited.f then
        for _, button in ipairs(state.buttons) do
            if button.action == "f" then return button end
        end
    end
    local letter = finger.waiting[1]
    if letter then
        local moving = (finger.x - from_x) ^ 2 + (finger.y - from_y) ^ 2 >= press_limits.step ^ 2
            and (finger.x - finger.start_x) ^ 2 + (finger.y - finger.start_y) ^ 2 >= press_limits.distance ^ 2
        local patience = moving and press_limits.longest or press_patience[letter]
        if finger.age >= patience or not may_wait(state, finger, letter) then press_waiting(state, finger) end
    end
    finger.age = finger.age + 1
    return nil
end
-- The fingers that lifted since the last frame; `trails` holds the last bit of their way.
local function lift_fingers(state, by_id, trails)
    for id, finger in pairs(state.fingers) do
        if not by_id[id] then
            if finger.role == "slide" then
                for _, point in ipairs(trails[id] or {}) do slide_to(state, finger, point.x, point.y) end
                slide_end(state, finger)
            end
            state.fingers[id] = nil
        end
    end
end
-- The combo under way, or the one that ended this frame: {collected = {c, b}, last, directions, lifted}, or nil.
function gamepad.slide(state)
    if state.lifted then return state.lifted end
    for _, finger in pairs(state.fingers) do
        if finger.role == "slide" and finger.visited.f and finger.last then
            return {collected = finger.visited, last = finger.last, directions = slide_directions(state), lifted = false}
        end
    end
    return nil
end

-- `mode`: "full" (default: stick and buttons), "match" (the same plus the pause button) or
-- "pause" (only the pause button is live: the match is paused or replaying).
-- Returns held letters ("udlrcbf" subset), or "" while hidden, and whether the pause and the fast-forward
-- button are held; a run pulse briefly overrides l/r on its own.
function gamepad.update(state, input, mode)
    mode = mode or "full"
    fit(state, input.screen or default_screen)
    local stick, buttons = state.stick, state.buttons
    local screen = state.screen
    state.visible = input.touch_active == true
    state.lifted = nil
    if not state.visible then
        release_all(state)
        state.base_x, state.base_y = stick.default_x, stick.default_y
        state.knob_x, state.knob_y = stick.default_x, stick.default_y
        return "", false, false
    end
    local touches = input.touches or {}
    local by_id, trails = {}, {}
    for _, touch in ipairs(touches) do by_id[touch.id] = touch end
    if state.slide_style then
        for _, point in ipairs(input.trail or {}) do
            trails[point.id] = trails[point.id] or {}
            table.insert(trails[point.id], point)
        end
        if mode ~= "pause" then lift_fingers(state, by_id, trails) end
    end
    local pressed, newly = {}, {}
    for _, touch in ipairs(touches) do
        local target
        if state.slide_style and mode ~= "pause" then target = follow_finger(state, touch, trails[touch.id] or {}, mode)
        else target = target_at(state, touch, mode) end
        if target then
            pressed[target] = true
            if not state.known[touch.id] then newly[target] = true end
        end
    end
    local pause_held = pressed[state.pause] == true
    local fast_held = pressed[state.fast] == true
    state.pause_held, state.fast_held, state.mode = pause_held, fast_held, mode
    if mode == "pause" then
        release_all(state)
        state.base_x, state.base_y = stick.default_x, stick.default_y
        state.knob_x, state.knob_y = stick.default_x, stick.default_y
        state.run_armed, state.run_pulse = nil, nil
        return "", pause_held, fast_held
    end

    local owner = state.finger and by_id[state.finger]
    local new_owner = false
    if not owner then
        state.finger = nil
        for _, touch in ipairs(touches) do
            local steers
            if state.slide_style then steers = state.fingers[touch.id].role == "stick"
            else steers = inside_zone(stick.zone, touch.x, touch.y) end
            if steers then
                state.finger, owner = touch.id, touch
                new_owner = not state.known[touch.id]
                break
            end
        end
        if owner and state.slide_style then
            local first = new_owner and trails[owner.id] and trails[owner.id][1] or owner
            state.base_x, state.base_y = first.x, first.y
        elseif owner and not stick.fixed then
            state.base_x = clamp(owner.x, screen.left + stick.radius, screen.right - stick.radius)
            state.base_y = clamp(owner.y, screen.top + stick.radius, screen.bottom - stick.radius)
        end
    end
    local held = {}
    if owner then
        local dx, dy = owner.x - state.base_x, owner.y - state.base_y
        local distance = math.sqrt(dx * dx + dy * dy)
        if stick.leash and distance > stick.leash then
            local share = stick.leash / distance
            dx, dy, distance = dx * share, dy * share, stick.leash
            state.base_x, state.base_y = owner.x - dx, owner.y - dy
        end
        if distance > 0 then
            local travel = math.min(distance, stick.travel)
            state.knob_x, state.knob_y = state.base_x + dx / distance * travel, state.base_y + dy / distance * travel
        else
            state.knob_x, state.knob_y = state.base_x, state.base_y
        end
        -- A held direction lets go a little later than it engages, so a resting thumb's jitter does not
        -- release and press it again (which would count as a double tap and run).
        local before = new_owner and {} or state.held
        local steering = before.l or before.r or before.u or before.d
        if distance > 0 and distance >= stick.deadzone * (steering and 0.7 or 1) then
            local function engaged(letter, share)
                return share > stick.threshold * (before[letter] and 0.75 or 1) or nil
            end
            held.r, held.l = engaged("r", dx / distance), engaged("l", -dx / distance)
            held.d, held.u = engaged("d", dy / distance), engaged("u", -dy / distance)
        end
        if state.slide_style and (held.l or held.r or held.u or held.d) then
            local sideways, upright = held.l and "l" or (held.r and "r" or nil), held.u and "u" or (held.d and "d" or nil)
            local letters = {sideways, upright}
            if not sideways or (upright and math.abs(dy) > math.abs(dx)) then letters = {upright, sideways} end
            state.heading = {letters = letters, age = -1}
        end
        -- Crossing run_distance arms a run pulse for l/r; returning past run_rearm_distance
        -- re-arms it (short of the edge, to avoid jitter).
        local run_letter = held.r and "r" or (held.l and "l" or nil)
        if run_letter and distance >= stick.run_distance then
            if state.run_armed ~= run_letter then
                state.run_armed, state.run_pulse, state.run_pulse_step = run_letter, run_pulse_steps, 1
            end
        elseif distance <= stick.run_rearm_distance then
            state.run_armed, state.run_pulse = nil, nil -- pulled back before the double tap was over
        end
    else
        state.base_x, state.base_y = stick.default_x, stick.default_y
        state.knob_x, state.knob_y = stick.default_x, stick.default_y
        state.run_armed, state.run_pulse = nil, nil
    end
    if state.heading then state.heading.age = state.heading.age + 1 end
    if state.lifted then state.lifted.directions = slide_directions(state) end
    local presses = {}
    if new_owner then
        for _, letter in ipairs({"u", "d", "l", "r"}) do presses[letter] = held[letter] end
    end
    if state.run_pulse then
        held[state.run_armed] = state.run_pulse[state.run_pulse_step]
        state.run_pulse_step = state.run_pulse_step + 1
        if state.run_pulse_step > #state.run_pulse then state.run_pulse = nil end
    end

    -- The slide controls' Attack and Jump: pressed when their turn comes, and held while the finger stays there.
    if state.slide_style then
        state.clock = state.clock + 1
        for _, finger in pairs(state.fingers) do
            if finger.role == "slide" and not finger.visited.f and not finger.quiet and #finger.waiting == 0 and #state.queue == 0
               and edge_gap(finger.over, finger.x, finger.y) <= state.tolerance then
                held[finger.over.action] = true
            end
        end
        if state.queue_wait > 0 then state.queue_wait = state.queue_wait - 1 end
        if state.queue_wait == 0 and state.queue[1] then
            local letter = table.remove(state.queue, 1)
            held[letter], presses[letter] = true, true
            state.pressed_at[letter], state.queue_wait = state.clock, steady_frames
        end
    end
    -- Any finger on a button holds it; multiple fingers can hold multiple buttons plus the stick.
    -- A disabled chord still catches fingers near it but does nothing.
    for _, button in ipairs(buttons) do
        if pressed[button] and (not button.letters or state.available[button.action]) then
            held[button.action] = true
            for _, letter in ipairs(button.letters or {button.action}) do
                held[letter] = true
                if newly[button] then presses[letter] = true end
            end
        end
    end
    state.held, state.known = held, {}
    for _, touch in ipairs(touches) do state.known[touch.id] = true end
    return steady(state, held, presses), pause_held, fast_held
end

-- A circle approximated by horizontal strips (no rounded primitive exists),
-- matching the game's chunky pixel look.
local circle_rows = {0.34, 0.63, 0.83, 0.96, 1, 1, 0.96, 0.83, 0.63, 0.34}
local function disc(context, cx, cy, radius, red, green, blue)
    -- Draw coordinates must be integers, so the finger-driven centre is rounded once here.
    cx, cy = math.floor(cx + 0.5), math.floor(cy + 0.5)
    local step = radius * 2 / #circle_rows
    for index, half_fraction in ipairs(circle_rows) do
        local top = math.floor(cy - radius + (index - 1) * step)
        local bottom = math.floor(cy - radius + index * step)
        local half = math.floor(half_fraction * radius)
        if half > 0 then context.fill(cx - half, top, half * 2, bottom - top, red, green, blue) end
    end
end

-- The small fast-forward button (two arrows) in the top left corner; lit while fast-forward is on.
local function draw_fast(state, context)
    local fast = state.fast
    local color = state.fast_held and {120, 120, 130} or (state.fast_on and {50, 120, 70} or {60, 60, 68})
    disc(context, fast.x, fast.y, fast.radius, outline[1], outline[2], outline[3])
    disc(context, fast.x, fast.y, fast.radius - 3, color[1], color[2], color[3])
    local half = math.max(3, math.floor(fast.radius * 0.45))
    -- Two right-pointing triangles, side by side, one pixel row at a time.
    for arrow = 0, 1 do
        local left = fast.x - half - 1 + arrow * half
        for row = -half, half do
            local width = half - math.abs(row) + 1
            context.fill(left, fast.y + row, width, 1, 235, 235, 240)
        end
    end
end

-- The small pause button (two bars) in the top right corner.
local function draw_pause(state, context)
    local pause = state.pause
    local color = state.pause_held and {120, 120, 130} or {60, 60, 68}
    disc(context, pause.x, pause.y, pause.radius, outline[1], outline[2], outline[3])
    disc(context, pause.x, pause.y, pause.radius - 3, color[1], color[2], color[3])
    local bar = math.max(2, math.floor(pause.radius / 4))
    local height = math.floor(pause.radius * 0.9)
    local top = pause.y - math.floor(height / 2)
    context.fill(pause.x - bar - 1, top, bar, height, 235, 235, 240)
    context.fill(pause.x + 2, top, bar, height, 235, 235, 240)
end

-- The digipad: a cross whose held arms light up (two arms for a diagonal).
local function draw_digipad(state, context, base_color, held_color)
    local x, y, length = state.stick.default_x, state.stick.default_y, state.stick.radius
    local half = math.floor(length * 0.3)
    local function cross(grow, color)
        context.fill(x - length - grow, y - half - grow, (length + grow) * 2, (half + grow) * 2, color[1], color[2], color[3])
        context.fill(x - half - grow, y - length - grow, (half + grow) * 2, length - half, color[1], color[2], color[3])
        context.fill(x - half - grow, y + half + grow, (half + grow) * 2, length - half, color[1], color[2], color[3])
    end
    cross(3, outline)
    cross(0, base_color)
    local held = state.held
    local function highlight(left, top, width, height)
        context.fill(left, top, width, height, held_color[1], held_color[2], held_color[3])
    end
    -- Draw the outer arms and each centre quadrant separately so diagonal highlights
    -- form one surface without blending their shared area twice.
    if held.r then highlight(x + half, y - half, length - half, half * 2) end
    if held.l then highlight(x - length, y - half, length - half, half * 2) end
    if held.d then highlight(x - half, y + half, half * 2, length - half) end
    if held.u then highlight(x - half, y - length, half * 2, length - half) end
    if held.u or held.l then highlight(x - half, y - half, half, half) end
    if held.u or held.r then highlight(x, y - half, half, half) end
    if held.d or held.l then highlight(x - half, y, half, half) end
    if held.d or held.r then highlight(x, y, half, half) end
end

-- The slide controls for the page (dist/web/touch-pad.js), which draws them over the picture at the screen's own
-- resolution and lets the buttons move with the fingers: "off", or the mode and then, each after a ';', the window's edges,
-- the three buttons, how near a finger has to be to press and to collect one and how far it has to go for that, the pause and
-- the fast-forward button (and whether that is on), the stick's radius, reach and leash, and the chords there is a move for.
function gamepad.page_text(state)
    if not state.slide_style or not state.visible then return "off" end
    local screen, stick = state.screen, state.stick
    local parts = {state.mode, table.concat({screen.left, screen.top, screen.right, screen.bottom}, ",")}
    for _, button in ipairs(state.buttons) do
        parts[#parts + 1] = table.concat({button.action, button.x, button.y, button.radius}, ",")
    end
    parts[#parts + 1] = table.concat({state.tolerance, slide_rules.passing, slide_rules.least, slide_rules.home}, ",")
    parts[#parts + 1] = table.concat({state.pause.x, state.pause.y, state.pause.radius}, ",")
    parts[#parts + 1] = table.concat({state.fast.x, state.fast.y, state.fast.radius, state.fast_on and 1 or 0}, ",")
    parts[#parts + 1] = table.concat({stick.radius, math.floor(stick.travel), math.floor(stick.leash)}, ",")
    parts[#parts + 1] = (state.available.da and "1" or "0") .. (state.available.dj and "1" or "0") .. (state.available.daj and "1" or "0")
    return table.concat(parts, ";")
end

-- Call only while state.visible; the caller hides it while paused or off the match screen.
function gamepad.draw(state, context)
    if not state.visible or state.slide_style then return end
    local stick, buttons = state.stick, state.buttons
    local button_context = {fill = function(x, y, width, height, red, green, blue)
        context.fill(x, y, width, height, red, green, blue, 168)
    end}
    context.overlay(true)
    if state.mode ~= "full" then
        draw_pause(state, button_context)
        draw_fast(state, button_context)
    end
    if state.mode == "pause" then
        context.overlay(false)
        return
    end
    local engaged = state.finger ~= nil
    local base_color = engaged and {55, 90, 130} or {48, 48, 56}
    local knob_color = engaged and {150, 190, 235} or {95, 95, 105}
    local stick_context = {fill = function(x, y, width, height, red, green, blue)
        context.fill(x, y, width, height, red, green, blue, 84)
    end}
    if stick.fixed then
        draw_digipad(state, stick_context, base_color, knob_color)
    else
        disc(stick_context, state.base_x, state.base_y, stick.radius, outline[1], outline[2], outline[3])
        disc(stick_context, state.base_x, state.base_y, stick.radius - 6, base_color[1], base_color[2], base_color[3])
        disc(stick_context, state.knob_x, state.knob_y, stick.knob, outline[1], outline[2], outline[3])
        disc(stick_context, state.knob_x, state.knob_y, stick.knob_inner, knob_color[1], knob_color[2], knob_color[3])
    end
    for _, button in ipairs(buttons) do
        local disabled = button.letters and not state.available[button.action]
        local color = disabled and disabled_fill or (state.held[button.action] and button.pressed) or button.fill
        disc(button_context, button.x, button.y, button.radius, outline[1], outline[2], outline[3])
        disc(button_context, button.x, button.y, button.radius - 6, color[1], color[2], color[3])
        font.draw(context, button.label, button.x, button.y - 8, nil, disabled and 0x606060 or nil, "center")
    end
    context.overlay(false)
end

return gamepad

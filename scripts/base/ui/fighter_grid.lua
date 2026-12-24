-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- OpenLF2 extension: every fighter as a face in a paged grid, for picking one by touch in the character menu. A tap
-- marks a fighter, a second tap on him or the Choose button takes him, a swipe or the arrows turn the page.
-- It opens by itself while the menu is used by touch, and with a mouse by a click on a slot.
-- Keys and the on-screen gamepad keep working as before.
local font = require("base/ui/font")
local i18n = require("base/i18n/i18n")
local grid = {}

local columns, rows = 6, 3
local cell_width, cell_height = 100, 86
-- The buttons are as high as a finger is wide on a small phone too: 66 of the game's 550 lines are 45 of its 375 points.
local left, top, header, footer = 97, 4, 22, 70
local width, height = columns * cell_width, header + rows * cell_height + footer
local per_page = columns * rows
local swipe, slack = 60, 24
grid.per_page, grid.columns, grid.header, grid.cell_height, grid.footer = per_page, columns, header, cell_height, footer

function grid.create() return {page = 1, open = false, fingers = {}} end

-- The part of the screen it covers while open: {left, top, right, bottom}.
function grid.area(state)
    return state.open and {left = left, top = top, right = left + width, bottom = top + height} or nil
end
local function within(area, x, y) return x >= area.left and x < area.right and y >= area.top and y < area.bottom end
grid.within = within

-- Fingers that let go since the last frame: {x, y, from_x, from_y}. The mouse button counts as one finger.
function grid.released(state, input)
    local held, done = {}, {}
    local touches = input.touches or {}
    if not input.touch_active and #touches == 0 and input.button and input.pointer_x then
        touches = {{id = 0, x = input.pointer_x, y = input.pointer_y}}
    end
    for _, touch in ipairs(touches) do
        local finger = state.fingers[touch.id] or {from_x = touch.x, from_y = touch.y}
        finger.x, finger.y = touch.x, touch.y
        held[touch.id] = finger
    end
    for id, finger in pairs(state.fingers) do
        if not held[id] and not finger.ignored then done[#done + 1] = finger end
    end
    state.fingers = held
    return done
end

-- Fingers that are down now do nothing any more when they let go, so that the tap that opened the grid is over.
local function forget(state)
    for _, finger in pairs(state.fingers) do finger.ignored = true end
end

local function pages(state) return math.max(1, math.ceil(#state.entries / per_page)) end
local function position_of(state, fighter)
    for position, entry in ipairs(state.entries) do
        if entry.index == fighter then return position end
    end
    return 1
end

-- entries: {index, name, picture} in the order they are shown. The page follows a fighter picked by other means.
function grid.show(state, entries, fighter, title)
    state.entries, state.title = entries, title
    if not state.open or state.marked ~= fighter then
        state.page, state.marked = math.ceil(position_of(state, fighter) / per_page), fighter
    end
    if not state.open then
        state.open = true
        forget(state)
    end
    state.page = math.min(state.page, pages(state))
end

function grid.hide(state)
    if state.open then forget(state) end
    state.open = false
end

-- What lies at a point: a list position, "previous", "next", "choose" or nil.
local function hit(state, x, y)
    if not within(grid.area(state), x, y) then return nil end
    local below = y - top - header
    if below >= rows * cell_height then
        local part = (x - left) / width
        return part < 0.3 and "previous" or part >= 0.7 and "next" or "choose"
    elseif below >= 0 then
        local position = (state.page - 1) * per_page + math.floor(below / cell_height) * columns
            + math.floor((x - left) / cell_width) + 1
        return state.entries[position] and position or nil
    end
end

local function turn(state, step) state.page = (state.page - 1 + step) % pages(state) + 1 end

-- Returns the fighter now marked and whether he was taken.
function grid.update(state, taps, fighter)
    local taken = false
    for _, tap in ipairs(taps) do
        local dx, dy = tap.x - tap.from_x, tap.y - tap.from_y
        if within(grid.area(state), tap.from_x, tap.from_y) then
            if math.abs(dx) >= swipe and math.abs(dx) > math.abs(dy) then turn(state, dx < 0 and 1 or -1)
            elseif math.abs(dx) <= slack and math.abs(dy) <= slack then
                local target = hit(state, tap.from_x, tap.from_y)
                if target == "previous" then turn(state, -1)
                elseif target == "next" then turn(state, 1)
                elseif target == "choose" then taken = true
                elseif target then
                    local picked = state.entries[target].index
                    if picked == fighter then taken = true end
                    fighter = picked
                end
            end
        end
    end
    state.marked = fighter
    return fighter, taken
end

function grid.draw(state, context, fighter)
    if not state.open then return end
    context.fill(left - 3, top - 3, width + 6, height + 6, 90, 119, 216)
    context.fill(left, top, width, height, 16, 24, 60)
    font.gdi(context, i18n.tr(state.title), left + 8, top + 3)
    if pages(state) > 1 then
        font.gdi(context, state.page .. " / " .. pages(state), left + width - 8, top + 3, 0x9b9bff, nil, "right")
    end
    for place = 0, per_page - 1 do
        local entry = state.entries[(state.page - 1) * per_page + place + 1]
        if entry then
            local x = left + (place % columns) * cell_width
            local y = top + header + math.floor(place / columns) * cell_height
            local marked = entry.index == fighter
            if marked then context.fill(x + 1, y + 1, cell_width - 2, cell_height - 2, 255, 255, 255) end
            context.fill(x + 3, y + 3, cell_width - 6, cell_height - 6, marked and 47 or 28, marked and 71 or 40, marked and 159 or 92)
            context.fill(x + 29, y + 7, 42, 47, 0, 0, 0)
            if entry.picture then context.image(entry.picture, x + 30, y + 8, false)
            else font.gdi(context, "?", x + 50, y + 24, nil, nil, "center") end
            local color = marked and 0xffffff or 0xc8d0f0
            local first, rest = entry.name:match("^(%S+)%s+(.+)$")
            if first and font.gdi_width(entry.name) > cell_width - 8 then -- a long name takes two lines
                font.gdi(context, first, x + 50, y + 54, color, nil, "center")
                font.gdi(context, rest, x + 50, y + 66, color, nil, "center")
            else font.gdi(context, entry.name, x + 50, y + 60, color, nil, "center") end
        end
    end
    local y = top + header + rows * cell_height + 4
    local function button(from, to, label, red, green, blue)
        local x, right = left + math.floor(width * from) + 4, left + math.floor(width * to) - 4
        context.fill(x, y, right - x, footer - 8, red, green, blue)
        font.gdi(context, label, math.floor((x + right) / 2), y + math.floor((footer - 8) / 2) - 8, nil, nil, "center")
    end
    if pages(state) > 1 then
        button(0, 0.3, "<  " .. i18n.tr("Page"), 40, 55, 110)
        button(0.7, 1, i18n.tr("Page") .. "  >", 40, 55, 110)
    end
    button(0.3, 0.7, i18n.tr("Choose"), 40, 110, 60)
end

return grid

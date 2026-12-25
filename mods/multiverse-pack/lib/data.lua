-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Builds frames, hit areas and object files in the form the game reads from its own data files. Every area here is
-- measured from the feet: x forward, y down, so that standing height is negative.
local item = require("base/game/item")
local data = {}

function data.copy(source)
    local copy = {}
    for key, value in pairs(source) do copy[key] = value end
    return copy
end

function data.round(value) return math.floor(value + 0.5) end

local function deep_copy(source)
    if type(source) ~= "table" then return source end
    local copy = {}
    for key, value in pairs(source) do copy[key] = deep_copy(value) end
    return copy
end

local function bounds(areas)
    if #areas == 0 then return {x = 0, y = 0, width = 0, height = 0} end
    local left, top, right, bottom = math.huge, math.huge, -math.huge, -math.huge
    for _, area in ipairs(areas) do
        left, top = math.min(left, area.x), math.min(top, area.y)
        right, bottom = math.max(right, area.x + area.width), math.max(bottom, area.y + area.height)
    end
    return {x = left, y = top, width = right - left, height = bottom - top}
end
data.bounds = bounds

-- fields: picture, wait, next and any other frame field, and
--   center = {x, y}: the feet inside the cell
--   body = {x, y, width, height}, measured from the feet
--   hits_with: a list of attacks, see data.attack
--   event = function(match, value, memory): runs once when an object enters the frame (see lib/runtime.lua)
function data.frame(fields)
    local frame = deep_copy(item.empty_frame)
    frame.undefined = nil
    frame.name = "pack"
    for key, value in pairs(fields) do
        if key ~= "center" and key ~= "body" and key ~= "hits_with" and key ~= "hits" then frame[key] = value end
    end
    for key, value in pairs(fields.hits or {}) do frame.hits[key] = value end
    local center = fields.center or {0, 0}
    frame.center_x, frame.center_y = center[1], center[2]
    local function area(box, target)
        target.x, target.y = data.round(box[1]) + center[1], data.round(box[2]) + center[2]
        target.width, target.height = data.round(box[3]), data.round(box[4])
        return target
    end
    frame.bodies, frame.interactions = {}, {}
    if fields.body then frame.bodies[1] = area(fields.body, {kind = 0}) end
    for index, attack in ipairs(fields.hits_with or {}) do
        frame.interactions[index] = area(attack.box, {kind = 0, dvx = attack.push or 0, dvy = attack.lift or 0,
            fall = attack.fall or 20, arest = 0, vrest = attack.rest or 20, respond = 0, effect = attack.effect or 0,
            bdefend = attack.guard or 16, injury = attack.damage or 20, zwidth = attack.depth or 0,
            catching_actions = {0, 0}, caught_actions = {0, 0}})
    end
    frame.body_bounds, frame.interaction_bounds = bounds(frame.bodies), bounds(frame.interactions)
    return frame
end

data.removed_frame = 399
data.first_own_frame = 235

-- Frames one after the other: data.sequence(first, {frame fields, ...}, after) links each to the next and the last
-- one to `after` (999: back to standing). Returns the frames by number and the first free number.
function data.sequence(first, list, after)
    local frames = {}
    for index, fields in ipairs(list) do
        local fields_with_next = data.copy(fields)
        fields_with_next.next = fields.next or (index == #list and (after or 999) or first + index)
        frames[first + index - 1] = data.frame(fields_with_next)
    end
    return frames, first + #list
end

-- The frames of a move that lets something go: `cells` of a config names four sprites, two before it goes, one as it does
-- and one after that; without it, `cell` and `release` do. All of it takes the same time either way.
function data.release(move, event)
    local cells = move.cells
    if not cells then
        local cell, release = move.cell, move.release or "cast"
        return {{cell = cell, wait = 3, mp = move.mp}, {cell = release, wait = 4, event = event}, {cell = release, wait = 4}}
    end
    return {{cell = cells[1], wait = 1, mp = move.mp}, {cell = cells[2], wait = 1}, {cell = cells[3], wait = 4, event = event},
        {cell = cells[4] or cells[3], wait = 4}}
end

local folder = "mods/multiverse-pack/"
function data.asset(name, ending) return folder .. name .. "." .. ending end

-- picture = {file = name in assets/ without .bmp, w =, h =, columns = 1, rows = 1}: w and h are the visible part of
-- a cell, which is one pixel larger to the right and below.
function data.sheet(picture)
    local path = data.asset(picture.file, "bmp")
    return {path = path, resource = path, declared_range = "", first_picture = 0, cell_width = picture.w,
        cell_height = picture.h, columns = picture.columns or 1, rows = picture.rows or 1}
end

-- The data of something that is not a fighter. `sound`: played when it hits.
function data.object(name, picture, frames, ticks, sound)
    frames[data.removed_frame] = data.frame({state = 9998, next = data.removed_frame, picture = -1})
    local hit = data.asset(sound or "fx-hit", "wav")
    return {name = name, sheets = {data.sheet(picture)}, movement = {}, strengths = {}, frames = frames, head = "none",
        weapon = {hp = 0, drop_hurt = 0, hit_sound = hit, drop_sound = hit, broken_sound = hit},
        pack = {ticks = ticks or {}}, token_checksum = 0}
end

-- A number for the contents of a config, the same on every machine. Recordings and network games compare it.
function data.checksum(value)
    local kind = type(value)
    local text
    if kind == "table" then
        local keys = {}
        for key in pairs(value) do keys[#keys + 1] = key end
        table.sort(keys, function(a, b) return tostring(a) < tostring(b) end)
        local sum = 7
        for _, key in ipairs(keys) do
            sum = (sum * 31 + data.checksum(tostring(key)) * 17 + data.checksum(value[key])) % 1000003
        end
        return sum
    elseif kind == "number" then text = string.format("%.4f", value)
    elseif kind == "function" then return 1
    else text = tostring(value) end
    local sum = 5
    for index = 1, #text do sum = (sum * 33 + text:byte(index)) % 1000003 end
    return sum
end

return data

-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Runs the game's own scripts and the pack without a window and without the original game files. Modules are put
-- together as scripts/runtime/bootstrap.lua does it. In place of the original data there is one stand-in fighter with
-- the numbered frames all fighters share; every value in it was made up for these tests.
local root = assert(ROOT, "run tools/multiverse-pack/tests/run.sh")
local harness = {resources = {}}

local function read(path)
    local file = io.open(path, "rb")
    if not file then return nil end
    local text = file:read("*a")
    file:close()
    return text
end
harness.read = read

local modules = {}
local function declare(kind, name, path)
    modules[name] = modules[name] or {}
    table.insert(modules[name], {kind = kind, path = path})
end
local function names_in(folder)
    local list, pipe = {}, io.popen('ls "' .. folder .. '"')
    for name in pipe:lines() do
        if name:match("%.lua$") then list[#list + 1] = name:sub(1, -5) end
    end
    pipe:close()
    table.sort(list)
    return list
end
local function manifest(id, folder)
    for line in (assert(read(folder .. "/package.manifest"), folder)):gmatch("[^\r\n]+") do
        local kind, target, file = line:match("^(%a+)=([^|]+)|(.+)$")
        if kind == "module" and target:find("*", 1, true) then
            local names = names_in(folder .. "/" .. file:match("^(.-)/%*"))
            for _, name in ipairs(names) do
                declare("module", id .. "/" .. target:gsub("%*", name), folder .. "/" .. file:gsub("%*", name))
            end
            modules[id .. "/" .. target:gsub("%*", "index")] = {{value = names}}
        elseif kind == "module" then declare("module", id .. "/" .. target, folder .. "/" .. file)
        elseif kind == "extend" then declare("extend", target, folder .. "/" .. file) end
    end
end
manifest("base", root .. "/scripts/base")
manifest("multiverse-pack", root .. "/mods/multiverse-pack")

-- ---- The stand-in fighter ----------------------------------------------------------------------------------------
local common = {}
local function frames(first, last, state, options)
    options = options or {}
    for index = first, last do
        local frame = {name = "stand-in", picture = 0, state = state, wait = options.wait or 2,
            next = index == last and (options.after or 999) or index + 1, dvx = 0, dvy = 0, dvz = 0, center_x = 39, center_y = 79,
            mp = 0, hits = {}, opoint = {kind = 0, x = 0, y = 0, action = 0, dvx = 0, dvy = 0, oid = 0, facing = 0},
            bpoint = {x = 0, y = 0}, cpoint = {kind = 0, x = 0, y = 0, injury = 0, cover = 0, vaction = 0, aaction = 0,
                jaction = 0, daction = 0, taction = 0, throwvx = 0, throwvy = 0, hurtable = 0, decrease = 0, dircontrol = 0},
            wpoint = {kind = 0, x = 0, y = 0, weaponact = 0, attacking = 0, cover = 0, dvx = 0, dvy = 0, dvz = 0},
            interactions = {}, bodies = {}}
        for _, key in ipairs({"a", "d", "j", "Fa", "Ua", "Da", "Fj", "Uj", "Dj", "ja"}) do frame.hits[key] = 0 end
        if not options.no_body then frame.bodies[1] = {kind = 0, x = 24, y = 18, width = 30, height = 61} end
        frame.body_bounds = frame.bodies[1] or {x = 0, y = 0, width = 0, height = 0}
        local hit = options.hit
        if hit and index == hit.frame then
            frame.interactions[1] = {kind = 0, x = 40, y = 26, width = 32, height = 24, dvx = hit.push or 2, dvy = 0, fall = hit.fall or 20,
                arest = 15, vrest = 0, respond = 0, effect = 0, bdefend = 16, injury = hit.damage or 20, zwidth = 0,
                catching_actions = {0, 0}, caught_actions = {0, 0}}
        end
        frame.interaction_bounds = frame.interactions[1] or {x = 0, y = 0, width = 0, height = 0}
        common[index] = frame
    end
end
frames(0, 3, 0, {after = 0}) frames(5, 8, 1) frames(9, 11, 2) frames(12, 15, 1) frames(16, 18, 2) frames(19, 19, 15)
frames(20, 59, 3) frames(60, 64, 3, {hit = {frame = 61}}) frames(65, 69, 3, {hit = {frame = 66}})
frames(70, 79, 3, {hit = {frame = 72, fall = 70, damage = 55, push = 12}}) frames(80, 84, 3)
frames(85, 89, 3, {hit = {frame = 86, fall = 70, damage = 55, push = 12}}) frames(90, 94, 15, {hit = {frame = 91, fall = 70, damage = 60}})
frames(95, 99, 5) frames(100, 109, 6) frames(110, 111, 7, {wait = 12}) frames(112, 114, 8) frames(115, 119, 15) frames(120, 129, 9)
frames(130, 149, 10) frames(180, 191, 12, {wait = 3, after = 185}) frames(200, 202, 13) frames(203, 206, 18) frames(207, 209, 15)
frames(210, 211, 4) frames(212, 212, 4, {after = 212}) frames(213, 217, 5) frames(218, 219, 15) frames(220, 225, 11)
frames(226, 229, 16, {wait = 6}) frames(230, 234, 14, {wait = 10, after = 219, no_body = true})
for index = 180, 191 do common[index].next = index end
common[185].next, common[191].next = 230, 230
local movement = {walking_frame_rate = 3, running_frame_rate = 3, walking_speed = 5, walking_speedz = 2.5, running_speed = 10,
    running_speedz = 1.6, heavy_walking_speed = 3, heavy_walking_speedz = 1.5, heavy_running_speed = 5, heavy_running_speedz = 0.8,
    jump_height = -16.3, jump_distance = 10, jump_distancez = 3.75, dash_height = -10, dash_distance = 18, dash_distancez = 5,
    rowing_height = -2, rowing_distance = 5}
local function stand_in(name)
    return {name = name, head = "stand/face.bmp", small = "stand/small.bmp", movement = movement, weapon = {hp = 0, drop_hurt = 0},
        sheets = {{path = "stand/sheet.bmp", first_picture = 0, cell_width = 79, cell_height = 79, columns = 10, rows = 7}},
        strengths = {}, frames = common, token_checksum = 1}
end

-- ---- The data files of crafted/ ------------------------------------------------------------------------------------
-- As much of src/resources/object_data.cpp as those files use; any other word in a frame is an error.
local names = {pic = "picture", centerx = "center_x", centery = "center_y", w = "width", h = "height"}
local lists = {itr = "interactions", bdy = "bodies"}
local function fields(target, text, where)
    for word, value in text:gmatch("(%S+)%s+(%S+)") do
        local key = word:match("^([%w_]+):$")
        key = names[key] or key
        if key == "sound" then target.sound = value
        elseif key and key:match("^hit_") then target.hits[key:sub(5)] = assert(tonumber(value), where)
        else
            assert(key and type(target[key]) == "number", where .. ": " .. word .. " " .. value)
            target[key] = assert(tonumber(value), where)
        end
    end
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
local function parse(text)
    local head = assert(text:match("<bmp_begin>(.-)<bmp_end>"))
    local sound = function(kind) return head:match("weapon_" .. kind .. "_sound:%s*(%S+)") end
    local result = {name = head:match("name:%s*(%S+)"), head = head:match("head:%s*(%S+)") or "", small = head:match("small:%s*(%S+)"),
        movement = {}, weapon = {hp = 0, drop_hurt = 0, hit_sound = sound("hit"), drop_sound = sound("drop"), broken_sound = sound("broken")},
        sheets = {}, strengths = {}, frames = {}, token_checksum = 1}
    local first = 0
    for path, w, h, columns, rows in head:gmatch("file%S*%s+(%S+)%s+w:%s*(%d+)%s+h:%s*(%d+)%s+row:%s*(%d+)%s+col:%s*(%d+)") do
        result.sheets[#result.sheets + 1] = {path = path, first_picture = first, cell_width = tonumber(w), cell_height = tonumber(h),
            columns = tonumber(columns), rows = tonumber(rows)}
        first = first + columns * rows
    end
    for key, value in head:gmatch("([%a_]+)%s+(%-?[%d%.]+)") do
        if key:match("_") then result.movement[key] = tonumber(value) end
    end
    for index, name, body in text:gmatch("<frame>%s+(%d+)%s+(%S+)(.-)<frame_end>") do
        local function zeros(...)
            local block = {}
            for _, key in ipairs({...}) do block[key] = 0 end
            return block
        end
        local frame = zeros("picture", "state", "wait", "next", "dvx", "dvy", "dvz", "center_x", "center_y", "mp")
        frame.name, frame.hits = name, zeros("a", "d", "j", "Fa", "Ua", "Da", "Fj", "Uj", "Dj", "ja")
        frame.opoint = zeros("kind", "x", "y", "action", "dvx", "dvy", "oid", "facing")
        frame.bpoint = zeros("x", "y")
        frame.cpoint = zeros("kind", "x", "y", "injury", "cover", "vaction", "aaction", "jaction", "daction", "taction", "throwvx",
            "throwvy", "hurtable", "decrease", "dircontrol")
        frame.wpoint = zeros("kind", "x", "y", "weaponact", "attacking", "cover", "dvx", "dvy", "dvz")
        frame.interactions, frame.bodies = {}, {}
        for _, block in ipairs({"itr", "bdy", "opoint", "bpoint", "cpoint", "wpoint"}) do
            body = body:gsub("%f[%a]" .. block .. ":(.-)" .. block .. "_end:", function(inside)
                local target = frame[block]
                if lists[block] then
                    target = block == "bdy" and zeros("kind", "x", "y", "width", "height") or zeros("kind", "x", "y", "width", "height",
                        "dvx", "dvy", "fall", "arest", "vrest", "respond", "effect", "bdefend", "injury", "zwidth")
                    if block == "itr" then target.catching_actions, target.caught_actions = {0, 0}, {0, 0} end
                    table.insert(frame[lists[block]], target)
                end
                fields(target, inside, "frame " .. index)
                return ""
            end)
        end
        fields(frame, body, "frame " .. index)
        frame.interaction_bounds, frame.body_bounds = bounds(frame.interactions), bounds(frame.bodies)
        result.frames[tonumber(index)] = frame
    end
    return result
end

-- ---- What the program gives the scripts ----------------------------------------------------------------------------
local seed = 1
function harness.seed(value) seed = value end
local function random(range)
    seed = (seed * 16807) % 2147483647
    return range > 0 and seed % range or 0
end
-- The menu's font as a bitmap with every letter a block of six pixels.
local function letters()
    local function number(value) return string.char(value % 256, math.floor(value / 256) % 256, math.floor(value / 65536) % 256, 0) end
    local row = {}
    for column = 0, 255 do row[column + 1] = column % 16 < 6 and "\255\255\255" or "\0\0\0" end
    return "BM" .. number(54 + 768 * 272) .. number(0) .. number(54) .. number(40) .. number(256) .. number(272) .. "\1\0\24\0"
        .. string.rep("\0", 24) .. string.rep(table.concat(row), 272)
end
-- As many original fighters as the real roster shows, so that pages are counted as in the game.
local original, list = {}, {}
for number = 0, 9 do original[number + 1] = {id = number == 9 and 11 or number + 1, name = "Original" .. number + 1} end
original[11] = {id = 9, name = "Original11"}
for _, entry in ipairs(original) do list[#list + 1] = "id: " .. entry.id .. " type: 0 file: stand/" .. entry.name .. ".txt" end
harness.original_count = #original
harness.engine = {
    read_resource = function(path)
        if path == "data/data.txt" then
            return "<object>\n" .. table.concat(list, "\n") .. "\n<object_end>\n<background>\nid: 1 file: stand/field.txt\n<background_end>\n"
        end
        if path == "pe/words0" then return letters() end
        local name = path:match("^stand/(.+)%.txt$")
        assert(name, "the tests have no " .. path)
        return "<bmp_begin>\nname: " .. name .. "\nhead: stand/face.bmp\nsmall: stand/small.bmp\n<bmp_end>\n"
    end,
    read_object_data = function(path)
        local letter, file = path:match("^mods/multiverse%-pack/(%a)/([%w-]+)%.txt$")
        if not letter then return stand_in(path) end
        local folder = ({a = "arc-striker", g = "gamma-titan", w = "web-slinger"})[letter]
        return parse(assert(read(root .. "/mods/multiverse-pack/crafted/" .. folder .. "/data/" .. file .. ".txt"), path))
    end,
    read_background_data = function()
        return {name = "Field", width = 1600, zboundary = {320, 500}, layers = {}, shadow = "stand/shadow.bmp", shadowsize = {37, 9}}
    end,
    read_stage_data = function() return {} end,
    random = random, crt_random = function() return random(32768) end, new_array = function() return {} end,
    read_settings = function() return {} end, write_settings = function() end,
    random_state = function() return {}, 0 end, set_random_state = function() end, reset_random_sequence = function() end,
    build_label = "test",
}

local loaded = {}
local function load_module(name)
    if loaded[name] then return loaded[name] end
    local chain = assert(modules[name], "module not declared: " .. name)
    local exported
    for _, part in ipairs(chain) do
        if part.value then exported = part.value
        else
            local environment = {assert = assert, error = error, ipairs = ipairs, pairs = pairs, next = next, select = select,
                tonumber = tonumber, tostring = tostring, type = type, unpack = unpack or table.unpack, pcall = pcall,
                math = math, string = string, table = table, require = load_module, engine = harness.engine}
            local source = assert(read(part.path), part.path)
            local chunk
            if setfenv then chunk = setfenv(assert(loadstring(source, "@" .. part.path)), environment)
            else chunk = assert(load(source, "@" .. part.path, "t", environment)) end
            local result = chunk()
            exported = part.kind == "extend" and result(exported) or result
        end
    end
    loaded[name] = exported
    return exported
end
harness.require = load_module
return harness

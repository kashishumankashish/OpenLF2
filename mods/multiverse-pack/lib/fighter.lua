-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- Builds a fighter's record from its config: the common moves (walking, punches, falling, holding ...) of a fighter in
-- the player's own game files, shown with the 16 cells (or the 70 of lib/full.lua), and the special moves the config lists.
local block = require("multiverse-pack/lib/block")
local blows = require("multiverse-pack/lib/blows")
local data = require("multiverse-pack/lib/data")
local echo = require("multiverse-pack/lib/echo")
local erratic = require("multiverse-pack/lib/erratic")
local exit = require("multiverse-pack/lib/exit")
local float = require("multiverse-pack/lib/float")
local full = require("multiverse-pack/lib/full")
local haste = require("multiverse-pack/lib/haste")
local lean = require("multiverse-pack/lib/lean")
local lunge = require("multiverse-pack/lib/lunge")
local moves = require("multiverse-pack/lib/moves")
local regen = require("multiverse-pack/lib/regen")
local shift = require("multiverse-pack/lib/shift")
local summon = require("multiverse-pack/lib/summon")
local tactics = require("multiverse-pack/lib/tactics")
local transform = require("multiverse-pack/lib/transform")
local world = require("multiverse-pack/lib/world")
local fighter = {}

local combo_fields = {"Fa", "Ua", "Da", "Fj", "Uj", "Dj", "ja"}
local is_combo = {}
for _, field in ipairs(combo_fields) do is_combo[field] = true end
-- The frames a special move can start from: standing, walking, guarding.
local special_frames = {0, 1, 2, 3, 5, 6, 7, 8, 110, 111}
local run_attack_frame = 85 -- where the game goes for Attack while running
local first_blow, last_blow = 60, 79 -- the common combo on the ground
local standing_states = {[0] = true, true, true, true} -- standing, walking, running, attacking

-- Moves a common frame, made for 79 x 79 cells, into this size.
-- longer: how far his blows reach, 1.3 is a third more; girth: how wide he himself is to hit
local function resize(frame, center, scale, power, longer, girth)
    local from_x, from_y = frame.center_x, frame.center_y
    local function place(point)
        local copy = data.copy(point)
        copy.x = data.round((point.x - from_x) * scale) + center[1]
        copy.y = data.round((point.y - from_y) * scale) + center[2]
        return copy
    end
    local function areas(list)
        local copies = {}
        for index, area in ipairs(list) do
            copies[index] = place(area)
            copies[index].width, copies[index].height = data.round(area.width * scale), data.round(area.height * scale)
        end
        return copies, data.bounds(copies)
    end
    frame.bodies, frame.body_bounds = areas(frame.bodies)
    if girth ~= 1 then
        for _, area in ipairs(frame.bodies) do
            local more = data.round(area.width * (girth - 1) / 2)
            area.x, area.width = area.x - more, area.width + more * 2
        end
        frame.body_bounds = data.bounds(frame.bodies)
    end
    frame.interactions = areas(frame.interactions)
    for _, attack in ipairs(frame.interactions) do
        if attack.kind == 0 then attack.injury = data.round(attack.injury * power)
            attack.width = data.round(attack.width * longer) end
    end
    frame.interaction_bounds = data.bounds(frame.interactions)
    for _, field in ipairs({"bpoint", "cpoint", "wpoint"}) do
        local point = frame[field]
        if point.x ~= 0 or point.y ~= 0 then frame[field] = place(point) end
    end
    frame.center_x, frame.center_y = center[1], center[2]
end

local function common_frame(index, original, layout, center, scale, power, longer, girth)
    local frame = data.copy(original)
    frame.picture = layout.common[index] or 0
    frame.hits = data.copy(original.hits)
    for _, field in ipairs(combo_fields) do frame.hits[field] = 0 end
    for _, field in ipairs({"a", "d", "j"}) do
        if math.abs(frame.hits[field]) >= data.first_own_frame then frame.hits[field] = 0 end
    end
    if math.abs(frame.next) >= data.first_own_frame and math.abs(frame.next) < 400 then frame.next = 999 end
    if frame.opoint.kind ~= 0 then
        frame.opoint = data.copy(frame.opoint)
        frame.opoint.kind = 0
    end
    resize(frame, center, scale, power, longer, girth)
    return frame
end

-- config.speed names -> the game's names
local speed_names = {walk = "walking_speed", walk_z = "walking_speedz", run = "running_speed", run_z = "running_speedz",
    jump = "jump_height", jump_far = "jump_distance", jump_z = "jump_distancez", dash = "dash_height",
    dash_far = "dash_distance", dash_z = "dash_distancez", roll = "rowing_height", roll_far = "rowing_distance"}
local upward = {jump = true, dash = true, roll = true}

-- What the move builders use.
local kit_methods = {}

-- Adds frames for a move. Besides the fields of data.frame: `cell` (name in lib/lean.lua or lib/full.lua), `invisible` (no picture
-- and nothing can hit him), `unseen` (no picture), `untouched` (nothing can hit him).
function kit_methods:frames(list)
    local prepared = {}
    for index, fields in ipairs(list) do
        local frame = data.copy(fields)
        frame.cell, frame.invisible, frame.unseen, frame.untouched = nil, nil, nil, nil
        frame.state = fields.state or 3
        frame.center = self.center
        if fields.invisible then frame.picture = -1
        else
            frame.picture = fields.unseen and -1 or self.layout.cell(fields.cell)
            frame.body = not fields.untouched and (fields.body or {-17 * self.scale * self.girth, -63 * self.scale, 34 * self.scale * self.girth, 62 * self.scale}) or nil
        end
        prepared[index] = frame
    end
    local first = self.next_frame
    local frames
    frames, self.next_frame = data.sequence(first, prepared, 999)
    assert(self.next_frame < data.removed_frame, self.name .. ": too many moves, no frames left")
    for index, frame in pairs(frames) do
        self.own[index] = frame
        self.move_frames[index] = self.move_id
    end
    return first
end

-- Registers something the move makes appear; .id is its number for world.spawn.
function kit_methods:object(name, object_data)
    object_data.id = self.registry.add_object(self.name .. "-" .. self.move_id .. "-" .. name, object_data)
    return object_data
end

-- Something that runs every frame, whatever he does.
function kit_methods:tick(tick) self.ticks[#self.ticks + 1] = tick end

function kit_methods:form_id(form) return self.registry.form_id(self.owner, form) end

-- Remembers what a fighter has put into the match, at most `limit` of each kind; `drop` clears the oldest.
local function keep(match, memory, id, value, limit, drop)
    local list = {}
    for _, other in ipairs(memory[id] or {}) do
        if world.alive(match, other) then list[#list + 1] = other end
    end
    if value then list[#list + 1] = value end
    while #list > limit do drop(table.remove(list, 1)) end
    memory[id] = list
end

-- config: a fighter's config, or one of its forms. `sheet`: name of its picture in assets/.
function fighter.build(registry, common, config, options)
    local size = assert(lean.sizes[config.size or "standard"],
        options.name .. ': size is "small", "standard", "large" or "giant"')
    assert(config.sheet == nil or config.sheet == "full", options.name .. ': sheet is "full" or left out')
    local layout = config.sheet == "full" and full.layout(config.cells, options.name, config.idle) or lean
    local center = {math.floor(size.cell / 2), size.cell}
    local kit = {registry = registry, layout = layout, name = options.name, owner = options.owner, sheet = options.sheet, cell = size.cell, scale = size.scale, girth = config.girth or 1,
        lift = size.scale * lean.lift, plans = {}, center = center, own = {}, move_frames = {}, move_id = "form", next_frame = data.first_own_frame, keep = keep}
    -- Copied, since modules of the game have no metatables.
    for name, method in pairs(kit_methods) do kit[name] = method end

    local result = data.copy(common)
    local art = config.art or options.owner -- a helper may look like another fighter
    result.name, result.head = options.title, data.asset(art .. "-face", "bmp")
    result.small = data.asset(art .. "-small", "bmp")
    result.sheets = {data.sheet({file = options.sheet, w = size.cell, h = size.cell, columns = layout.columns,
        rows = layout.rows})}
    result.max_hp, result.guard_limit = options.max_hp, config.guard
    result.movement = data.copy(common.movement)
    for name, value in pairs(config.speed or {}) do
        local field = assert(speed_names[name], options.name .. ": there is no speed called " .. tostring(name))
        result.movement[field] = upward[name] and -math.abs(value) or value
    end

    local ticks = {summon.ally_tick, haste.tick(config.haste or 1)}
    kit.ticks = ticks
    if config.erratic then ticks[#ticks + 1] = erratic.tick(config.erratic) end
    if config.block then ticks[#ticks + 1] = block.tick(config.block) end
    if options.regen then ticks[#ticks + 1] = regen.tick(options.regen) end
    local form, lasting, tired -- lasting: a form of lib/shift.lua, which has a way in but does not end by itself
    if options.is_form and config.lasting then lasting = {intro = shift.arrive(kit, config)}
    elseif options.is_form then
        form = transform.setup_form(kit, config)
        ticks[#ticks + 1] = form.tick
    end

    if config.tired then tired = shift.tired(kit, config.tired) end
    local charge
    if config.run_attack then
        local settings = data.copy(config.run_attack)
        settings.id = "charge"
        kit.move_id = settings.id
        charge = assert(moves[settings.kind], options.name .. ": there is no kind of move called " .. tostring(settings.kind))(kit, settings)
    end

    local starts, cancels, ends = {}, {}, {}
    for number, move in ipairs(config.moves or {}) do
        local label = options.name .. ", move " .. number
        assert(is_combo[move.keys], label .. ": keys is one of Fa, Ua, Da, Fj, Uj, Dj, ja")
        assert(not starts[move.keys], label .. ": " .. move.keys .. " is used twice")
        local build = assert(moves[move.kind], label .. ": there is no kind of move called " .. tostring(move.kind))
        local settings = data.copy(move)
        settings.id, settings.name = "move" .. number, move.name or move.kind
        kit.move_id = settings.id
        local from = kit.next_frame
        starts[move.keys] = build(kit, settings)
        if move.cancel then cancels[move.keys] = starts[move.keys] end
        if move.cancel or move.kind == "finale" then ends[#ends + 1] = {from, kit.next_frame - 1} end
        -- When the computer uses it.
        kit.plans[#kit.plans + 1] = tactics.plan(move, settings.id)
    end
    if form and not starts.ja then starts.ja = form.leave end
    if config.encore then ticks[#ticks + 1] = echo.encore(kit, config.encore) end
    if config.exit then ticks[#ticks + 1] = exit.tick(kit, config.exit, options.sheet) end

    result.frames = {}
    for index, frame in pairs(common.frames) do
        if index < data.first_own_frame then
            result.frames[index] = common_frame(index, frame, layout, center, size.scale, config.power or 1,
                config.melee_reach or 1, config.girth or 1)
        end
    end
    if config.blows then blows.frames(result.frames, config.blows) end
    if config.lunge then lunge.frames(result.frames, config.lunge) end
    if config.float then float.frames(result.frames, config.float, layout.cells.run) end
    for index, frame in pairs(kit.own) do result.frames[index] = frame end
    if charge then
        result.frames[run_attack_frame] = data.copy(kit.own[charge])
        kit.move_frames[run_attack_frame] = "charge"
    end
    result.frames[data.removed_frame] = data.frame({state = 9998, next = data.removed_frame, picture = -1})
    for _, index in ipairs(special_frames) do
        local frame = result.frames[index]
        if frame then
            for field, target in pairs(starts) do frame.hits[field] = target end
        end
    end
    for field, target in pairs(cancels) do
        local function allow(frame) if frame then frame.hits[field] = target end end
        for index = first_blow, last_blow do allow(result.frames[index]) end
        for index in pairs(kit.own) do
            local open = kit.move_frames[index] ~= "form"
            for _, range in ipairs(ends) do open = open and (index < range[1] or index > range[2]) end
            if open then allow(result.frames[index]) end
        end
    end
    if config.brace then -- his own attacks go through light blows, but not the ones that end a form
        for index in pairs(kit.own) do
            local frame, open = result.frames[index], kit.move_frames[index] ~= "form"
            for _, range in ipairs(ends) do open = open and (index < range[1] or index > range[2]) end
            if open and not frame.resist then frame.resist = config.brace end
        end
    end
    if config.steady then
        for index, frame in pairs(result.frames) do
            if standing_states[frame.state] then frame.resist = 100 end
        end
    end
    result.pack = {ticks = ticks, plans = kit.plans, scale = size.scale, move_frames = kit.move_frames, form = options.is_form and config or nil,
        intro = form and form.intro or lasting and lasting.intro, aura = form and form.aura, tired = tired, worn = kit.worn,
        voice = config.voice}
    result.token_checksum = common.token_checksum + data.checksum(config)
    return result
end

return fighter

-- SPDX-License-Identifier: MIT
-- Copyright (c) 2026 OpenLF2 contributors

-- The roster. Every file in fighters/ is a fighter: its config names a size, speeds and moves, and its pictures are
-- assets/<name>.bmp, <name>-face.bmp and <name>-small.bmp (tools/pack_sprites.py --fighter <name> makes all three).
local lean = require("multiverse-pack/lib/lean")
local crafted = require("multiverse-pack/lib/crafted")
local data = require("multiverse-pack/lib/data")
local registry = {}

local first_fighter_id, first_object_id = 64, 400
local folder = "mods/multiverse-pack/"
-- Whose common moves everyone uses, unless a config says otherwise: 11 is Davis.
local base_fighter_id = 11

-- entries: {id, kind (0 fighter, 3 object), path} in the order of the game's object list.
local entries, by_path, forms, configs, names = {}, {}, {}, {}, {}
local loaded, built = {}, {}
local object_count = 0

local function add(id, kind, path)
    assert(not by_path[path], "multiverse-pack: two things are called " .. path)
    local entry = {id = id, kind = kind, path = path}
    entries[#entries + 1], by_path[path] = entry, entry
    return entry
end

for position, name in ipairs(require("multiverse-pack/fighters/index")) do
    local config = require("multiverse-pack/fighters/" .. name)
    assert(type(config) == "table", "multiverse-pack: fighters/" .. name .. ".lua must return a table")
    configs[name], names[#names + 1] = config, name
    add(first_fighter_id + position - 1, 0, folder .. name).fighter = name
end

for _, name in ipairs(crafted.names) do
    local setting = crafted.settings(name)
    add(setting.fighter_id, 0, folder .. name).crafted = name
    for _, object in ipairs(setting.objects) do add(object.id, 3, object.path) end
end

function registry.fighter_id(name)
    local entry = by_path[folder .. tostring(name)]
    return assert(entry and entry.fighter and entry, "multiverse-pack: there is no fighters/" .. tostring(name) .. ".lua").id
end

function registry.add_object(name, object_data)
    local entry = add(first_object_id + object_count, 3, folder .. "objects/" .. name)
    object_count = object_count + 1
    built[entry.path] = object_data
    return entry.id
end

function registry.form_id(owner, form)
    return assert(forms[owner .. "/" .. tostring(form)],
        owner .. ": there is no form called " .. tostring(form)).id
end

function registry.smoke_id() return by_path[folder .. "objects/smoke"].id end

-- Builds every record once. `base_catalog` and `base_data` are the game's own modules.
function registry.build(base_catalog, base_data)
    if loaded.done then return end
    loaded.done = true
    local fighter = require("multiverse-pack/lib/fighter")
    registry.add_object("smoke", require("multiverse-pack/lib/smoke").object())
    for _, name in ipairs(names) do
        for form in pairs(configs[name].forms or {}) do forms[name .. "/" .. form] = false end
    end
    -- Forms first get their numbers, in a fixed order, so that moves can refer to them.
    local form_names = {}
    for key in pairs(forms) do form_names[#form_names + 1] = key end
    table.sort(form_names)
    for _, key in ipairs(form_names) do
        forms[key] = add(first_object_id + object_count, 0, folder .. "forms/" .. key:gsub("/", "-"))
        object_count = object_count + 1
    end
    for _, name in ipairs(names) do
        local config = configs[name]
        local id = config.common_moves_of or base_fighter_id
        local entry = assert(base_catalog.objects().by_id[id], name .. ": there is no fighter " .. id)
        local common = base_data.load(entry.path)
        local options = {name = name, owner = name, sheet = config.art or name, title = config.name or name, max_hp = config.hp,
            regen = config.regen}
        built[folder .. name] = fighter.build(registry, common, config, options)
        for _, key in ipairs(form_names) do
            local owner, form = key:match("^(.-)/(.+)$")
            if owner == name then
                options = data.copy(options)
                options.name, options.sheet, options.is_form = name .. "-" .. form, name .. "-" .. form, true
                built[forms[key].path] = fighter.build(registry, common, config.forms[form], options)
            end
        end
    end
    for _, name in ipairs(crafted.names) do built[folder .. name] = crafted.build(name, base_catalog, base_data) end
end

function registry.entries() return entries end
function registry.data(path) return built[path] end

-- What the character picker shows, by name: everyone whose config does not say playable = false.
function registry.playable()
    local list = {}
    for _, entry in ipairs(entries) do
        if entry.fighter and configs[entry.fighter].playable ~= false then
            list[#list + 1] = {id = entry.id, path = entry.path, name = configs[entry.fighter].name or entry.fighter,
                portrait = data.asset(entry.fighter .. "-face", "bmp"),
                small = data.asset(entry.fighter .. "-small", "bmp")}
        elseif entry.crafted then
            local record = built[entry.path]
            list[#list + 1] = {id = entry.id, path = entry.path, name = record.name, portrait = record.head,
                small = record.small}
        end
    end
    table.sort(list, function(a, b) return a.name < b.name end)
    return list
end

registry.sizes = lean.sizes
return registry

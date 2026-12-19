-- Runs inside PoB's src/ folder: luajit pob.lua <job.json> <out.json>
package.path = "../runtime/lua/?.lua;../runtime/lua/?/init.lua;" .. package.path
-- shortcut: byte-based stand-in for lua-utf8, build the real module if non-English item text matters
package.preload["lua-utf8"] = function()
	local t = setmetatable({}, { __index = string })
	t.next = function(s, i, n)
		i = (i or 0) + (n or 1)
		if i >= 1 and i <= #s + 1 then return i end
	end
	return t
end

local jobPath, outPath = ...
local function slurp(path)
	local f = assert(io.open(path, "rb"))
	local s = f:read("*a")
	f:close()
	return s
end

dofile("HeadlessWrapper.lua")
local json = require("dkjson")
local job = assert(json.decode(slurp(jobPath)))

loadBuildFromXML(job.xml, "build")
assert(build.calcsTab and build.calcsTab.mainOutput, "PoB could not load this build")

local function scalars(output)
	local t = {}
	for k, v in pairs(output) do
		local kind = type(v)
		if type(k) == "string" and (kind == "number" or kind == "string" or kind == "boolean") then t[k] = v end
	end
	return t
end

local itemsTab = build.itemsTab
local out = {
	stats = scalars(build.calcsTab.mainOutput),
	className = build.spec.curClassName,
	ascendancy = build.spec.curAscendClassName,
	level = build.characterLevel,
	skill = build.calcsTab.mainEnv.player.mainSkill.activeEffect.grantedEffect.name,
	mainGroup = build.mainSocketGroup,
	groups = {}, slots = {},
	monsterLife = data.monsterLifeTable,
}
for i, group in ipairs(build.skillsTab.socketGroupList) do
	local gems = {}
	for _, gem in ipairs(group.gemList) do gems[#gems + 1] = gem.nameSpec end
	out.groups[i] = table.concat(gems, " + ")
end
for name, slot in pairs(itemsTab.slots) do
	local item = itemsTab.items[slot.selItemId]
	if item then out.slots[name] = item.name end
end

if job.slot then
	local slot = itemsTab.slots[job.slot]
	if not slot then
		local names = {}
		for name in pairs(out.slots) do names[#names + 1] = name end
		table.sort(names)
		error("unknown slot '" .. job.slot .. "'. Filled slots: " .. table.concat(names, ", "), 0)
	end
	local calc = build.calcsTab:GetMiscCalculator()

	-- PoB's own converter from trade API listings to item text
	local entries = {}
	for _, text in ipairs(job.items or {}) do entries[#entries + 1] = { item_string = text } end
	for _, body in ipairs(job.listings or {}) do
		local requests = new("TradeQueryRequests"):TradeQueryRequests({})
		requests:FetchResultBlock("", function(items, err)
			if err then error(err) end
			for _, item in ipairs(items) do entries[#entries + 1] = item end
		end)
		requests.requestQueue.fetch[1].callback(body)
	end

	-- Compare through the same calculator so both sides see identical conditions
	out.before = scalars(calc({}))
	out.results = {}
	for i, entry in ipairs(entries) do
		local ok, result = pcall(function()
			local item = new("Item"):Item(entry.item_string)
			assert(item.base, "PoB does not recognise this item's base type")
			item:BuildModList()
			assert(itemsTab:IsItemValidForSlot(item, job.slot), "item does not fit " .. job.slot)
			itemsTab:CopyAnointsAndAugments(item, true, true, job.slot)
			item:BuildAndParseRaw()
			local unread = {}
			for _, list in ipairs({ item.implicitModLines, item.explicitModLines }) do
				for _, line in ipairs(list) do
					if line.extra then unread[#unread + 1] = line.line end
				end
			end
			return { name = item.name, unread = unread, stats = scalars(calc({ repSlotName = job.slot, repItem = item })) }
		end)
		if not ok then result = { error = tostring(result) } end
		result.id, result.text = entry.id, entry.item_string
		out.results[i] = result
	end

	if job.weights then
		local query, err
		local generator = new("TradeQueryGenerator"):TradeQueryGenerator({ itemsTab = itemsTab })
		generator.tradeTypeIndex = 1
		generator.requesterCallback = function(_, q, e) query, err = q, e end
		generator:StartQuery(slot, {
			statWeights = job.weights, includeMirrored = true, maxLevel = build.characterLevel,
			jewelType = "Base",
		})
		while generator.calcContext.co do
			local co = generator.calcContext.co
			generator:OnFrame()
			if generator.calcContext.co == co and coroutine.status(co) == "dead" then break end
		end
		out.query, out.queryError = query, err or (not query and "PoB cannot generate a search for this slot") or nil
		-- Best roll of each mod on this item type, to tell good rolls from bad ones
		out.bestRolls = {}
		for _, mod in pairs(generator.modData.Explicit) do
			local range = mod[generator.calcContext.itemCategory]
			if range and mod.tradeMod then out.bestRolls[mod.tradeMod.id] = range.max end
		end
	end
end

local f = assert(io.open(outPath, "wb"))
f:write(json.encode(out))
f:close()

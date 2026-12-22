--[[
	CodeService
	-----------
	Handles the secret-code box.

	Codes live in the "Codes" DataStore so the owner can add new ones through
	Open Cloud without republishing the game:

	    key   "WRAP26"                         (UPPERCASE letters and numbers)
	    value { "itemId": "ShadowBat", "active": true }

	Glow Quests added two optional reward fields. A code can have any mix of
	itemId, questId and glow (at least one):
	    { "glow": 50, "active": true }                         -- +50 Glow
	    { "questId": "MaxClick", "glow": 50, "active": true }  -- unlock a quest chapter + Glow
	    { "itemId": "ShadowBat", "glow": 25, "active": true }  -- item + Glow
	"glow" is a whole number from 1 to 1000. An unknown itemId or questId is
	refused with "coming soon" and the code is NOT marked as used, so the
	player can try again after the update. Nothing is granted unless every
	part of the code is valid.

	If the DataStore has no entry for a code, DEFAULT_CODES below is used.
	A DataStore entry always wins, so setting "active": false in the DataStore
	switches a default code off too.

	Rules:
	  * All checks run on the server; the client only sends the text it typed.
	  * One redemption per player per code (stored in PlayerData.redeemed).
	  * Rate limited per player, and lookups are cached so spam cannot burn
	    through the DataStore request budget.
]]

local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Items = require(ReplicatedStorage.Shared.Items)
local DataService = require(script.Parent.DataService)
local GlowService = require(script.Parent.games.GlowService)
local PetService = require(script.Parent.PetService)
local QuestService = require(script.Parent.games.QuestService)
local RateLimiter = require(script.Parent.RateLimiter)

local CodeService = {}

local CODES_STORE_NAME = "Codes"
local CACHE_SECONDS = 60 -- a new or changed code goes live within about a minute
local ERROR_CACHE_SECONDS = 10
local MAX_CODE_GLOW = 1000

-- Fallback codes, used when the DataStore has no entry for a code
-- (or cannot be reached right now).
type CodeEntry = { itemId: string?, questId: string?, glow: number?, active: boolean }

local DEFAULT_CODES: { [string]: CodeEntry } = {
	WRAP26 = { itemId = "ShadowBat", active = true },
}

type CacheRecord = { entry: CodeEntry | false, expires: number }

local codesStore: DataStore? = nil
local cache: { [string]: CacheRecord } = {}
local inFlight: { [Player]: boolean } = {}

-- 5 tries a minute, at least 2 seconds apart.
local limiter = RateLimiter.new(5, 60, 2)

export type RedeemResult = {
	ok: boolean,
	message: string,
	itemId: string?,
}

-- Cleans what the player typed: uppercase, letters and numbers only.
local function normalize(raw: any): string?
	if type(raw) ~= "string" or #raw > 40 then
		return nil
	end
	local code = (string.gsub(string.upper(raw), "[^A-Z0-9]", ""))
	if #code < 3 or #code > 20 then
		return nil
	end
	return code
end

-- Turns a DataStore value into a CodeEntry (or false if it is broken).
-- It needs at least one reward: itemId, questId or glow.
local function parseEntry(value: any): CodeEntry | false
	if type(value) ~= "table" then
		return false
	end
	local itemId = if type(value.itemId) == "string" then value.itemId else nil
	local questId = if type(value.questId) == "string" then value.questId else nil
	local glow = nil
	if type(value.glow) == "number" and value.glow == value.glow then
		glow = math.clamp(math.floor(value.glow), 0, MAX_CODE_GLOW)
		if glow <= 0 then
			glow = nil
		end
	end
	if not itemId and not questId and not glow then
		return false
	end
	return { itemId = itemId, questId = questId, glow = glow, active = value.active == true }
end

-- Looks a code up. Returns the entry, false if the code does not exist,
-- or nil if we could not check right now.
local function lookup(code: string): CodeEntry | false | nil
	local now = os.clock()
	local cached = cache[code]
	if cached and cached.expires > now then
		return cached.entry
	end

	local fallback: CodeEntry | false = DEFAULT_CODES[code] or false

	if not codesStore then
		return fallback
	end

	-- Don't spend the last of the budget on code checks; player saves matter more.
	local budgetOk, budget = pcall(function()
		return DataStoreService:GetRequestBudgetForRequestType(Enum.DataStoreRequestType.GetAsync)
	end)
	if budgetOk and budget < 2 then
		return if fallback then fallback else nil
	end

	local ok, value = pcall(function()
		return (codesStore :: DataStore):GetAsync(code)
	end)

	local entry: CodeEntry | false
	local ttl = CACHE_SECONDS
	if ok then
		if value == nil then
			entry = fallback
		else
			entry = parseEntry(value)
		end
	else
		warn("[CodeService] Codes lookup failed: " .. tostring(value))
		if not fallback then
			return nil -- unknown right now; let the player retry
		end
		entry = fallback
		ttl = ERROR_CACHE_SECONDS
	end

	cache[code] = { entry = entry, expires = now + ttl }
	return entry
end

local function result(ok: boolean, message: string, itemId: string?): RedeemResult
	return { ok = ok, message = message, itemId = itemId }
end

function CodeService.redeem(player: Player, rawCode: any): RedeemResult
	local allowed, waitSeconds = limiter:check(player.UserId)
	if not allowed then
		return result(false, string.format("Whoa, slow down! Try again in %d seconds.", math.ceil(waitSeconds)))
	end

	local code = normalize(rawCode)
	if not code then
		return result(false, "Codes are 3 to 20 letters or numbers.")
	end

	local data = DataService.get(player)
	if not data then
		return result(false, "Still loading your stuff. Try again in a moment!")
	end

	if DataService.hasRedeemed(player, code) then
		return result(false, "You already used this code!")
	end

	local entry = lookup(code)
	if entry == nil then
		return result(false, "Codes are taking a nap. Try again in a minute!")
	elseif entry == false then
		return result(false, "Hmm, that code doesn't work. Check the end of Blokko's video!")
	elseif not entry.active then
		return result(false, "That code isn't switched on right now.")
	end

	-- Check every part first, so a code never half-works.
	local item = if entry.itemId then Items.byId[entry.itemId] else nil
	if entry.itemId and not item then
		-- The code is real but the item ships in a later update.
		return result(false, "That reward is coming soon. Try again after the next update!")
	end
	if entry.questId and not QuestService.isChapter(entry.questId) then
		-- The code is real but the quest chapter ships in a later update.
		return result(false, "That quest is coming soon. Try again after the next update!")
	end

	DataService.markRedeemed(player, code)
	pcall(function()
		require(script.Parent.CodeBadges).onRedeemed(player, code)
	end)
	local parts = {}

	if item then
		local alreadyOwned = DataService.owns(player, item.id)
		DataService.grantItem(player, item.id)

		-- First pet? Put it on right away so the player sees it.
		if item.kind == "Pet" and data.equipped == nil then
			PetService.equip(player, item.id)
		elseif item.kind == "Held" then
			-- Held items arrive as a Tool in the hotbar.
			pcall(function()
				require(script.Parent.HeldService).give(player, item.id)
			end)
		elseif item.kind == "Wear" then
			-- Worn items go on right away.
			pcall(function()
				require(script.Parent.HeldService).wear(player, item.id, true)
			end)
		end

		if alreadyOwned then
			table.insert(parts, "You already have " .. item.name .. "!")
		else
			table.insert(parts, "You got " .. item.name .. "!")
		end
	end

	if entry.questId then
		local title = QuestService.unlockChapter(player, entry.questId)
		if title then
			table.insert(parts, "New quest: " .. title .. "!")
		end
	end

	if entry.glow then
		local granted = GlowService.grant(player, entry.glow, "Code", true)
		if granted > 0 then
			table.insert(parts, "+" .. granted .. " Glow!")
		end
	end

	DataService.pushProfile(player)
	task.spawn(DataService.save, player)

	local message = if #parts > 0 then table.concat(parts, " ") else "Code used!"
	if not DataService.isPersistent(player) then
		message ..= " (Saving is having trouble, so it may not stay after you leave.)"
	end
	return result(true, message, if item then item.id else nil)
end

function CodeService.init()
	local ok, storeOrError = pcall(function()
		return DataStoreService:GetDataStore(CODES_STORE_NAME)
	end)
	if ok then
		codesStore = storeOrError
	else
		warn("[CodeService] Codes DataStore unavailable; using default codes only: " .. tostring(storeOrError))
	end

	local redeemRemote = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("RedeemCode") :: RemoteFunction
	redeemRemote.OnServerInvoke = function(player: Player, rawCode: any)
		-- One redemption at a time per player.
		if inFlight[player] then
			return result(false, "Hang on, still checking your last code!")
		end
		inFlight[player] = true
		local ok2, outcome = pcall(CodeService.redeem, player, rawCode)
		inFlight[player] = nil
		if ok2 then
			return outcome
		end
		warn("[CodeService] redeem error: " .. tostring(outcome))
		return result(false, "Something went wrong. Try again soon!")
	end

	Players.PlayerRemoving:Connect(function(player)
		limiter:clear(player.UserId)
		inFlight[player] = nil
	end)
end

return CodeService

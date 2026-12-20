--[[
	DataService
	-----------
	Loads and saves each player's progress in the "PlayerData" DataStore.

	What we store (and nothing else; no personal info):
	    key   "player_<UserId>"
	    value {
	        schema     = 2,
	        owned      = { ShadowBat = true, ... },   -- items the player has
	        redeemed   = { WRAP26 = true, ... },      -- codes the player has used
	        equipped   = "ShadowBat" | nil,           -- the pet that follows them
	        -- Glow Quests (schema 2):
	        glow       = 0..100000,                   -- pet Glow (level is worked out, never stored)
	        questsDone = { KaiFingers = true, ... },
	        questStep  = { KaiFingers = 3, ... },     -- see Quests.luau
	        found      = { GrayStar = true, ... },    -- hidden collectibles
	        unlocked   = { MaxClick = true, ... },    -- quest chapters unlocked by codes
	        daily      = { day = <UTC day>, streak = <days claimed> },
	    }

	Migration: schema 1 saves simply have no Glow fields. sanitize() fills
	them with defaults (0 / empty), and the next save writes schema 2.
	Nothing is ever removed.

	Safety rules:
	  * Every DataStore call is wrapped in pcall, with a few retries.
	  * Saves use UpdateAsync and MERGE (owned, redeemed, questsDone, found and
	    unlocked are unions; glow, questStep and daily take the max), so a
	    failed load can never wipe what is already saved.
	  * Star glow is capped per rolling session-hour (Glow.HOURLY_CAP), and
	    the saved value is clamped again on save.
	  * If DataStores are not available (for example in Studio without
	    "Enable Studio Access to API Services"), the game keeps working for
	    the session and tells the player that progress may not save.
]]

local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Glow = require(ReplicatedStorage.Shared.Glow)
local Items = require(ReplicatedStorage.Shared.Items)

local DataService = {}

local STORE_NAME = "PlayerData"
local KEY_PREFIX = "player_"
local SCHEMA = 2
local LOAD_RETRIES = 3
local SAVE_RETRIES = 3
local AUTOSAVE_SECONDS = 120

export type Data = {
	schema: number,
	owned: { [string]: boolean },
	redeemed: { [string]: boolean },
	equipped: string?,
	glow: number,
	questsDone: { [string]: boolean },
	questStep: { [string]: number },
	found: { [string]: boolean },
	unlocked: { [string]: boolean },
	daily: { day: number, streak: number },
}

type Session = {
	data: Data,
	ready: boolean, -- true once loading has finished (successfully or not)
	persistent: boolean, -- true if the load worked, so saves are trustworthy
	dirty: boolean,
	saving: boolean,
	startedAt: number, -- os.clock() when the session began
	baseGlow: number, -- glow right after loading
	fixedGlow: number, -- once-only glow this session (codes, daily, quests, secrets; not hourly-capped)
	glowLog: { { number } }, -- { os.clock(), amount } for play glow in the last hour
}

local sessions: { [Player]: Session } = {}
local loadedCallbacks: { (Player, Data) -> () } = {}
local store: DataStore? = nil

local remotes = ReplicatedStorage:WaitForChild("Remotes")
local profileChanged = remotes:WaitForChild("ProfileChanged") :: RemoteEvent
local getProfile = remotes:WaitForChild("GetProfile") :: RemoteFunction

local function keyFor(player: Player): string
	return KEY_PREFIX .. tostring(player.UserId)
end

local function newData(): Data
	return {
		schema = SCHEMA,
		owned = {},
		redeemed = {},
		equipped = nil,
		glow = 0,
		questsDone = {},
		questStep = {},
		found = {},
		unlocked = {},
		daily = { day = 0, streak = 0 },
	}
end

local MAX_ID_LENGTH = 40

local function isNumber(value: any): boolean
	return type(value) == "number" and value == value and value ~= math.huge and value ~= -math.huge
end

-- Copies { [string] = true } entries from `source` into `target`.
local function copyFlags(source: any, target: { [string]: boolean })
	if type(source) ~= "table" then
		return
	end
	for key, value in source do
		if type(key) == "string" and #key <= MAX_ID_LENGTH and value == true then
			target[key] = true
		end
	end
end

-- Turns whatever came out of the DataStore into a clean Data table.
local function sanitize(raw: any): Data
	local data = newData()
	if type(raw) ~= "table" then
		return data
	end
	if type(raw.owned) == "table" then
		for itemId, value in raw.owned do
			if type(itemId) == "string" and value == true then
				data.owned[itemId] = true
			end
		end
	end
	if type(raw.redeemed) == "table" then
		for code, value in raw.redeemed do
			if type(code) == "string" and value == true then
				data.redeemed[code] = true
			end
		end
	end
	if type(raw.equipped) == "string" then
		data.equipped = raw.equipped
	end

	-- Glow Quests fields (schema 2). Old saves have none of these; the
	-- defaults from newData() stay, which is the whole migration.
	if isNumber(raw.glow) then
		data.glow = math.clamp(math.floor(raw.glow), 0, Glow.MAX_GLOW)
	end
	copyFlags(raw.questsDone, data.questsDone)
	copyFlags(raw.found, data.found)
	copyFlags(raw.unlocked, data.unlocked)
	if type(raw.questStep) == "table" then
		for questId, step in raw.questStep do
			if type(questId) == "string" and #questId <= MAX_ID_LENGTH and isNumber(step) then
				data.questStep[questId] = math.clamp(math.floor(step), 0, 1000)
			end
		end
	end
	if type(raw.daily) == "table" and isNumber(raw.daily.day) and isNumber(raw.daily.streak) then
		data.daily = {
			day = math.max(0, math.floor(raw.daily.day)),
			streak = math.max(0, math.floor(raw.daily.streak)),
		}
	end
	return data
end

-- Calls fn with retries and a growing wait. Returns ok, result.
local function withRetries(attempts: number, label: string, fn: () -> any): (boolean, any)
	local lastError = nil
	for attempt = 1, attempts do
		local ok, result = pcall(fn)
		if ok then
			return true, result
		end
		lastError = result
		warn(string.format("[DataService] %s failed (try %d/%d): %s", label, attempt, attempts, tostring(result)))
		if attempt < attempts then
			task.wait(attempt * 1.5)
		end
	end
	return false, lastError
end

-- What the client is allowed to see.
local function profileFor(player: Player)
	local session = sessions[player]
	if not session then
		return { owned = {}, equipped = nil, ready = false, persistent = false }
	end
	return {
		owned = table.clone(session.data.owned),
		equipped = session.data.equipped,
		ready = session.ready,
		persistent = session.persistent,
	}
end

function DataService.pushProfile(player: Player)
	if player.Parent == Players then
		profileChanged:FireClient(player, profileFor(player))
	end
end

local function loadPlayer(player: Player)
	local session: Session = {
		data = newData(),
		ready = false,
		persistent = false,
		dirty = false,
		saving = false,
		startedAt = os.clock(),
		baseGlow = 0,
		fixedGlow = 0,
		glowLog = {},
	}
	sessions[player] = session

	if store then
		local ok, result = withRetries(LOAD_RETRIES, "load " .. keyFor(player), function()
			return (store :: DataStore):GetAsync(keyFor(player))
		end)
		if ok then
			session.data = sanitize(result)
			session.baseGlow = session.data.glow
			session.persistent = true
		else
			warn("[DataService] Could not load data; this session will merge-save only.")
		end
	end

	-- The player may have left while we were loading.
	if sessions[player] ~= session then
		return
	end

	-- Drop items that no longer exist in the game.
	if session.data.equipped and not session.data.owned[session.data.equipped] then
		session.data.equipped = nil
	end

	session.ready = true
	DataService.pushProfile(player)
	for _, callback in loadedCallbacks do
		task.spawn(callback, player, session.data)
	end
end

-- Saves one player's session. Safe to call often.
function DataService.save(player: Player): boolean
	local session = sessions[player]
	if not session or not store then
		return false
	end
	-- If a save is already running (e.g. right after a redeem), wait for it,
	-- then save again so the newest changes are included.
	local waitUntil = os.clock() + 15
	while session.saving and os.clock() < waitUntil do
		task.wait(0.2)
	end
	if session.saving then
		return false
	end
	session.saving = true
	session.dirty = false

	-- Take a snapshot so the transform function never yields or races.
	local owned = table.clone(session.data.owned)
	local redeemed = table.clone(session.data.redeemed)
	local equipped = session.data.equipped
	local trustEquipped = session.persistent
	local questsDone = table.clone(session.data.questsDone)
	local questStep = table.clone(session.data.questStep)
	local found = table.clone(session.data.found)
	local unlocked = table.clone(session.data.unlocked)
	local daily = table.clone(session.data.daily)
	-- Clamp on save: never more glow than this session could fairly earn.
	local hours = math.floor((os.clock() - session.startedAt) / 3600) + 1
	local allowed = session.baseGlow + session.fixedGlow + Glow.HOURLY_CAP * hours
	local glow = math.clamp(session.data.glow, 0, math.min(allowed, Glow.MAX_GLOW))

	local ok = withRetries(SAVE_RETRIES, "save " .. keyFor(player), function()
		return (store :: DataStore):UpdateAsync(keyFor(player), function(old)
			local merged = sanitize(old)
			for itemId in owned do
				merged.owned[itemId] = true
			end
			for code in redeemed do
				merged.redeemed[code] = true
			end
			-- Only overwrite "equipped" if we actually loaded the old value,
			-- or if the player picked something this session.
			if trustEquipped or equipped ~= nil then
				merged.equipped = equipped
			end
			merged.glow = math.max(merged.glow, glow)
			for questId in questsDone do
				merged.questsDone[questId] = true
			end
			for questId, step in questStep do
				merged.questStep[questId] = math.max(merged.questStep[questId] or 0, step)
			end
			for secretId in found do
				merged.found[secretId] = true
			end
			for questId in unlocked do
				merged.unlocked[questId] = true
			end
			if daily.day > merged.daily.day then
				merged.daily = { day = daily.day, streak = math.max(daily.streak, merged.daily.streak) }
			elseif daily.day == merged.daily.day then
				merged.daily.streak = math.max(daily.streak, merged.daily.streak)
			end
			merged.schema = SCHEMA
			return merged
		end)
	end)

	session.saving = false
	if not ok then
		session.dirty = true -- try again on the next autosave
	end
	return ok
end

-- Returns the player's data once it has finished loading, else nil.
function DataService.get(player: Player): Data?
	local session = sessions[player]
	if session and session.ready then
		return session.data
	end
	return nil
end

-- Waits (up to `timeout` seconds) for the player's data to finish loading.
function DataService.waitFor(player: Player, timeout: number?): Data?
	local deadline = os.clock() + (timeout or 15)
	while os.clock() < deadline and player.Parent == Players do
		local data = DataService.get(player)
		if data then
			return data
		end
		task.wait(0.25)
	end
	return DataService.get(player)
end

-- True if progress for this player is being saved normally.
function DataService.isPersistent(player: Player): boolean
	local session = sessions[player]
	return session ~= nil and session.persistent and store ~= nil
end

function DataService.owns(player: Player, itemId: string): boolean
	local data = DataService.get(player)
	return data ~= nil and data.owned[itemId] == true
end

function DataService.grantItem(player: Player, itemId: string)
	local session = sessions[player]
	if session and Items.isValid(itemId) then
		session.data.owned[itemId] = true
		session.dirty = true
	end
end

function DataService.hasRedeemed(player: Player, code: string): boolean
	local data = DataService.get(player)
	return data ~= nil and data.redeemed[code] == true
end

function DataService.markRedeemed(player: Player, code: string)
	local session = sessions[player]
	if session then
		session.data.redeemed[code] = true
		session.dirty = true
	end
end

function DataService.setEquipped(player: Player, itemId: string?)
	local session = sessions[player]
	if session then
		session.data.equipped = itemId
		session.dirty = true
	end
end

---------------------------------------------------------------------------
-- Glow Quests helpers. Only server code calls these; amounts are always
-- decided on the server.
---------------------------------------------------------------------------

-- Adds Glow and returns how much was really added.
-- Repeatable glow (exempt = false, i.e. Cheer Stars) is capped at
-- Glow.HOURLY_CAP per rolling hour. Fixed, once-only grants (codes, Daily
-- Cheer, quest rewards, hidden collectibles) pass exempt = true.
function DataService.addGlow(player: Player, amount: number, exempt: boolean?): number
	local session = sessions[player]
	if not session or not session.ready or not isNumber(amount) then
		return 0
	end
	amount = math.floor(amount)
	if amount <= 0 then
		return 0
	end
	if exempt then
		session.fixedGlow += amount
	else
		local now = os.clock()
		local kept = {}
		local used = 0
		for _, entry in session.glowLog do
			if now - entry[1] < 3600 then
				table.insert(kept, entry)
				used += entry[2]
			end
		end
		session.glowLog = kept
		local room = Glow.HOURLY_CAP - used
		if room <= 0 then
			return 0
		end
		amount = math.min(amount, room)
		table.insert(kept, { now, amount })
	end
	local before = session.data.glow
	session.data.glow = math.min(before + amount, Glow.MAX_GLOW)
	session.dirty = true
	return session.data.glow - before
end

function DataService.setQuestStep(player: Player, questId: string, step: number)
	local session = sessions[player]
	if session and session.ready then
		session.data.questStep[questId] = step
		session.dirty = true
	end
end

function DataService.markQuestDone(player: Player, questId: string)
	local session = sessions[player]
	if session and session.ready then
		session.data.questsDone[questId] = true
		session.dirty = true
	end
end

function DataService.markFound(player: Player, secretId: string)
	local session = sessions[player]
	if session and session.ready then
		session.data.found[secretId] = true
		session.dirty = true
	end
end

function DataService.unlockQuest(player: Player, questId: string)
	local session = sessions[player]
	if session and session.ready then
		session.data.unlocked[questId] = true
		session.dirty = true
	end
end

function DataService.setDaily(player: Player, day: number, streak: number)
	local session = sessions[player]
	if session and session.ready then
		session.data.daily = { day = day, streak = streak }
		session.dirty = true
	end
end

-- Registers a callback that runs once a player's data has loaded.
function DataService.onLoaded(callback: (Player, Data) -> ())
	table.insert(loadedCallbacks, callback)
end

function DataService.init()
	local ok, result = pcall(function()
		return DataStoreService:GetDataStore(STORE_NAME)
	end)
	if ok then
		store = result
	else
		warn("[DataService] DataStores unavailable; progress will not save this session: " .. tostring(result))
	end

	getProfile.OnServerInvoke = function(player: Player)
		DataService.waitFor(player, 10)
		return profileFor(player)
	end

	Players.PlayerAdded:Connect(loadPlayer)
	for _, player in Players:GetPlayers() do
		task.spawn(loadPlayer, player)
	end

	Players.PlayerRemoving:Connect(function(player)
		local session = sessions[player]
		if session and session.ready then
			DataService.save(player)
		end
		sessions[player] = nil
	end)

	-- Autosave anything that changed.
	task.spawn(function()
		while true do
			task.wait(AUTOSAVE_SECONDS)
			for player, session in sessions do
				if session.ready and session.dirty then
					task.spawn(DataService.save, player)
				end
			end
		end
	end)

	-- Save everyone when the server shuts down.
	game:BindToClose(function()
		local pending = 0
		for player, session in sessions do
			if session.ready then
				pending += 1
				task.spawn(function()
					DataService.save(player)
					pending -= 1
				end)
			end
		end
		local deadline = os.clock() + 25
		while pending > 0 and os.clock() < deadline do
			task.wait(0.2)
		end
	end)
end

return DataService

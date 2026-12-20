--[[
	DataService
	-----------
	Loads and saves each player's progress in the "PlayerData" DataStore.

	What we store (and nothing else; no personal info):
	    key   "player_<UserId>"
	    value {
	        schema   = 1,
	        owned    = { ShadowBat = true, ... },   -- items the player has
	        redeemed = { WRAP26 = true, ... },      -- codes the player has used
	        equipped = "ShadowBat" | nil,           -- the pet that follows them
	    }

	Safety rules:
	  * Every DataStore call is wrapped in pcall, with a few retries.
	  * Saves use UpdateAsync and MERGE (owned and redeemed are unions), so a
	    failed load can never wipe what is already saved.
	  * If DataStores are not available (for example in Studio without
	    "Enable Studio Access to API Services"), the game keeps working for
	    the session and tells the player that progress may not save.
]]

local DataStoreService = game:GetService("DataStoreService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Items = require(ReplicatedStorage.Shared.Items)

local DataService = {}

local STORE_NAME = "PlayerData"
local KEY_PREFIX = "player_"
local SCHEMA = 1
local LOAD_RETRIES = 3
local SAVE_RETRIES = 3
local AUTOSAVE_SECONDS = 120

export type Data = {
	schema: number,
	owned: { [string]: boolean },
	redeemed: { [string]: boolean },
	equipped: string?,
}

type Session = {
	data: Data,
	ready: boolean, -- true once loading has finished (successfully or not)
	persistent: boolean, -- true if the load worked, so saves are trustworthy
	dirty: boolean,
	saving: boolean,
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
	return { schema = SCHEMA, owned = {}, redeemed = {}, equipped = nil }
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
	}
	sessions[player] = session

	if store then
		local ok, result = withRetries(LOAD_RETRIES, "load " .. keyFor(player), function()
			return (store :: DataStore):GetAsync(keyFor(player))
		end)
		if ok then
			session.data = sanitize(result)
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

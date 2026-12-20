--[[
	GlowService
	-----------
	The hub of Glow Quests:
	  * makes the remotes (ReplicatedStorage.Remotes.GlowQuests):
	        GlowRequest   RemoteEvent    client -> server: (kind, id) only, never amounts
	        GlowEvent     RemoteEvent    server -> client: (eventName, payload)
	        GetGlowState  RemoteFunction client -> server: returns the player's state
	  * grants Glow (through DataService.addGlow, which applies the hourly cap),
	    tells the client, and refreshes the pet's look when the level changes,
	  * routes GlowRequest to the handler StarService / QuestService registered.

	Every remote is rate limited with RateLimiter. Bad input is dropped quietly.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Glow = require(ReplicatedStorage.Shared.Glow)
local Quests = require(ReplicatedStorage.Shared.Quests)
local DataService = require(script.Parent.Parent.DataService)
local PetService = require(script.Parent.Parent.PetService)
local RateLimiter = require(script.Parent.Parent.RateLimiter)

local GlowService = {}

local FOLDER_NAME = "GlowQuests"

type Handler = (Player, any) -> ()

local handlers: { [string]: Handler } = {}
local stateProviders: { (Player, { [string]: any }) -> () } = {}
local glowEvent: RemoteEvent? = nil
local started = false

-- Overall flood guard on the request remote (each handler has its own, tighter limit).
local requestLimiter = RateLimiter.new(120, 60, 0.05)
local stateLimiter = RateLimiter.new(12, 60, 1)

-- Registers the handler for one request kind ("star", "item", "secret").
function GlowService.onRequest(kind: string, handler: Handler)
	handlers[kind] = handler
end

-- Lets another service add fields to the state sent to the client.
function GlowService.addStateProvider(provider: (Player, { [string]: any }) -> ())
	table.insert(stateProviders, provider)
end

-- Sends one event to one player's client.
function GlowService.fire(player: Player, eventName: string, payload: any?)
	if glowEvent and player.Parent == Players then
		glowEvent:FireClient(player, eventName, payload)
	end
end

-- What the client is allowed to see about its own Glow Quests progress.
function GlowService.stateFor(player: Player): { [string]: any }
	local data = DataService.get(player)
	if not data then
		return { ready = false }
	end
	local today = Glow.dayNumber(os.time())
	local quests = {}
	for _, quest in Quests.list do
		quests[quest.id] = {
			step = data.questStep[quest.id] or 0,
			done = data.questsDone[quest.id] == true,
			unlocked = not quest.chapter or data.unlocked[quest.id] == true,
		}
	end
	local state: { [string]: any } = {
		ready = true,
		glow = data.glow,
		quests = quests,
		found = table.clone(data.found),
		daily = {
			streak = data.daily.streak,
			ready = data.daily.day < today,
		},
	}
	for _, provider in stateProviders do
		local ok, err = pcall(provider, player, state)
		if not ok then
			warn("[GlowService] state provider error: " .. tostring(err))
		end
	end
	return state
end

function GlowService.push(player: Player)
	GlowService.fire(player, "state", GlowService.stateFor(player))
end

--[[
	Gives Glow. `reason` is shown to the player ("Cheer Star", "Quest"...).
	exempt = true only for fixed once-only grants (codes, Daily Cheer).
	Returns how much was really given (0 if the hourly cap is reached).
]]
function GlowService.grant(player: Player, amount: number, reason: string, exempt: boolean?): number
	local data = DataService.get(player)
	if not data then
		return 0
	end
	local levelBefore = Glow.levelFor(data.glow)
	local granted = DataService.addGlow(player, amount, exempt)
	if granted > 0 then
		GlowService.fire(player, "gain", { amount = granted, reason = reason })
		local levelAfter = Glow.levelFor(data.glow)
		if levelAfter ~= levelBefore then
			PetService.refreshGlow(player)
			GlowService.fire(player, "levelUp", { level = levelAfter, name = Glow.info(levelAfter).name })
		end
	elseif not exempt then
		GlowService.fire(player, "capped")
	end
	return granted
end

-- Distance from the player's HumanoidRootPart to `position`, or nil if no body.
function GlowService.distanceTo(player: Player, position: Vector3): number?
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not root or not root:IsA("BasePart") or not humanoid or humanoid.Health <= 0 then
		return nil
	end
	return (root.Position - position).Magnitude
end

function GlowService.init()
	if started then
		return
	end
	started = true

	local remotes = ReplicatedStorage:WaitForChild("Remotes")
	local folder = remotes:FindFirstChild(FOLDER_NAME)
	if not folder then
		folder = Instance.new("Folder")
		folder.Name = FOLDER_NAME
		folder.Parent = remotes
	end

	local request = Instance.new("RemoteEvent")
	request.Name = "GlowRequest"
	local event = Instance.new("RemoteEvent")
	event.Name = "GlowEvent"
	local getState = Instance.new("RemoteFunction")
	getState.Name = "GetGlowState"

	request.OnServerEvent:Connect(function(player: Player, kind: any, id: any)
		if not requestLimiter:check(player.UserId) then
			return
		end
		if type(kind) ~= "string" or #kind > 16 then
			return
		end
		local handler = handlers[kind]
		if not handler or not DataService.get(player) then
			return
		end
		local ok, err = pcall(handler, player, id)
		if not ok then
			warn("[GlowService] " .. kind .. " handler error: " .. tostring(err))
		end
	end)

	getState.OnServerInvoke = function(player: Player)
		if not stateLimiter:check(player.UserId) then
			return nil
		end
		DataService.waitFor(player, 10)
		return GlowService.stateFor(player)
	end

	glowEvent = event
	request.Parent = folder
	event.Parent = folder
	getState.Parent = folder

	-- Send the state as soon as a player's data is loaded.
	DataService.onLoaded(function(player: Player)
		GlowService.push(player)
	end)

	Players.PlayerRemoving:Connect(function(player)
		requestLimiter:clear(player.UserId)
		stateLimiter:clear(player.UserId)
	end)
end

return GlowService

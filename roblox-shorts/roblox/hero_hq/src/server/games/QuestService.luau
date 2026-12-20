--[[
	QuestService
	------------
	Glow Quests from the NPCs, Blokko's Daily Cheer, and the hidden collectibles.

	Talking: hooks into the NPCs' existing Talk prompts (NPCs.setTalkHandler).
	  * Blokko gives the Daily Cheer (+25 Glow) once per UTC day (server clock
	    only). The streak counts the days you came; a missed day PAUSES it,
	    it never goes back to zero.
	  * Kai, Gloom and Max Shine start, remind and finish their quests.

	Pickups: the client only says "I reached KaiFingers item 3" or "I found
	GrayStar". The server checks:
	  * the quest is started, unlocked and not done,
	  * steps go in order (item 3 only after item 2),
	  * the item is in range of the player's HumanoidRootPart,
	  * at least 2 seconds since this quest's last step,
	  * a hidden collectible is only ever counted once.

	Rewards are always shown up front on the quest card. No random rewards.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Glow = require(ReplicatedStorage.Shared.Glow)
local Quests = require(ReplicatedStorage.Shared.Quests)
local QuestSpots = require(ReplicatedStorage.Shared.QuestSpots)
local DataService = require(script.Parent.Parent.DataService)
local NPCs = require(script.Parent.Parent.NPCs)
local RateLimiter = require(script.Parent.Parent.RateLimiter)
local GlowService = require(script.Parent.GlowService)

local QuestService = {}

local ITEM_RANGE = 10
local TALK_RANGE = 16
local MIN_STEP_GAP = 2

-- lastStep[player][questId] = os.clock() of the last step.
local lastStep: { [Player]: { [string]: number } } = {}
local talkLimiter = RateLimiter.new(20, 60, 0.8)
local itemLimiter = RateLimiter.new(20, 60, 0.3)
local secretLimiter = RateLimiter.new(10, 60, 0.5)

local function stepGapOk(player: Player, questId: string): boolean
	local steps = lastStep[player]
	if not steps then
		steps = {}
		lastStep[player] = steps
	end
	local now = os.clock()
	if steps[questId] and now - steps[questId] < MIN_STEP_GAP then
		return false
	end
	steps[questId] = now
	return true
end

local function isAvailable(data: DataService.Data, quest: Quests.Quest): boolean
	return not quest.chapter or data.unlocked[quest.id] == true
end

local function npcRootPosition(npcId: string): Vector3?
	local folder = workspace:FindFirstChild("HeroNPCs")
	if not folder then
		return nil
	end
	for _, model in folder:GetChildren() do
		if model:IsA("Model") and model:GetAttribute("NpcId") == npcId then
			local root = model:FindFirstChild("HumanoidRootPart")
			if root and root:IsA("BasePart") then
				return root.Position
			end
		end
	end
	return nil
end

---------------------------------------------------------------------------
-- Daily Cheer (Blokko)
---------------------------------------------------------------------------

local function dailyCheer(player: Player, data: DataService.Data): string?
	local today = Glow.dayNumber(os.time())
	if data.daily.day >= today then
		return nil -- already claimed today; Blokko says his normal lines
	end
	local streak = data.daily.streak + 1 -- pauses on missed days, never resets
	DataService.setDaily(player, today, streak)
	GlowService.grant(player, Glow.REWARD.daily, "Daily Cheer", true)
	GlowService.fire(player, "card", {
		npc = "Blokko",
		title = "Daily Cheer!",
		text = string.format("Day %d! Thanks for coming back to Brightville!", streak),
		reward = Glow.REWARD.daily,
	})
	GlowService.push(player)
	return string.format("Daily Cheer! Day %d! Here's +%d Glow for your pet!", streak, Glow.REWARD.daily)
end

---------------------------------------------------------------------------
-- Quest talk (Kai, Gloom, Max Shine)
---------------------------------------------------------------------------

local function questTalk(player: Player, data: DataService.Data, npcId: string): string?
	-- 1) Finish one that is ready to hand in; 2) remind about one in progress;
	-- 3) start the next available one.
	local inProgress: Quests.Quest? = nil
	local nextNew: Quests.Quest? = nil
	for _, quest in Quests.forNpc(npcId) do
		if not data.questsDone[quest.id] and isAvailable(data, quest) then
			local step = data.questStep[quest.id] or 0
			if step >= quest.count + 1 then
				if not stepGapOk(player, quest.id) then
					return nil
				end
				DataService.markQuestDone(player, quest.id)
				GlowService.grant(player, quest.reward, "Quest", true)
				GlowService.fire(player, "card", {
					npc = quest.npcName,
					title = quest.title .. " - done!",
					text = quest.done,
					reward = quest.reward,
					questId = quest.id,
					finished = true,
				})
				GlowService.push(player)
				task.spawn(DataService.save, player)
				return quest.done
			elseif step >= 1 then
				inProgress = inProgress or quest
			else
				nextNew = nextNew or quest
			end
		end
	end

	if inProgress then
		local step = data.questStep[inProgress.id] or 1
		GlowService.fire(player, "card", {
			npc = inProgress.npcName,
			title = inProgress.title,
			text = string.format("%s (%d / %d)", inProgress.reminder, step - 1, inProgress.count),
			reward = inProgress.reward,
			questId = inProgress.id,
		})
		return inProgress.reminder
	end

	if nextNew then
		if not stepGapOk(player, nextNew.id) then
			return nil
		end
		DataService.setQuestStep(player, nextNew.id, 1)
		GlowService.fire(player, "card", {
			npc = nextNew.npcName,
			title = "New quest: " .. nextNew.title,
			text = nextNew.intro,
			reward = nextNew.reward,
			questId = nextNew.id,
		})
		GlowService.push(player)
		return nextNew.intro
	end
	return nil
end

local function onTalk(player: Player, npcId: string): string?
	if not talkLimiter:check(player.UserId) then
		return nil
	end
	local data = DataService.get(player)
	if not data then
		return nil
	end
	local npcPos = npcRootPosition(npcId)
	local distance = npcPos and GlowService.distanceTo(player, npcPos)
	if not distance or distance > TALK_RANGE then
		return nil
	end
	if npcId == Quests.DAILY_NPC then
		return dailyCheer(player, data)
	end
	return questTalk(player, data, npcId)
end

---------------------------------------------------------------------------
-- Quest pickups: id is "<questId>:<index>"
---------------------------------------------------------------------------

local function onItem(player: Player, id: any)
	if type(id) ~= "string" or #id > 48 then
		return
	end
	if not itemLimiter:check(player.UserId) then
		return
	end
	local questId, indexText = string.match(id, "^(%w+):(%d+)$")
	local quest = questId and Quests.byId[questId]
	local spots = questId and QuestSpots.items[questId]
	local index = tonumber(indexText)
	if not quest or not spots or not index then
		return
	end
	local data = DataService.get(player)
	if not data or data.questsDone[quest.id] or not isAvailable(data, quest) then
		return
	end

	-- In order: with step = 1 + found, the next item to find is number `step`.
	local step = data.questStep[quest.id] or 0
	if step < 1 or step > quest.count or index ~= step then
		GlowService.push(player) -- resync the client
		return
	end
	local position = spots[index]
	if not position then
		return
	end
	local range = if quest.visit then QuestSpots.VISIT_RADIUS + 3 else ITEM_RANGE
	local distance = GlowService.distanceTo(player, position)
	if not distance or distance > range then
		GlowService.fire(player, "itemSync", { key = id })
		return
	end
	if not stepGapOk(player, quest.id) then
		GlowService.fire(player, "itemSync", { key = id })
		return
	end

	local newStep = step + 1
	DataService.setQuestStep(player, quest.id, newStep)
	local foundAll = newStep >= quest.count + 1
	GlowService.fire(player, "item", {
		key = id,
		questId = quest.id,
		found = newStep - 1,
		count = quest.count,
		text = if foundAll then quest.ready else nil,
	})
	if quest.item == "ScreenSpot" then
		GlowService.fire(player, "flicker") -- the giant-screen easter egg
	end
	GlowService.push(player)
end

---------------------------------------------------------------------------
-- Hidden collectibles
---------------------------------------------------------------------------

local function onSecret(player: Player, id: any)
	if type(id) ~= "string" or #id > 40 then
		return
	end
	if not secretLimiter:check(player.UserId) then
		return
	end
	local secret = QuestSpots.secrets[id]
	local data = DataService.get(player)
	if not secret or not data or data.found[id] then
		return
	end
	local distance = GlowService.distanceTo(player, secret.position)
	if not distance or distance > ITEM_RANGE then
		return
	end
	DataService.markFound(player, id)
	GlowService.grant(player, Glow.REWARD.secret, "Secret found", true)
	GlowService.fire(player, "secret", { id = id, name = secret.name, reward = Glow.REWARD.secret })
	GlowService.push(player)
	task.spawn(DataService.save, player)
end

---------------------------------------------------------------------------
-- Codes
---------------------------------------------------------------------------

-- True if `questId` is a quest chapter a code can unlock.
function QuestService.isChapter(questId: string): boolean
	local quest = Quests.byId[questId]
	return quest ~= nil and quest.chapter == true
end

-- Unlocks a chapter for the player. Returns the quest title, or nil.
function QuestService.unlockChapter(player: Player, questId: string): string?
	local quest = Quests.byId[questId]
	if not quest or not quest.chapter then
		return nil
	end
	DataService.unlockQuest(player, questId)
	GlowService.push(player)
	return quest.title
end

function QuestService.init()
	NPCs.setTalkHandler(onTalk)
	GlowService.onRequest("item", onItem)
	GlowService.onRequest("secret", onSecret)

	Players.PlayerRemoving:Connect(function(player)
		lastStep[player] = nil
		talkLimiter:clear(player.UserId)
		itemLimiter:clear(player.UserId)
		secretLimiter:clear(player.UserId)
	end)
end

return QuestService

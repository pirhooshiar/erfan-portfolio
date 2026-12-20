--[[
	Quests
	------
	Every Glow Quest. Shared, so the HUD tracker can show the same text and
	reward the server uses. Positions live in QuestSpots.luau.

	How a quest's progress is stored (PlayerData.questStep[questId]):
	    0 / missing   not started
	    1             accepted (talked to the NPC)
	    1 + k         k of `count` items found
	    count + 1     all found; go back to the NPC
	and PlayerData.questsDone[questId] = true once handed in.

	`chapter = true` quests are hidden until a code unlocks them
	(PlayerData.unlocked[questId]). A new episode's chapter is mostly data:
	add an entry here plus its spots in QuestSpots.items, publish, then add
	a code with "questId" through Open Cloud (see README).

	Kid-safety: every line is friendly. NPCs never boo or tease the player.
]]

export type Quest = {
	id: string,
	npc: string, -- NpcId in NPCs.luau: "Blokko", "MaxShine", "Gloom" or "Kai"
	npcName: string,
	title: string,
	item: "FoamFinger" | "Bolt" | "ScreenSpot" | "ClickButton",
	itemName: string,
	count: number,
	visit: boolean?, -- true: walk to the spot instead of picking something up
	chapter: boolean?,
	reward: number, -- Glow, shown up front on the quest card
	intro: string, -- said when the quest starts
	reminder: string, -- said if you talk to them mid-quest
	ready: string, -- shown when everything is found ("go back to ...")
	done: string, -- said when you hand it in
}

local Glow = require(script.Parent.Glow)

local Quests = {}

Quests.list = {
	{
		id = "KaiFingers",
		npc = "Kai",
		npcName = "Kai",
		title = "Foam Finger Hunt",
		item = "FoamFinger",
		itemName = "foam fingers",
		count = 5,
		reward = Glow.REWARD.quest,
		intro = "Max's fans dropped their foam fingers by the stadium. Can you find 5?",
		reminder = "Keep looking! Follow the gold ! marker.",
		ready = "You found all 5! Bring them back to Kai in the gym.",
		done = "WOOO! All 5! You're the best helper in Brightville!",
	},
	{
		id = "GloomBolts",
		npc = "Gloom",
		npcName = "Gloom",
		title = "Loose Bolts",
		item = "Bolt",
		itemName = "loose bolts",
		count = 3,
		reward = Glow.REWARD.quest,
		intro = "The Ferris wheel lost 3 bolts. Could you find them? ...If it's not too much trouble.",
		reminder = "The bolts are by the Ferris wheel. Take your time.",
		ready = "That's all 3 bolts! Take them back to Gloom.",
		done = "You found them all. ...Nobody ever helps me. Thank you. Really.",
	},
	{
		id = "MaxScreen",
		npc = "MaxShine",
		npcName = "Max Shine",
		title = "Polish My Star",
		item = "ScreenSpot",
		itemName = "look at the giant screen",
		count = 1,
		visit = true,
		reward = Glow.REWARD.quest,
		intro = "Go stand in front of the giant screen and check my star looks shiny. Then come back!",
		reminder = "The giant screen is by the stadium. Stand in the gold ring!",
		ready = "Did the screen just flicker? Weird... Go tell Max Shine!",
		done = "Shiny? Perfect! ...Wait, a gray flicker? Nah. Probably nothing. Thanks, hero!",
	},
	{
		-- Example episode chapter. Hidden until a code with "questId": "MaxClick".
		id = "MaxClick",
		npc = "MaxShine",
		npcName = "Max Shine",
		title = "The Click",
		item = "ClickButton",
		itemName = "click-buttons",
		count = 3,
		chapter = true,
		reward = Glow.REWARD.quest,
		intro = "Shh! I hid 3 click-buttons around town. Can you find them all?",
		reminder = "The click-buttons are hidden around town. Follow the gold ! marker.",
		ready = "Click, click, click! Go show Max Shine.",
		done = "You found every click! ...Don't tell anyone about the glove, okay?",
	},
} :: { Quest }

Quests.byId = {} :: { [string]: Quest }
for _, quest in Quests.list do
	Quests.byId[quest.id] = quest
end

-- The quests an NPC gives, in the order they are offered.
function Quests.forNpc(npcId: string): { Quest }
	local out = {}
	for _, quest in Quests.list do
		if quest.npc == npcId then
			table.insert(out, quest)
		end
	end
	return out
end

-- Daily Cheer text (Blokko).
Quests.DAILY_NPC = "Blokko"

return Quests

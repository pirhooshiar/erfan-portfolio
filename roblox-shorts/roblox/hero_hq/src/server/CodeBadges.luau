--!strict
--[[
	CodeBadges: a Roblox badge for each video code.

	Badges show on the player's Roblox profile, so kids can show which Blokko
	codes they found. They are free to make (made in Creator Hub, game ->
	Engagement -> Badges) and cost the player nothing.

	  * BADGES maps a code to its badge id. 0 = no badge yet (skipped).
	  * A badge is awarded when the code is redeemed, and again on join for
	    codes the player used before the badge existed.
	  * Every Roblox call is in pcall; a badge failure never breaks a code.
]]

local BadgeService = game:GetService("BadgeService")
local Players = game:GetService("Players")

local DataService = require(script.Parent.DataService)

local CodeBadges = {}

local BADGES: { [string]: number } = {
	WRAP26 = 0,
	GOGLOOM = 0,
	COATBOY = 0,
}

local function award(player: Player, code: string)
	local id = BADGES[code]
	if not id or id == 0 then
		return
	end
	task.spawn(function()
		local okHas, has = pcall(BadgeService.UserHasBadgeAsync, BadgeService, player.UserId, id)
		if okHas and has then
			return
		end
		if player.Parent ~= Players then
			return
		end
		local ok, err = pcall(BadgeService.AwardBadge, BadgeService, player.UserId, id)
		if not ok then
			warn("[CodeBadges] " .. code .. ": " .. tostring(err))
		end
	end)
end

function CodeBadges.onRedeemed(player: Player, code: string)
	award(player, code)
end

function CodeBadges.init()
	DataService.onLoaded(function(player: Player, data)
		for code in data.redeemed do
			award(player, code)
		end
	end)
end

return CodeBadges

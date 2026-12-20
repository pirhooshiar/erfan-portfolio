--[[
	Glow
	----
	Shared rules for Pet Glow (used by the server services and the client HUD).

	The level is always worked out from the player's `glow` number. It is never
	stored, so changing the table below re-levels everyone safely.

	Reward amounts live here so the HUD can show them up front ("+30 Glow"),
	but only the server ever decides what a player gets.
]]

export type LevelInfo = {
	level: number,
	need: number,
	name: string,
}

local Glow = {}

Glow.LEVELS = {
	{ level = 1, need = 0, name = "Gray" },
	{ level = 2, need = 50, name = "Faint Gold" },
	{ level = 3, need = 150, name = "Gold Sparkles" },
	{ level = 4, need = 350, name = "Gold Trail" },
	{ level = 5, need = 700, name = "Fully Cheered" },
} :: { LevelInfo }

Glow.MAX_LEVEL = #Glow.LEVELS
Glow.MAX_GLOW = 100000 -- saved glow is clamped to 0..MAX_GLOW

-- What each thing is worth. The server reads these; the client only shows them.
Glow.REWARD = {
	star = 1,
	quest = 30,
	secret = 20,
	daily = 25,
}

-- At most this much repeatable Glow (Cheer Stars) per rolling hour of a
-- session. Fixed, once-only grants (codes, the Daily Cheer, quest rewards and
-- hidden collectibles) are checked by the server one by one and are not
-- held back by it, so a player never loses a quest reward to the cap.
Glow.HOURLY_CAP = 1500

Glow.STAR_RESPAWN_SECONDS = 45

function Glow.levelFor(glow: number): number
	local level = 1
	for _, info in Glow.LEVELS do
		if glow >= info.need then
			level = info.level
		end
	end
	return level
end

function Glow.info(level: number): LevelInfo
	return Glow.LEVELS[math.clamp(level, 1, Glow.MAX_LEVEL)]
end

-- Returns the level, the glow needed for this level, and the glow needed for
-- the next one (nil at the top level).
function Glow.progress(glow: number): (number, number, number?)
	local level = Glow.levelFor(glow)
	local nextInfo = Glow.LEVELS[level + 1]
	return level, Glow.LEVELS[level].need, if nextInfo then nextInfo.need else nil
end

-- The UTC day number for a server os.time() value.
function Glow.dayNumber(unixTime: number): number
	return math.floor(unixTime / 86400)
end

return Glow

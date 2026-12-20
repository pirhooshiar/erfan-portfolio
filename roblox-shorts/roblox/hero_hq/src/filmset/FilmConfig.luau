--[[
	FilmConfig
	----------
	Shared settings for the scripted film scenes (server FilmService and the
	client FilmDirector both read this file).

	Who may direct: anyone while testing in Roblox Studio, and in the live game
	only the owner (OWNER_USER_ID). The server checks this on every remote call.
]]

local FilmConfig = {}

-- The only account that may run scenes in the live game.
FilmConfig.OWNER_USER_ID = 12247896708

-- Countdown before a single scene (seconds). Toggle with C or the panel.
FilmConfig.COUNTDOWN_SECONDS = 3
-- Full black frame between scenes in the F2 auto-run (seconds, exact).
FilmConfig.GAP_SECONDS = 2.0

-- Instance names.
FilmConfig.REMOTE_FOLDER = "FilmRemotes" -- ReplicatedStorage.FilmRemotes
FilmConfig.REQUEST_NAME = "FilmRequest" -- RemoteFunction: "prepare"
FilmConfig.SIGNAL_NAME = "FilmSignal" -- RemoteEvent: "begin" / "finish"
FilmConfig.TEMPLATE_FOLDER = "FilmActors" -- ReplicatedStorage.FilmActors (actor templates, never rendered)
FilmConfig.SCENE_FOLDER = "FilmSceneSet" -- workspace.FilmSceneSet (client-only, exists only during a scene)
FilmConfig.DIRECTOR_GUI = "HeroHQ_FilmDirector"

-- Workspace attributes.
FilmConfig.SCENE_ATTRIBUTE = "FilmScene" -- true while a scene runs (read by the Life agent's townspeople)
FilmConfig.WHEEL_ATTRIBUTE = "FilmWheelAngle" -- number while a scene holds the Ferris wheel still

-- With the wheel held at this angle, cart number TOP_CART (Angle0 = 2 * 2pi / 10)
-- hangs exactly at the top: 0.4pi + 0.1pi = pi / 2.
FilmConfig.WHEEL_HOLD_ANGLE = math.pi / 10
FilmConfig.TOP_CART_ANGLE0 = 2 * (2 * math.pi / 10)

-- Server watchdog: a scene that never reports "finish" is reset this many
-- seconds after its expected end.
FilmConfig.WATCHDOG_GRACE = 15

-- Anyone in Studio; only the owner in a live server.
function FilmConfig.mayDirect(userId: number, isStudio: boolean): boolean
	return isStudio or userId == FilmConfig.OWNER_USER_ID
end

return FilmConfig

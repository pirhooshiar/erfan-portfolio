--[[
	DayNight
	--------
	A gentle 20-minute day: 15 minutes of daytime (6:00 to 18:30) and a short
	5-minute night (18:30 to 6:00). Each new server starts at 9:30 in the
	morning.

	  * The server sets Lighting.ClockTime once a second. That drives Decor's
	    street lamps (tag "StreetLamp", on from 18:00 to 6:18) by themselves.
	  * The cycle is also published as workspace attributes (CityDayT0,
	    CityDayLength, CityDaySeconds, CityDawn, CityDusk) so the client can
	    run the exact same clock every frame (smooth sun, no steps).
	  * At night: a warm light glows in the Ferris wheel hub (the client also
	    chases the wheel's bulbs), the stage spotlights get brighter, and a
	    fireworks show (Life's own fireworks event over the giant screen)
	    starts shortly after dark and then about every 95 seconds.
	    While this runs, Life leaves fireworks out of its daytime events.
	  * While a film scene runs (workspace FilmScene = true) nothing is changed.
]]

local CollectionService = game:GetService("CollectionService")
local Lighting = game:GetService("Lighting")

local DayNight = {}

DayNight.LENGTH = 1200 -- seconds per full day
DayNight.DAY_SECONDS = 900 -- of which daytime
DayNight.DAWN = 6.0 -- clock at the start of daytime
DayNight.DUSK = 18.5 -- clock at the end of daytime
DayNight.START_CLOCK = 9.5
DayNight.SHOW_EVERY = 95

-- Clock time (0..24) for `t` seconds into the cycle.
function DayNight.clockAt(t: number): number
	local L, D = DayNight.LENGTH, DayNight.DAY_SECONDS
	t = t % L
	if t < D then
		return DayNight.DAWN + (DayNight.DUSK - DayNight.DAWN) * t / D
	end
	local nightHours = 24 - DayNight.DUSK + DayNight.DAWN
	return (DayNight.DUSK + nightHours * (t - D) / (L - D)) % 24
end

-- Same rule as Decor's lamps.
function DayNight.isNight(clock: number): boolean
	return clock >= 18 or clock < 6.3
end

local started = false

local function ferrisHub(): BasePart?
	local world = workspace:FindFirstChild("Brightville")
	local wheel = world and world:FindFirstChild("FerrisWheel", true)
	local hub = wheel and wheel:FindFirstChild("Hub", true)
	return if hub and hub:IsA("BasePart") then hub else nil
end

-- `life` is the Life module (for its fireworks event); may be nil.
function DayNight.start(life: any?)
	if started then
		return
	end
	started = true

	local offset = (DayNight.START_CLOCK - DayNight.DAWN) / (DayNight.DUSK - DayNight.DAWN) * DayNight.DAY_SECONDS
	local t0 = workspace:GetServerTimeNow() - offset
	workspace:SetAttribute("CityDayT0", t0)
	workspace:SetAttribute("CityDayLength", DayNight.LENGTH)
	workspace:SetAttribute("CityDaySeconds", DayNight.DAY_SECONDS)
	workspace:SetAttribute("CityDawn", DayNight.DAWN)
	workspace:SetAttribute("CityDusk", DayNight.DUSK)
	-- Tells Life to keep its random fireworks for the night shows.
	workspace:SetAttribute("CityDayNight", true)

	local hubLight: PointLight? = nil
	local hub = ferrisHub()
	if hub then
		local light = Instance.new("PointLight")
		light.Name = "NightGlow"
		light.Color = Color3.fromRGB(255, 190, 220)
		light.Range = 40
		light.Brightness = 2
		light.Shadows = false
		light.Enabled = false
		light.Parent = hub
		hubLight = light
	end

	local wasNight: boolean? = nil
	local nextShowAt = math.huge

	local function setNight(night: boolean)
		if hubLight then
			hubLight.Enabled = night
		end
		for _, spot in CollectionService:GetTagged("StageSpot") do
			if spot:IsA("SpotLight") then
				spot.Brightness = if night then 5 else 2
				spot.Range = if night then 24 else 18
			end
		end
	end

	task.spawn(function()
		while true do
			if workspace:GetAttribute("FilmScene") ~= true then
				local now = workspace:GetServerTimeNow()
				local clock = DayNight.clockAt(now - t0)
				Lighting.ClockTime = clock
				local night = DayNight.isNight(clock)
				if night ~= wasNight then
					wasNight = night
					setNight(night)
					nextShowAt = if night then os.clock() + 8 else math.huge
				end
				if night and os.clock() >= nextShowAt then
					local ok, didStart = pcall(function()
						return life and life.triggerEvent and life.triggerEvent("fireworks")
					end)
					nextShowAt = os.clock() + (if ok and didStart then DayNight.SHOW_EVERY else 5)
				end
			end
			task.wait(1)
		end
	end)
end

return DayNight

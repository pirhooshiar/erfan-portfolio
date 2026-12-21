--[[
	Hoops
	-----
	Shoot baskets in the school gym.

	  * A ball rack by the gym's south wall has a "Grab a ball" prompt. It puts
	    a Basketball tool in your hands (one each; it disappears if you leave
	    the gym).
	  * Click / tap to shoot. The SERVER throws a real ball (server-owned
	    physics): if you face a hoop (within 35 degrees) the shot is aimed at
	    it, a bit less accurate the further away or the more off-angle you are.
	    Otherwise it's a plain throw forward.
	  * An invisible sensor under each rim counts a basket when a server ball
	    falls through it: a cheer sound, the HOME score on the gym scoreboard
	    goes up, and the shooter gets +1 Glow through GlowService (at most one
	    rewarded basket every 4 seconds, 60 per visit; the normal hourly Glow
	    cap also applies). The client never sends anything but "I clicked".
	  * Thrown balls don't collide with players (Life's "LifePlayer" group),
	    so nobody gets pelted. Each ball is removed after 5 seconds.
]]

local Debris = game:GetService("Debris")
local PhysicsService = game:GetService("PhysicsService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Layout = require(ReplicatedStorage.Shared.Layout)
local CityParts = require(script.Parent.CityParts)

local C = Layout.Colors
local FLOOR = Layout.FLOOR_Y
local part, trim, standing = CityParts.part, CityParts.trim, CityParts.standing

local Hoops = {}

local BALL_COLOR = Color3.fromRGB(240, 120, 40)
local BALL_SIZE = 1.8
local TOOL_NAME = "Basketball"
local BALL_GROUP = "CityBall"
local PLAYER_GROUP = "LifePlayer" -- registered by world/Life.luau

Hoops.REWARD = 1
Hoops.REWARD_GAP = 4
Hoops.REWARD_MAX = 60
Hoops.THROW_GAP = 0.9

local g = Layout.Gym
local GX0, GX1 = g.center.X - g.size.X / 2, g.center.X + g.size.X / 2
local GZ0, GZ1 = g.center.Z - g.size.Z / 2, g.center.Z + g.size.Z / 2
local COURT_MID_Z = ((GZ0 + 17) + (GZ1 - 4)) / 2 -- same maths as WorldBuilder's court

-- Rim centres (WorldBuilder: backboard 1.6 in from the wall, rim 1.6 further, Y = 16).
Hoops.RIMS = {
	Vector3.new(GX0 + 3.2, 16, COURT_MID_Z),
	Vector3.new(GX1 - 3.2, 16, COURT_MID_Z),
}
Hoops.RACK = Vector3.new(g.center.X + 7, 0, GZ1 - 2.5)

local root: Instance? = nil
local sensors: { BasePart } = {}
local scoreLabel: TextLabel? = nil
local homeScore = 0

local function inGym(pos: Vector3, margin: number): boolean
	return pos.X > GX0 - margin
		and pos.X < GX1 + margin
		and pos.Z > GZ0 - margin
		and pos.Z < GZ1 + margin
		and pos.Y < g.size.Y
end

function Hoops.build(parent: Instance): Model
	local m = CityParts.model(parent, "Hoops")
	root = m
	local r = Hoops.RACK
	-- Rack: a low red stand with three balls on it.
	standing(m, "RackBase", Vector3.new(6, 1.6, 1.6), r.X, FLOOR, r.Z, C.Red)
	part(m, "RackTop", Vector3.new(6.2, 0.2, 1.8), CFrame.new(r.X, FLOOR + 1.7, r.Z), C.White, trim())
	for _, dx in { -2, 0, 2 } do
		part(
			m,
			"RackBall",
			Vector3.new(BALL_SIZE, BALL_SIZE, BALL_SIZE),
			CFrame.new(r.X + dx, FLOOR + 1.8 + BALL_SIZE / 2, r.Z),
			BALL_COLOR,
			{ shape = Enum.PartType.Ball, canCollide = false }
		)
	end
	-- Sign on the wall above the rack (its Front face looks into the gym, -Z).
	local board = part(
		m,
		"HoopsSign",
		Vector3.new(9, 2.2, 0.2),
		CFrame.new(r.X, 9, GZ1 - 0.15),
		C.Royal,
		{ canCollide = false, castShadow = false }
	)
	CityParts.sign(board, Enum.NormalId.Front, "SHOOT HOOPS! FACE A HOOP + CLICK", C.Gold)

	-- Sensors just under each rim.
	table.clear(sensors)
	for i, rim in Hoops.RIMS do
		local s = part(
			m,
			"HoopSensor",
			Vector3.new(1.4, 0.4, 1.4),
			CFrame.new(rim - Vector3.new(0, 0.8, 0)),
			C.White,
			{ transparency = 1, canCollide = false, canTouch = true, castShadow = false }
		)
		s.CanQuery = false
		s:SetAttribute("Hoop", i)
		table.insert(sensors, s)
	end
	return m
end

---------------------------------------------------------------------------
-- Server side
---------------------------------------------------------------------------

type Shooter = { lastThrow: number, lastReward: number, rewards: number, ball: BasePart? }
local shooters: { [Player]: Shooter } = {}

local function shooter(player: Player): Shooter
	local s = shooters[player]
	if not s then
		s = { lastThrow = 0, lastReward = -math.huge, rewards = 0, ball = nil }
		shooters[player] = s
	end
	return s
end

local function makeTool(): Tool
	local tool = Instance.new("Tool")
	tool.Name = TOOL_NAME
	tool.ToolTip = "Face a hoop and click to shoot"
	tool.CanBeDropped = false
	tool.RequiresHandle = true
	tool:SetAttribute("CityBall", true)
	local handle = Instance.new("Part")
	handle.Name = "Handle"
	handle.Shape = Enum.PartType.Ball
	handle.Size = Vector3.new(BALL_SIZE, BALL_SIZE, BALL_SIZE)
	handle.Color = BALL_COLOR
	handle.Material = Enum.Material.SmoothPlastic
	handle.CanCollide = false
	handle.Massless = true
	handle.Parent = tool
	return tool
end

local function hasBall(player: Player): Tool?
	for _, container in { player:FindFirstChildOfClass("Backpack"), player.Character } do
		if container then
			local t = container:FindFirstChild(TOOL_NAME)
			if t and t:IsA("Tool") and t:GetAttribute("CityBall") then
				return t
			end
		end
	end
	return nil
end

local function setupGroups()
	pcall(function()
		if not PhysicsService:IsCollisionGroupRegistered(BALL_GROUP) then
			PhysicsService:RegisterCollisionGroup(BALL_GROUP)
		end
		if PhysicsService:IsCollisionGroupRegistered(PLAYER_GROUP) then
			PhysicsService:CollisionGroupSetCollidable(BALL_GROUP, PLAYER_GROUP, false)
		end
		if PhysicsService:IsCollisionGroupRegistered("LifeNPC") then
			PhysicsService:CollisionGroupSetCollidable(BALL_GROUP, "LifeNPC", false)
		end
	end)
end

-- Where to send the ball. Returns the start position and the launch velocity.
local function aim(hrp: BasePart): (Vector3, Vector3)
	local look = Vector3.new(hrp.CFrame.LookVector.X, 0, hrp.CFrame.LookVector.Z)
	look = if look.Magnitude > 0.01 then look.Unit else Vector3.new(0, 0, -1)
	local start = hrp.Position + Vector3.new(0, 2.2, 0) + look * 1.8
	local gravity = workspace.Gravity
	local best: Vector3? = nil
	local bestAngle = math.rad(35)
	for _, rim in Hoops.RIMS do
		local flat = Vector3.new(rim.X - start.X, 0, rim.Z - start.Z)
		local dist = flat.Magnitude
		if dist > 2.5 and dist < 48 then
			local angle = math.acos(math.clamp(flat.Unit:Dot(look), -1, 1))
			if angle < bestAngle then
				bestAngle = angle
				best = rim
			end
		end
	end
	if not best then
		return start, look * 28 + Vector3.new(0, 30, 0)
	end
	local flat = Vector3.new(best.X - start.X, 0, best.Z - start.Z)
	local dist = flat.Magnitude
	-- Off-angle and long shots drift sideways a little (close, square shots go in).
	local side = Vector3.new(-flat.Unit.Z, 0, flat.Unit.X)
	local sign = if side:Dot(look) >= 0 then 1 else -1
	local angleDeg = math.deg(bestAngle)
	local miss = math.max(0, angleDeg - 12) / 23 * 1.5 * sign
	miss += (math.random() - 0.5) * 0.8 * math.clamp((dist - 12) / 30, 0, 1)
	local target = best + Vector3.new(0, 0.4, 0) + side * miss
	-- Flight time keeps the arc under the gym ceiling.
	local t = math.clamp(0.5 + dist / 120, 0.55, 0.75)
	local v = (target - start) / t + Vector3.new(0, 0.5 * gravity * t, 0)
	return start, v
end

local function throw(player: Player)
	local s = shooter(player)
	local now = os.clock()
	if now - s.lastThrow < Hoops.THROW_GAP then
		return
	end
	local character = player.Character
	local hrp = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not (hrp and hrp:IsA("BasePart") and humanoid and humanoid.Health > 0) then
		return
	end
	if not inGym(hrp.Position, 2) then
		return
	end
	s.lastThrow = now
	if s.ball and s.ball.Parent then
		s.ball:Destroy()
	end
	local start, velocity = aim(hrp)
	local ball = Instance.new("Part")
	ball.Name = "ThrownBall"
	ball.Shape = Enum.PartType.Ball
	ball.Size = Vector3.new(BALL_SIZE, BALL_SIZE, BALL_SIZE)
	ball.Color = BALL_COLOR
	ball.Material = Enum.Material.SmoothPlastic
	ball.CustomPhysicalProperties = PhysicalProperties.new(0.35, 0.4, 0.7, 1, 1)
	ball.CanCollide = true
	ball.CanTouch = true
	ball.CFrame = CFrame.new(start)
	ball:SetAttribute("Shooter", player.UserId)
	pcall(function()
		ball.CollisionGroup = BALL_GROUP
	end)
	ball.Parent = root or workspace
	pcall(function()
		ball:SetNetworkOwner(nil)
	end)
	ball.AssemblyLinearVelocity = velocity
	s.ball = ball
	Debris:AddItem(ball, 5)
end

local function onBasket(sensor: BasePart, ball: BasePart, grant: (Player, number, string) -> number)
	ball:SetAttribute("Scored", true)
	homeScore += 1
	if scoreLabel then
		scoreLabel.Text = string.format("%02d", homeScore % 100)
	end
	local cheer = sensor:FindFirstChild("BasketSound")
	if cheer and cheer:IsA("Sound") then
		cheer:Play()
	end
	local player = Players:GetPlayerByUserId(ball:GetAttribute("Shooter") :: number)
	if not player then
		return
	end
	local s = shooter(player)
	local now = os.clock()
	if now - s.lastReward < Hoops.REWARD_GAP or s.rewards >= Hoops.REWARD_MAX then
		return
	end
	s.lastReward = now
	s.rewards += 1
	grant(player, Hoops.REWARD, "Hoop shot")
end

-- The gym scoreboard's HOME number (WorldBuilder puts it at scale (0.05, 0.3)).
local function findScoreLabel(): TextLabel?
	local world = workspace:FindFirstChild("Brightville")
	local gym = world and world:FindFirstChild("SchoolGym")
	local board = gym and gym:FindFirstChild("Scoreboard")
	if not board then
		return nil
	end
	for _, d in board:GetDescendants() do
		if d:IsA("TextLabel") and d.Position == UDim2.fromScale(0.05, 0.3) then
			return d
		end
	end
	return nil
end

-- `grant` is GlowService.grant; `audio` is Life.AUDIO (verified Roblox ids).
function Hoops.start(grant: (Player, number, string) -> number, audio: { [string]: any }?)
	if not root then
		return
	end
	setupGroups()
	scoreLabel = findScoreLabel()
	local template = makeTool()

	for _, sensor in sensors do
		local snd = CityParts.sound(sensor, "BasketSound", audio and audio.fanfare, 0.5, 120)
		if snd then
			snd.PlaybackSpeed = 1.2
		end
		sensor.Touched:Connect(function(hit: BasePart)
			if hit.Name ~= "ThrownBall" or hit:GetAttribute("Scored") or hit.Parent ~= root then
				return
			end
			if hit.AssemblyLinearVelocity.Y >= 0 then
				return
			end
			onBasket(sensor, hit, grant)
		end)
	end

	-- The rack's prompt hands out a ball.
	local rackBase = (root :: Instance):FindFirstChild("RackBase")
	if rackBase and rackBase:IsA("BasePart") then
		local prompt = Instance.new("ProximityPrompt")
		prompt.Name = "GrabBall"
		prompt.ActionText = "Grab a ball"
		prompt.ObjectText = "Basketball"
		prompt.HoldDuration = 0
		prompt.MaxActivationDistance = 10
		prompt.RequiresLineOfSight = false
		prompt.Parent = rackBase
		prompt.Triggered:Connect(function(player: Player)
			if hasBall(player) then
				return
			end
			local character = player.Character
			local humanoid = character and character:FindFirstChildOfClass("Humanoid")
			local backpack = player:FindFirstChildOfClass("Backpack")
			if not (humanoid and backpack) then
				return
			end
			local tool = template:Clone()
			tool.Activated:Connect(function()
				local owner = Players:GetPlayerFromCharacter(tool.Parent)
				if owner == player then
					throw(player)
				end
			end)
			tool.Parent = backpack
			humanoid:EquipTool(tool)
		end)
	end

	-- Balls stay in the gym: take the tool back from anyone who walks out.
	task.spawn(function()
		while true do
			task.wait(1)
			for _, player in Players:GetPlayers() do
				local tool = hasBall(player)
				if tool then
					local character = player.Character
					local hrp = character and character:FindFirstChild("HumanoidRootPart")
					if not (hrp and hrp:IsA("BasePart") and inGym(hrp.Position, 6)) then
						tool:Destroy()
					end
				end
			end
		end
	end)

	Players.PlayerRemoving:Connect(function(player)
		local s = shooters[player]
		if s and s.ball and s.ball.Parent then
			s.ball:Destroy()
		end
		shooters[player] = nil
	end)
end

return Hoops

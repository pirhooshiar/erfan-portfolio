--[[
	CarDrive
	--------
	The driving maths and the constraint setup for the Car Lot's free cars.
	There is no wheel physics at all: each car is one unanchored assembly
	(every part welded to a root "Body" box) moved by two constraints on the
	root, and the server sets their targets every Heartbeat:

	  * LinearVelocity (Vector mode, world space): the car's full velocity.
	    Horizontal = the car's heading times its speed. Vertical = a hover
	    term that holds the body HOVER studs above the ground under it (found
	    by raycast), so curbs and small steps never snag it, and a gentle
	    sink when it drives off a ledge.
	  * AlignOrientation (one attachment, all axes): holds the car perfectly
	    upright, facing the heading the server steers. Cars can never flip,
	    roll or spin out; bumping a wall just stops them.

	Speed and heading live on the server (state.speed / state.yaw), driven by
	the VehicleSeat's ThrottleFloat / SteerFloat with smooth acceleration.
	The functions below are pure, so they can be tested headless.
]]

local CarDrive = {}

CarDrive.MAX_FORWARD = 45 -- studs/s
CarDrive.MAX_REVERSE = 20
CarDrive.ACCEL = 20 -- studs/s^2 while pressing the way you are going
CarDrive.BRAKE = 55 -- pressing the other way
CarDrive.COAST = 22 -- letting go
CarDrive.TURN_SLOW = 1.9 -- rad/s at low speed
CarDrive.TURN_FAST = 1.4 -- rad/s at top speed
CarDrive.TURN_GRIP_SPEED = 8 -- below this speed, steering fades out (no spinning on the spot)

CarDrive.HOVER = 1.5 -- gap between the ground and the bottom of the body
CarDrive.HOVER_GAIN = 5 -- 1/s: vertical speed per stud of height error
CarDrive.MAX_RISE = 16
CarDrive.MAX_SINK = 25
CarDrive.FALL_SPEED = 30 -- no ground found below: sink at this speed
CarDrive.STEP_UP = 2 -- the probe ahead lifts the car for steps up to this tall
CarDrive.EDGE = 374 -- the world's invisible walls are at +-381

export type State = {
	speed: number,
	yaw: number,
}

local function approach(current: number, target: number, maxDelta: number): number
	if current < target then
		return math.min(current + maxDelta, target)
	end
	return math.max(current - maxDelta, target)
end
CarDrive.approach = approach

local function sign(x: number): number
	return if x > 0 then 1 elseif x < 0 then -1 else 0
end

function CarDrive.newState(yaw: number): State
	return { speed = 0, yaw = yaw }
end

-- Advance speed and heading by dt seconds for this seat input.
-- `actualForward` (optional) is the car's measured forward speed; when the
-- car is pushing against a wall, the stored speed is pulled down to it so
-- the car doesn't leap away once the wall is gone.
function CarDrive.step(state: State, throttle: number, steer: number, dt: number, actualForward: number?)
	throttle = math.clamp(throttle, -1, 1)
	steer = math.clamp(steer, -1, 1)
	dt = math.clamp(dt, 0, 0.1)

	local target = 0
	if throttle > 0 then
		target = throttle * CarDrive.MAX_FORWARD
	elseif throttle < 0 then
		target = throttle * CarDrive.MAX_REVERSE
	end

	local speed = state.speed
	local rate
	if throttle == 0 then
		rate = CarDrive.COAST
	elseif speed ~= 0 and sign(target) ~= sign(speed) then
		rate = CarDrive.BRAKE
	elseif math.abs(target) < math.abs(speed) then
		rate = CarDrive.COAST
	else
		rate = CarDrive.ACCEL
	end
	speed = approach(speed, target, rate * dt)

	if actualForward and math.abs(speed) > math.abs(actualForward) + 10 then
		speed = sign(speed) * (math.abs(actualForward) + 10)
	end
	state.speed = speed

	local mag = math.abs(speed)
	if mag > 0.25 and steer ~= 0 then
		local grip = math.min(1, mag / CarDrive.TURN_GRIP_SPEED)
		local t = math.min(1, mag / CarDrive.MAX_FORWARD)
		local turn = CarDrive.TURN_SLOW + (CarDrive.TURN_FAST - CarDrive.TURN_SLOW) * t
		-- Positive yaw turns left; steering right while reversing swings the nose left.
		state.yaw -= steer * turn * grip * sign(speed) * dt
	end
	state.yaw = (state.yaw + math.pi) % (2 * math.pi) - math.pi
end

-- Vertical speed that brings the root to groundY + rideHeight.
function CarDrive.hoverVelocity(rootY: number, groundY: number?, rideHeight: number): number
	if groundY == nil then
		return -CarDrive.FALL_SPEED
	end
	local err = (groundY + rideHeight) - rootY
	return math.clamp(err * CarDrive.HOVER_GAIN, -CarDrive.MAX_SINK, CarDrive.MAX_RISE)
end

-- Picks the ground height to hover over: the ground under the car, raised
-- to the ground just ahead when that is a small step up (never a wall).
function CarDrive.chooseGround(under: number?, ahead: number?): number?
	if under == nil then
		return ahead
	end
	if ahead and ahead > under and ahead - under <= CarDrive.STEP_UP then
		return ahead
	end
	return under
end

-- Stops outward motion near the map edges.
function CarDrive.edgeClamp(pos: Vector3, vel: Vector3): Vector3
	local e = CarDrive.EDGE
	local x, z = vel.X, vel.Z
	if (pos.X > e and x > 0) or (pos.X < -e and x < 0) then
		x = 0
	end
	if (pos.Z > e and z > 0) or (pos.Z < -e and z < 0) then
		z = 0
	end
	return Vector3.new(x, vel.Y, z)
end

export type Rig = {
	attachment: Attachment,
	linear: LinearVelocity,
	align: AlignOrientation,
}

-- Adds the two constraints to the root. `mass` is the mass to carry
-- (car plus riders); the force limit is three times its weight, which is
-- plenty for 20 studs/s^2 and for holding it up.
function CarDrive.attach(root: BasePart, mass: number, yaw: number): Rig
	local att = Instance.new("Attachment")
	att.Name = "DriveAttachment"
	att.Parent = root

	local linear = Instance.new("LinearVelocity")
	linear.Name = "Drive"
	linear.Attachment0 = att
	linear.RelativeTo = Enum.ActuatorRelativeTo.World
	linear.VelocityConstraintMode = Enum.VelocityConstraintMode.Vector
	linear.MaxForce = mass * workspace.Gravity * 3
	linear.VectorVelocity = Vector3.zero
	linear.Parent = root

	local align = Instance.new("AlignOrientation")
	align.Name = "Upright"
	align.Mode = Enum.OrientationAlignmentMode.OneAttachment
	align.Attachment0 = att
	align.RigidityEnabled = false
	align.MaxTorque = 1e8
	align.Responsiveness = 25
	align.CFrame = CFrame.Angles(0, yaw, 0)
	align.Parent = root

	return { attachment = att, linear = linear, align = align }
end

return CarDrive

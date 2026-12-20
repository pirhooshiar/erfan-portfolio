--[[
	Geometry
	--------
	Small helpers that turn shapes (triangles, stars) into lists of part specs
	made from WedgeParts and Parts. Used by the NPC builder (Max Shine's star,
	Gloom's star-shaped spot) and the pet builder (bat ears and wings).

	Every function returns specs with CFrames RELATIVE to the `frame` you pass
	in, so the caller can scale and weld them however it likes.

	WedgePart refresher: the triangle cross-section lies in the wedge's local
	Y/Z plane, with the right angle at local (Y = -Size.Y/2, Z = +Size.Z/2).
]]

export type PartSpec = {
	className: string,
	size: Vector3,
	cframe: CFrame,
	shape: Enum.PartType?,
}

local Geometry = {}

-- A right-angled wedge whose right-angle corner sits at `corner` (in the frame's
-- X/Y plane). `upDir` is the direction of the first leg (length `legA`),
-- `sideDir` the direction of the second leg (length `legB`). Both are unit
-- vectors in the frame's X/Y plane and must be perpendicular.
function Geometry.cornerWedge(
	frame: CFrame,
	corner: Vector3,
	upDir: Vector3,
	sideDir: Vector3,
	legA: number,
	legB: number,
	thickness: number
): PartSpec
	-- Local +Y of the wedge runs along the first leg; local -Z along the second.
	local localY = upDir
	local localZ = -sideDir
	local localX = localY:Cross(localZ)
	local center = corner + upDir * (legA / 2) + sideDir * (legB / 2)
	local rel = CFrame.fromMatrix(center, localX, localY)
	return {
		className = "WedgePart",
		size = Vector3.new(thickness, legA, legB),
		cframe = frame * rel,
	}
end

-- An isosceles triangle lying in the frame's X/Y plane: its base is centred on
-- the frame's origin and it points along the frame's +Y.
function Geometry.isoTriangle(frame: CFrame, halfBase: number, height: number, thickness: number): { PartSpec }
	local up = Vector3.new(0, 1, 0)
	local right = Vector3.new(1, 0, 0)
	-- Two right-angled halves that share the centre line.
	return {
		Geometry.cornerWedge(frame, Vector3.zero, up, right, height, halfBase, thickness),
		Geometry.cornerWedge(frame, Vector3.zero, up, -right, height, halfBase, thickness),
	}
end

-- A five-pointed star lying in the frame's X/Y plane (its face points along the
-- frame's Z axis). `outerR` is the tip radius, `innerR` the radius of the notches'
-- inscribed circle.
function Geometry.star(frame: CFrame, outerR: number, innerR: number, thickness: number): { PartSpec }
	local specs = {}
	local halfBase = innerR * math.tan(math.rad(36))
	local height = outerR - innerR
	for i = 0, 4 do
		local pointFrame = frame * CFrame.Angles(0, 0, math.rad(72 * i)) * CFrame.new(0, innerR, 0)
		for _, spec in Geometry.isoTriangle(pointFrame, halfBase, height, thickness) do
			table.insert(specs, spec)
		end
	end
	-- Fill the pentagon in the middle with a disc that passes through the notches.
	local discRadius = innerR / math.cos(math.rad(36))
	table.insert(specs, {
		className = "Part",
		shape = Enum.PartType.Cylinder,
		size = Vector3.new(thickness, discRadius * 2, discRadius * 2),
		-- A cylinder's axis is its local X; turn it so the axis runs along the frame's Z.
		cframe = frame * CFrame.Angles(0, math.rad(90), 0),
	})
	return specs
end

return Geometry

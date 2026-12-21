--[[
	MazeGen
	-------
	A tiny, deterministic maze maker (recursive backtracker on a grid) with a
	built-in random number generator, so the same seed always gives the same
	hedge maze on every server.

	Cells are (c, r): c = 1..cols runs along +X, r = 1..rows runs along +Z.
	Walls:
	  v[line][r] = true  -> a wall on the X line `line` (0..cols) in row r
	  h[line][c] = true  -> a wall on the Z line `line` (0..rows) in column c
	Line 0 / cols / rows are the outer boundary.
]]

local MazeGen = {}

export type Maze = {
	cols: number,
	rows: number,
	v: { [number]: { [number]: boolean } },
	h: { [number]: { [number]: boolean } },
}

export type Options = {
	cols: number,
	rows: number,
	seed: number,
	-- Cells (inclusive rectangle) whose inside walls are removed: a clearing.
	clearing: { c0: number, c1: number, r0: number, r1: number }?,
	-- Openings in the outer wall: { side = "south"|"north"|"west"|"east", at = index }.
	openings: { { side: string, at: number } }?,
}

local function lcg(seed: number): () -> number
	local state = seed % 2147483647
	if state <= 0 then
		state += 2147483646
	end
	return function(): number
		state = (state * 48271) % 2147483647
		return state / 2147483647
	end
end

function MazeGen.generate(opts: Options): Maze
	local cols, rows = opts.cols, opts.rows
	local rand = lcg(opts.seed)
	local v: { [number]: { [number]: boolean } } = {}
	local h: { [number]: { [number]: boolean } } = {}
	for line = 0, cols do
		v[line] = {}
		for r = 1, rows do
			v[line][r] = true
		end
	end
	for line = 0, rows do
		h[line] = {}
		for c = 1, cols do
			h[line][c] = true
		end
	end

	-- Recursive backtracker (iterative, with an explicit stack).
	local visited: { [number]: boolean } = {}
	local function key(c: number, r: number): number
		return r * 1000 + c
	end
	local stack = { { 1, 1 } }
	visited[key(1, 1)] = true
	while #stack > 0 do
		local top = stack[#stack]
		local c, r = top[1], top[2]
		local options = {}
		if c > 1 and not visited[key(c - 1, r)] then
			table.insert(options, { c - 1, r, "w" })
		end
		if c < cols and not visited[key(c + 1, r)] then
			table.insert(options, { c + 1, r, "e" })
		end
		if r > 1 and not visited[key(c, r - 1)] then
			table.insert(options, { c, r - 1, "n" })
		end
		if r < rows and not visited[key(c, r + 1)] then
			table.insert(options, { c, r + 1, "s" })
		end
		if #options == 0 then
			table.remove(stack)
		else
			local pick = options[math.floor(rand() * #options) + 1]
			local nc, nr, dir = pick[1], pick[2], pick[3]
			if dir == "w" then
				v[c - 1][r] = false
			elseif dir == "e" then
				v[c][r] = false
			elseif dir == "n" then
				h[r - 1][c] = false
			else
				h[r][c] = false
			end
			visited[key(nc, nr)] = true
			table.insert(stack, { nc, nr })
		end
	end

	local cl = opts.clearing
	if cl then
		for c = cl.c0, cl.c1 - 1 do
			for r = cl.r0, cl.r1 do
				v[c][r] = false
			end
		end
		for r = cl.r0, cl.r1 - 1 do
			for c = cl.c0, cl.c1 do
				h[r][c] = false
			end
		end
	end

	for _, o in opts.openings or {} do
		if o.side == "south" then
			h[rows][o.at] = false
		elseif o.side == "north" then
			h[0][o.at] = false
		elseif o.side == "west" then
			v[0][o.at] = false
		elseif o.side == "east" then
			v[cols][o.at] = false
		end
	end

	return { cols = cols, rows = rows, v = v, h = h }
end

-- Steps (cells walked) on the shortest route between two cells.
function MazeGen.pathLength(maze: Maze, fromC: number, fromR: number, toC: number, toR: number): number
	local dist: { [number]: number } = {}
	local function key(c: number, r: number): number
		return r * 1000 + c
	end
	local queue = { { fromC, fromR } }
	dist[key(fromC, fromR)] = 0
	local head = 1
	while head <= #queue do
		local cur = queue[head]
		head += 1
		local c, r = cur[1], cur[2]
		local d = dist[key(c, r)]
		if c == toC and r == toR then
			return d
		end
		local moves = {}
		if c > 1 and not maze.v[c - 1][r] then
			table.insert(moves, { c - 1, r })
		end
		if c < maze.cols and not maze.v[c][r] then
			table.insert(moves, { c + 1, r })
		end
		if r > 1 and not maze.h[r - 1][c] then
			table.insert(moves, { c, r - 1 })
		end
		if r < maze.rows and not maze.h[r][c] then
			table.insert(moves, { c, r + 1 })
		end
		for _, m in moves do
			local k = key(m[1], m[2])
			if dist[k] == nil then
				dist[k] = d + 1
				table.insert(queue, m)
			end
		end
	end
	return -1
end

-- Wall runs merged into straight segments: { axis = "x"|"z", line, from, to }
-- (from/to are cell indices along the run, inclusive).
function MazeGen.segments(maze: Maze): { { axis: string, line: number, from: number, to: number } }
	local out = {}
	for line = 0, maze.cols do
		local start: number? = nil
		for r = 1, maze.rows + 1 do
			local on = r <= maze.rows and maze.v[line][r]
			if on and not start then
				start = r
			elseif not on and start then
				table.insert(out, { axis = "z", line = line, from = start, to = r - 1 })
				start = nil
			end
		end
	end
	for line = 0, maze.rows do
		local start: number? = nil
		for c = 1, maze.cols + 1 do
			local on = c <= maze.cols and maze.h[line][c]
			if on and not start then
				start = c
			elseif not on and start then
				table.insert(out, { axis = "x", line = line, from = start, to = c - 1 })
				start = nil
			end
		end
	end
	return out
end

return MazeGen

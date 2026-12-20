--[[
	RateLimiter
	-----------
	A small per-key limiter: at most `maxCalls` calls inside any `windowSeconds`
	window, and at least `minGap` seconds between two calls.

	    local limiter = RateLimiter.new(5, 60, 2)
	    local ok, waitSeconds = limiter:check(player.UserId)
]]

local RateLimiter = {}
RateLimiter.__index = RateLimiter

export type RateLimiter = typeof(setmetatable(
	{} :: {
		maxCalls: number,
		windowSeconds: number,
		minGap: number,
		history: { [any]: { number } },
	},
	RateLimiter
))

function RateLimiter.new(maxCalls: number, windowSeconds: number, minGap: number?): RateLimiter
	local self = setmetatable({
		maxCalls = maxCalls,
		windowSeconds = windowSeconds,
		minGap = minGap or 0,
		history = {},
	}, RateLimiter)
	return self
end

-- Records a call for `key` if it is allowed.
-- Returns true, or false plus roughly how many seconds to wait.
function RateLimiter.check(self: RateLimiter, key: any): (boolean, number)
	local now = os.clock()
	local calls = self.history[key]
	if not calls then
		calls = {}
		self.history[key] = calls
	end

	-- Forget calls that left the window.
	while #calls > 0 and now - calls[1] > self.windowSeconds do
		table.remove(calls, 1)
	end

	local last = calls[#calls]
	if last and now - last < self.minGap then
		return false, self.minGap - (now - last)
	end
	if #calls >= self.maxCalls then
		return false, self.windowSeconds - (now - calls[1])
	end

	table.insert(calls, now)
	return true, 0
end

-- Forget everything about `key` (call this when a player leaves).
function RateLimiter.clear(self: RateLimiter, key: any)
	self.history[key] = nil
end

return RateLimiter

-- Let's think we have a generic set of utilities to work on "vectors"
local vectors = require("vectors")
-- ...
Player = {}

function Player:new(o)
    o = o or {
        MAX_SPEED = 50.0,  -- Maximum speed
        movement_vec = {x=0, y=0},  -- A vector to define the direction and magnitude of movement
        velocity ={x=0, y=0},  -- Defines the direction and magnitude of our speed
        position = {x=0, y=0},  -- Defines our current position, in (x,y) coordinates
        is_moving = false,  -- Tells us if we're moving

    }
    setmetatable(o, self)
    self.__index = self
    return o
end

function Player:handle_input()
    -- Let's hypotesize that the joysticks read between -100 and 100.
    self.movement_vec.x = JOYSTICK.X_axis / 100.0
    self.movement_vec.y = JOYSTICK.Y_axis / 100.0
    if (self.movement_vec.x ~= 0 or self.movement_vec.y ~= 0) then
        self.is_moving = true
    else
        self.is_moving = false
    end
end

function Player:handle_movement(dt)
    if self.is_moving then
        -- Vectors will take care of summing
        self.velocity = self.velocity + self.MAX_SPEED * dt * self.movement_vec
        -- We need to clamp the speed, just in case
        vectors.clamp(self.velocity, self.MAX_SPEED)
    else
        -- Let's just abuse the clamping function to stop all movement
        vectors.clamp(self.velocity, 0)
    end

    -- Now it's time to move the object
    self.position = self.position + self.velocity
end

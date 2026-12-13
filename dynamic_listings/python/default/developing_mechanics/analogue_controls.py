# ...
class Player:
    MAX_SPEED = 50.0  # Maximum speed
    movement_vec = (
        Vector2()
    )  # A vector to define the direction and magnitude of movement
    velocity = Vector2()  # Defines the direction and magnitude of our speed
    position = Vector2()  # Defines our current position, in (x,y) coordinates
    is_moving = False  # Tells us if we're moving

    def handle_input(self):
        # Let's hypotesize that the joysticks read between -100 and 100.
        self.movement_vec.x = JOYSTICK.X_axis / 100.0
        self.movement_vec.y = JOYSTICK.Y_axis / 100.0
        if self.movement_vec.x != 0 or self.movement_vec.y != 0:
            self.is_moving = True
        else:
            self.is_moving = False

    def handle_movement(self, dt):
        if self.is_moving:
            # Vectors will take care of summing
            self.velocity += self.MAX_SPEED * dt * self.movement_vec
            # We need to clamp the speed, just in case
            self.velocity.clamp(self.MAX_SPEED)
        else:
            # Let's just abuse the clamping function to stop all movement
            self.velocity.clamp(0)

        # Now it's time to move the object
        self.position += self.velocity

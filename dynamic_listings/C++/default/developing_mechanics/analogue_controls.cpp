// ...
class Player {
   private:
    const float MAX_SPEED = 50.0;  // Maximum speed
    // A vector to define the direction and magnitude of movement
    Vector2 movement_vec = Vector2();
    // Defines the direction and magnitude of our speed
    Vector2 velocity = Vector2();
    // Defines our current position, in (x,y) coordinates
    Vector2 position = Vector2();
    bool is_moving = false;  // Tells us if we're moving

   public:
    void handle_input() {
        // Let's hypotesize that the joysticks read between -100 and 100.
        movement_vec.x = JOYSTICK.X_axis / 100.0;
        movement_vec.y = JOYSTICK.Y_axis / 100.0;
        if (movement_vec.x != 0 or movement_vec.y != 0) {
            is_moving = true;
        } else {
            is_moving = false;
        }
    }

    void handle_movement(float dt) {
        if (is_moving) {
            // Vectors will take care of summing
            velocity = velocity + MAX_SPEED * dt * movement_vec;
            // We need to clamp the speed, just in case
            velocity.clamp(MAX_SPEED);
        } else {
            // Let's just abuse the clamping function to stop all movement
            velocity.clamp(0);
        }

        // Now it's time to move the object
        position = position + velocity;
    }
};

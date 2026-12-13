// ...
class Player {
    constructor() {
        this.MAX_SPEED = 50.0; // Maximum speed
        this.movement_vec = Vector2(); // A vector to define the direction and magnitude of movement
        this.velocity = Vector2(); // Defines the direction and magnitude of our speed
        this.position = Vector2(); // Defines our current position, in (x,y) coordinates
        this.is_moving = False; // Tells us if we're moving
    }

    handle_input() {
        // Let's hypotesize that the joysticks read between -100 and 100.
        this.movement_vec.x = JOYSTICK.X_axis / 100.0;
        this.movement_vec.y = JOYSTICK.Y_axis / 100.0;
        if (this.movement_vec.x !== 0 || this.movement_vec.y !== 0) {
            this.is_moving = True;
        } else {
            this.is_moving = False;
        }
    }

    handle_movement(dt) {
        if (this.is_moving) {
            // Vectors will take care of summing
            this.velocity += this.MAX_SPEED * dt * this.movement_vec;
            // We need to clamp the speed, just in case
            this.velocity.clamp(this.MAX_SPEED);
        } else {
            // Let's just abuse the clamping function to stop all movement
            this.velocity.clamp(0);
        }

        // Now it's time to move the object
        this.position += this.velocity;
    }
}

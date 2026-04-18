from hub import light_matrix, port, motion_sensor
import motor
import motor_pair
import runloop
import color_sensor
import color

# Pair motors for synchronized movement (A and B for the drive)
motor_pair.pair(motor_pair.PAIR_1, port.B, port.A)
async def move(distance_cm, base_speed=360, deceleration_input= 500):
    """
    Moves the robot forward or backward by a specified distance with acceleration.

    Args:
    - distance_cm (float): Distance to move. Positive for forward, negative for backward.
    - max_speed (int): Maximum speed in degrees/sec.
    - acceleration (int): Rate of speed change.
    """
    wheel_circumference = 19.21 # cm (new black wheels)
    rotations = distance_cm / wheel_circumference
    degrees_to_rotate = int(round(rotations * 360, 0))

    # Gradually increase speed to max_speed
    await motor_pair.move_for_degrees(motor_pair.PAIR_1, degrees_to_rotate,0, velocity=base_speed, deceleration= deceleration_input)

    motor_pair.stop(motor_pair.PAIR_1, stop=motor.BRAKE)

    # Adjust yaw back to 0 if off
    current_yaw = motion_sensor.tilt_angles()[0]

    print("Move: ",distance_cm)
    print("Yaw before correction:", current_yaw)

    if abs(current_yaw) > 7:
        await rotate(current_yaw / 10,200)# Convert decidegrees back to degrees
        corrected_yaw = motion_sensor.tilt_angles()[0]
        print("Yaw after correction:", corrected_yaw)

    motion_sensor.reset_yaw(0)

async def rotate(angle_degrees, base_speed=180, kp=1.2, ki=0.0, kd=0.8):
    """
    Turns the robot left or right using a PID controller.

    Args:
    - angle_degrees (float): Angle to turn. Positive for left, negative for right. This depends on orientation of the brick to the 'front' of the robot
    - base_speed (int): Maximum speed in degrees/sec.
    - kp, ki, kd (float): PID constants.
    """
    target_angle = angle_degrees * 10# Convert degrees to decidegrees
    integral = 0
    previous_error = 0

    motion_sensor.reset_yaw(0)# Reset yaw sensor

    while True:
        current_angle = motion_sensor.tilt_angles()[0]
        error = target_angle - current_angle
        integral += error
        derivative = error - previous_error

        speed = int(kp * error + ki * integral + kd * derivative)
        speed = max(-base_speed, min(base_speed, speed))# Clamp speed

        if abs(error) < 7:# Stop if close enough (1 degree in decidegrees)
            break

        motor_pair.move_tank(motor_pair.PAIR_1, -speed, speed)
        previous_error = error
        await runloop.sleep_ms(10)

    final_yaw = motion_sensor.tilt_angles()[0]
    print(angle_degrees," rotation complete. Final yaw: ", final_yaw)

    motion_sensor.reset_yaw(0)# Reset yaw sensor

    motor_pair.stop(motor_pair.PAIR_1)

async def main():
    while True:
        if color_sensor.color(port.F) == color.BLUE:
    
            # Drive to mission model
            await move (78.5, base_speed=700)
            
            # Turn towards mission model
            await rotate (90, base_speed=300)
            
            # Drive forwards to mission model
            await move (7, base_speed=100)

            # Mesh Gears
            await rotate (7, base_speed= 50)
            
            # Complete Mission
            await motor.run_for_degrees (port.E, 225, 200)
            
            # Unmesh gears
            await rotate (-5, base_speed=1250)
            
            # Back farther away from mission model
            await move (-7, base_speed= 1250)
            
            # Rotate towards home
            await rotate (-90, base_speed=1250)
            
            # Drive home
            await move (-80, base_speed=1250, deceleration_input = 10000)
        
            # Final Step: Stop all motors
            motor_pair.stop(motor_pair.PAIR_1)

runloop.run(main())

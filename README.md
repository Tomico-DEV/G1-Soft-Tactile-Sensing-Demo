# G1 Neck and Tactile Sensing Demo
Hardware: Dynamixel Head (TWIST2 Neck) and tactile sensor.

The tactile sensor should communicate via serial and send zeros
on standby and a one when a touch event occurs.

Modify config.json for serial port settings.

Depends on DynamixelSDK, numpy, and pytweening.

Entry point is located in `g1_soft_tactile_sensing.py`

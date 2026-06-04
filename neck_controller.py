from dynamixel_easy_sdk import Connector, Motor, OperatingMode
from typing import cast
import numpy as np

class NeckController:
    """Controller for TWIST2 Neck."""

    def __init__(
        self,
        device_name: str,
        baudrate: int,
        yaw_id: int,
        yaw_center: int,
        yaw_range: tuple[int, int],
        yaw_ratio: float,
        pitch_id: int,
        pitch_center: int,
        pitch_range: tuple[int, int],
        pitch_ratio: float,
        resolution: int
    ) -> None:
        """
        Initialize controller.

        :param str device_name: Name of port/device to connect to
        :param int baudrate: Baudate of port/device
        :param int yaw_id: ID of yaw motor
        :param int yaw_center: Center position of yaw motor
        :param tuple[int, int] yaw_range: Range of yaw motor
        :param float yaw_ratio: Gear ratio of yaw motor to yaw link
        :param int pitch_id: ID of pitch motor
        :param int pitch_center: Center position of pitch motor
        :param tuple[int, int] pitch_range: Range of pitch motor position
        :param float pitch_ratio: Gear ratio of pitch motor to pitch link
        :param int resolution: Resolution of motor
        """

        self.yaw_id: int = yaw_id
        self.pitch_id: int = pitch_id
        self.yaw_center: int = yaw_center
        self.yaw_range: tuple[int, int] = yaw_range
        self.pitch_center: int = pitch_center
        self.pitch_range: tuple[int, int] = pitch_range
        self.yaw_ratio: float = yaw_ratio
        self.pitch_ratio: float = pitch_ratio
        self.rad2int: float = resolution / (2 * np.pi)

        self.connector: Connector = Connector(device_name, baudrate)
        self.yaw_motor: Motor = self.connector.createMotor(yaw_id)
        self.pitch_motor: Motor = self.connector.createMotor(pitch_id)

        self.init_motors()

    def init_motors(self):
        """Initialize motors."""
        print('Initializing motors')
        # init yaw motor
        self.yaw_motor.disableTorque()
        self.yaw_motor.setOperatingMode(OperatingMode.POSITION)
        self.yaw_motor.enableTorque()
        self.yaw_motor.LEDOn()

        # init pitch motor
        self.pitch_motor.disableTorque()
        self.pitch_motor.setOperatingMode(OperatingMode.POSITION)
        self.pitch_motor.enableTorque()
        self.pitch_motor.LEDOn()

    def yawrad2int(self, yaw: float) -> int:
        """Map yaw angle to Dynamixel position."""
        pos = cast(int,
            np.clip(
                self.yaw_center + round(yaw * self.yaw_ratio * self.rad2int),
                *self.yaw_range,
            ))

        return pos

    def pitchrad2int(self, pitch: float) -> int:
        """Map pitch angle to Dynamixel position."""
        pos = cast(int,
            np.clip(
                self.pitch_center + round(pitch * self.pitch_ratio * self.rad2int),
                *self.pitch_range,
            ))

        return pos

    def set_pos(self, yaw: float, pitch: float):
        """Send neck position to Dynamixels."""
        yaw_int = self.yawrad2int(yaw)
        pitch_int = self.pitchrad2int(pitch)

        self.yaw_motor.setGoalPosition(yaw_int)
        self.pitch_motor.setGoalPosition(pitch_int)

    def deinit_motors(self):
        """Safely deactivate motors."""
        print('Turning off motors')

        self.yaw_motor.disableTorque()
        self.yaw_motor.LEDOff()

        self.pitch_motor.disableTorque()
        self.pitch_motor.LEDOff()

        print('Motors are now off')

    def close(self):
        """Close controller and clean up resources."""
        self.deinit_motors()
        self.connector.closePort()

    def __del__(self):
        """Ensure resources are released when controller is deleted."""
        self.close()


"""
Driver for tactile sensor

Arduino/microcontroller should provide a 1 or a 0 on serial
to indicate a touch or no touch
"""

from serial import Serial

class TactileSensor:
    def __init__(
        self,
        device: str,
        baudrate: int,
        timeout_secs: float
    ):
        """
        Create a new TactileSensor object

        :param str device: Name of port/device the arduino is connected to
        :param int baudrate: Baudrate of port/device
        :param float timeout_secs: Read timeout in seconds
        """

        self.device: Serial = Serial(device, baudrate, timeout=timeout_secs)

    def is_touched(self) -> bool:
        """Get sensor status."""
        raw_input = self.device.read_all()
        self.device.reset_input_buffer()

        if raw_input is None:
            print('Error! Could not read from serial!')
            return False

        assert raw_input is not None
        str_input = raw_input.decode('utf-8', errors='ignore')

        # Remove all whitespace
        filtered_input = str_input.translate({ord(i): None for i in '0\n\r'})

        return filtered_input == '1'

    def close(self):
        """Release resources."""
        self.device.close()

    def __del__(self):
        """Deinit object."""
        self.close()

"""
Soft tactile sensing demo for G1
"""

import json
import time
import numpy as np
from typing import Literal
from pytweening import easeInOutCubic

from neck_controller import NeckController
from tactile_sensor import TactileSensor


with open('config.json', 'r') as file:
    config = json.load(file)

sensor_config = config['sensor']
sensor = TactileSensor(
    sensor_config['device_name'],
    sensor_config['baudrate'],
    sensor_config['timeout'])

neck_config = config['neck']
head = NeckController(
    device_name=neck_config['device_name'],
    baudrate=neck_config['baudrate'],
    yaw_id=neck_config['yaw_id'],
    yaw_center=neck_config['yaw_center'],
    yaw_range=(neck_config['yaw_min'], neck_config['yaw_max']),
    yaw_ratio=neck_config['yaw_ratio'],
    pitch_id=neck_config['pitch_id'],
    pitch_center=neck_config['pitch_center'],
    pitch_range=(neck_config['pitch_min'], neck_config['pitch_max']),
    pitch_ratio=neck_config['pitch_ratio'],
    resolution=neck_config['resolution']
)

# set head starting position
start_pos = np.array([np.pi / 6, np.pi / 12])
end_pos = np.array([-np.pi / 2.3, -np.pi / 6])

touched = False
tween_time = 0.0
wait_timer = 0.0
wait_timelim = 2.0
dt = 0.005

state: Literal['look', 'wait', 'home'] = 'look'

head.set_pos(*start_pos)

while True:
    try:
        touched = touched or sensor.is_touched()

        match state:
            case 'look':
                if touched:
                    ease = easeInOutCubic(tween_time)
                    print(f'Turning {state}: {ease}')

                    match state:
                        case 'look':
                            cur_pos = start_pos * (1.0 - ease) + end_pos * ease

                    head.set_pos(*cur_pos)
                    tween_time += dt * 10

                    if tween_time > 1:
                        touched = False
                        tween_time = 0

                        state = 'wait'

            case 'wait':
                wait_timer += dt
                print(f'Waiting: {wait_timer}')
                if touched:
                    wait_timer = 0

                if wait_timer > wait_timelim:
                    state = 'home'
                    wait_timer = 0

            case 'home':
                ease = easeInOutCubic(tween_time)
                cur_pos = start_pos * ease + end_pos * (1.0 - ease)
                head.set_pos(*cur_pos)
                tween_time += dt * 10

                if tween_time > 1:
                    tween_time = 0

                    state = 'look'

        time.sleep(dt)
    except KeyboardInterrupt:
        print('Exiting')
        head.set_pos(0, np.pi / 3)
        break

time.sleep(1)  # allow for head to return to safe position
sensor.close()
head.close()

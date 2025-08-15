#!/usr/bin/env python3
"""
test_start_position.py

Verify the "Going to start position" logic in run_env.py:
- Compute start_pos = agent.act(env.get_obs())
- Compute abs_deltas = |start_pos - current_joints|
- Print per-joint deltas and identify any that exceed the threshold (0.8 rad)

Usage:
    python test_start_position.py \
      --hostname 127.0.0.1 \
      --robot-port 6001 \
      --gello-port /dev/serial/by-id/usb-FTDI_USB__-__Serial_Converter_FTA2U19X-if00-port0 \
      --start-joints 0 0 -1.571 3.142 0 3.142 0 0
"""

import tyro
from dataclasses import dataclass
from typing import Tuple
import numpy as np

from gello.zmq_core.robot_node import ZMQClientRobot
from gello.env import RobotEnv
from gello.agents.gello_agent import GelloAgent

@dataclass
class Args:
    hostname: str = "127.0.0.1"
    robot_port: int = 6001
    gello_port: str = "/dev/serial/by-id/usb-FTDI_USB__-__Serial_Converter_FTA2U19X-if00-port0"
    start_joints: Tuple[float, ...] = (0, 0, -1.571, 3.142, 0, 3.142, 0, 0)
    threshold: float = 5  # radians

def main(args: Args):
    # 1) Connect to sim and wrap in RobotEnv
    client = ZMQClientRobot(port=args.robot_port, host=args.hostname)
    env = RobotEnv(client, control_rate_hz=100, camera_dict={})
    
    # 2) Read current joint positions
    obs = env.get_obs()
    current_joints = obs["joint_positions"]
    print("Current joints:", current_joints)
    
    # 3) Instantiate agent with provided start_joints
    start_j_arr = np.array(args.start_joints, dtype=float)
    agent = GelloAgent(port=args.gello_port, start_joints=start_j_arr)
    
    # 4) Compute agent's start position
    start_pos = agent.act(obs)
    print("Agent start_pos:", start_pos)
    
    # 5) Compute deltas and check threshold
    abs_deltas = np.abs(start_pos - current_joints)
    print("Absolute deltas:", abs_deltas)
    
    # Identify joints exceeding threshold
    exceed = abs_deltas > args.threshold
    print("Exceed threshold (>{} rad):".format(args.threshold), exceed)
    if exceed.any():
        print("Joints needing large move:", np.where(exceed)[0])
    else:
        print("All joint moves within threshold.")
    
if __name__ == "__main__":
    main(tyro.cli(Args))

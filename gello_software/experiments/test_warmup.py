#!/usr/bin/env python3
"""
test_warmup.py

Verify the warm-up "25 small steps" logic from run_env.py:
- After passing the "Going to start position" check, perform 25 steps
  converging from current_joints to start_pos in small increments.
- Print per-step current, target, and post-step joint positions.

Usage:
    python test_warmup.py \
      --hostname 127.0.0.1 \
      --robot-port 6001 \
      --gello-port /dev/serial/by-id/usb-FTDI_USB__-__Serial_Converter_FTA2U19X-if00-port0 \
      --start-joints 0 0 -1.571 3.142 0 3.142 0 0 \
      --steps 25
"""

import tyro
from dataclasses import dataclass
from typing import Tuple
import numpy as np
import time

from gello.zmq_core.robot_node import ZMQClientRobot
from gello.env import RobotEnv
from gello.agents.gello_agent import GelloAgent

@dataclass
class Args:
    hostname: str = "127.0.0.1"
    robot_port: int = 6001
    gello_port: str = "/dev/serial/by-id/usb-FTDI_USB__-__Serial_Converter_FTA2U19X-if00-port0"
    # 7 axes + gripper
    start_joints: Tuple[float, ...] = (0, 0, -1.571, 3.142, 0, 3.142, 0, 0)
    steps: int = 100
    max_step: float = 0.05  # max rad per step

def main(args: Args):
    # 1) Connect and create env
    client = ZMQClientRobot(port=args.robot_port, host=args.hostname)
    env = RobotEnv(client, control_rate_hz=100, camera_dict={})

    # 2) Get initial observation
    obs = env.get_obs()
    current_joints = obs["joint_positions"]
    print("Initial sim joints:", np.round(current_joints, 4))

    # 3) Instantiate agent
    start_j_arr = np.array(args.start_joints, dtype=float)
    agent = GelloAgent(port=args.gello_port, start_joints=start_j_arr)

    # 4) Compute start_pos
    start_pos = agent.act(obs)
    print("Target start_pos   :", np.round(start_pos, 4))

    # 5) Warm-up small steps
    max_delta = args.max_step
    deltas = start_pos - current_joints
    max_joint_delta = np.abs(deltas).max()
    n_steps = min(int(max_joint_delta / max_delta), args.steps)
    print(f"Performing {n_steps} warm-up steps (max delta {max_delta} rad)")

    for i, joint_array in enumerate(np.linspace(current_joints, start_pos, n_steps), start=1):
        # Send this intermediate command
        print(f"Step {i}: command={np.round(joint_array,4)}")
        env.step(joint_array)
        obs2 = env.get_obs()
        print(f"         after step: {np.round(obs2['joint_positions'],4)}")
        time.sleep(0.01)  # small delay

if __name__ == "__main__":
    main(tyro.cli(Args))

#!/usr/bin/env python3
"""
test_agent_act.py

Verify that GelloAgent.act() produces a control command matching the environment's DOF.
Usage:
    python test_agent_act.py \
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
    # 7 axes + gripper
    start_joints: Tuple[float, ...] = (0, 0, -1.571, 3.142, 0, 3.142, 0, 0)

def main(args: Args):
    # 1) Connect to sim and create env
    client = ZMQClientRobot(port=args.robot_port, host=args.hostname)
    env = RobotEnv(client, control_rate_hz=100, camera_dict={})

    # 2) Get observation
    obs = env.get_obs()
    joints = obs["joint_positions"]
    print("Environment joint_positions:", joints, "shape:", joints.shape)

    # 3) Instantiate agent
    start_joints_arr = np.array(args.start_joints, dtype=float)
    agent = GelloAgent(
        port=args.gello_port,
        start_joints=start_joints_arr,
    )

    # 4) Produce control command
    command = agent.act(obs)
    print("Agent.act output:", command, "shape:", command.shape)

    # 5) Sanity check dimensions
    assert command.shape == joints.shape, (
        f"Mismatch: command shape {command.shape} vs env shape {joints.shape}"
    )

if __name__ == "__main__":
    main(tyro.cli(Args))

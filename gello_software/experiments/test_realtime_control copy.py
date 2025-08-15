#!/usr/bin/env python3
"""
test_realtime_control.py

Continuously read the controller's joint angles via GelloAgent.act() 
and apply them to the sim_xarm environment. Print environment response.

Usage:
    python test_realtime_control.py \
      --hostname 127.0.0.1 \
      --robot-port 6001 \
      --gello-port /dev/serial/by-id/usb-FTDI_USB__-__Serial_Converter_FTA2U19X-if00-port0 \
      --duration 30 \       # seconds to run
      --hz 100             # control rate
"""

import time
from dataclasses import dataclass
from typing import Tuple

import numpy as np
import tyro

from gello.zmq_core.robot_node import ZMQClientRobot
from gello.env import RobotEnv
from gello.agents.gello_agent import GelloAgent

@dataclass
class Args:
    hostname: str = "127.0.0.1"
    robot_port: int = 6001
    gello_port: str = "/dev/serial/by-id/usb-FTDI_USB__-__Serial_Converter_FTA2U19X-if00-port0"
    start_joints: Tuple[float, ...] = (0, 0, -1.571, 3.142, 0, 3.142, 0, 0)
    duration: float = 300.0  # seconds to run
    hz: int = 100           # control loop frequency

def main(args: Args):
    # 1) Connect to sim and create environment
    client = ZMQClientRobot(port=args.robot_port, host=args.hostname)
    env = RobotEnv(client, control_rate_hz=args.hz, camera_dict={})
    
    # 2) Instantiate agent and warmup to start position
    start_j_arr = np.array(args.start_joints, dtype=float)
    agent = GelloAgent(port=args.gello_port, start_joints=start_j_arr)
    obs = env.get_obs()
    # Warmup as in run_env.py (100 steps)
    current_j = obs["joint_positions"]
    deltas = start_j_arr - current_j
    max_delta = np.abs(deltas).max()
    steps = min(int(max_delta / 0.01), 100)
    print(f"Warmup: {steps} steps from {current_j} to {start_j_arr}")
    for jnt in np.linspace(current_j, start_j_arr, steps):
        env.step(jnt)
        time.sleep(1.0/args.hz)
    
    print("Entering real-time control loop... Move your controller now.")
    start_time = time.time()
    rate = 1.0 / args.hz
    while time.time() - start_time < args.duration:
        t0 = time.time()
        obs = env.get_obs()
        current_j = obs["joint_positions"]
        # 3) Get controller command
        command = agent.act(obs)
        # 4) Apply command
        env.step(command)
        # 5) Print a summary
        print(f"t={time.time()-start_time:.2f}s, env_pos={np.round(current_j,3)}, cmd={np.round(command,3)}")
        # 6) Sleep to maintain loop rate
        dt = time.time() - t0
        if dt < rate:
            time.sleep(rate - dt)

if __name__ == "__main__":
    main(tyro.cli(Args))

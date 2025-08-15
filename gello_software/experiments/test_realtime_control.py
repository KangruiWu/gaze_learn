# File: test_realtime_control.py
#!/usr/bin/env python3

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
    # 1) Connect and build env
    client = ZMQClientRobot(port=args.robot_port, host=args.hostname)
    env = RobotEnv(client, control_rate_hz=args.hz, camera_dict={})

    # 2) Warmup to start_joints
    start_arr = np.array(args.start_joints, dtype=float)
    agent = GelloAgent(port=args.gello_port, start_joints=start_arr)
    obs = env.get_obs()
    current = obs["joint_positions"]
    deltas = start_arr - current
    steps = min(int(np.abs(deltas).max() / 0.01), 100)
    print(f"Warmup: {steps} steps from {current} to {start_arr}")
    for j in np.linspace(current, start_arr, steps):
        env.step(j)
        time.sleep(1.0/args.hz)

    print("Entering real-time control loop...")
    start_time = time.time()
    rate = 1.0 / args.hz
    while time.time() - start_time < args.duration:
        t0 = time.time()
        obs = env.get_obs()
        pos = obs["joint_positions"]
        cmd = agent.act(obs)
        env.step(cmd)
        print(f"t={time.time()-start_time:.2f}s, env_pos={np.round(pos,3)}, cmd={np.round(cmd,3)}")
        dt = time.time() - t0
        if dt < rate:
            time.sleep(rate - dt)

if __name__ == "__main__":
    main(tyro.cli(Args))

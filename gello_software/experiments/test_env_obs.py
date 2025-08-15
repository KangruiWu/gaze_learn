# Creating test_env_obs.py to verify environment observation

script = '''#!/usr/bin/env python3
"""
test_env_obs.py

Verify that RobotEnv.get_obs() returns a valid observation dict,
and print out keys and joint positions.
Usage:
    python test_env_obs.py --hostname 127.0.0.1 --robot-port 6001
"""

import tyro
from dataclasses import dataclass
from typing import Dict, Any
from gello.zmq_core.robot_node import ZMQClientRobot
from gello.env import RobotEnv

@dataclass
class Args:
    hostname: str = "127.0.0.1"
    robot_port: int = 6001
    hz: int = 100

def main(args: Args):
    # 1) Create a ZMQ client and RobotEnv
    client = ZMQClientRobot(port=args.robot_port, host=args.hostname)
    env = RobotEnv(client, control_rate_hz=args.hz, camera_dict={})
    
    # 2) Get an observation
    obs: Dict[str, Any] = env.get_obs()
    
    # 3) Print observation keys and joint positions
    print("Observation keys:", list(obs.keys()))
    joints = obs.get("joint_positions", None)
    print("Joint positions (length={}):".format(len(joints) if joints is not None else 0))
    print(joints)

if __name__ == "__main__":
    main(tyro.cli(Args))
'''

with open("test_zmq.py", "w") as f:
    f.write(script)

print("✅ Generated test_env_obs.py")

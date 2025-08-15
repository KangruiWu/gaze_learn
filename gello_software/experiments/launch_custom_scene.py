#!/usr/bin/env python3
"""
launch_custom_scene.py

启动自定义 MuJoCo 场景（包含桌子、七巧板和 xArm7）并开启 ZMQ 机器人服务，
以供 Gello 客户端脚本（如 test_realtime_control.py）连接进行实时遥操作。

Usage:
    python launch_custom_scene.py \
      --scene-xml path/to/table_with_tangram_xarm7.xml \
      --hostname 127.0.0.1 \
      --robot-port 6001 \
      --hz 100

然后在另一个终端运行：
    python test_realtime_control.py \
      --hostname 127.0.0.1 \
      --robot-port 6001 \
      --gello-port /dev/serial/by-id/… \
      --duration 30 \
      --hz 100
"""

import tyro
from gello.robots.sim_robot import MujocoRobotServer
from dataclasses import dataclass

@dataclass
class Args:
    # 自定义场景 XML 文件路径（绝对或相对路径）
    scene_xml: str
    # ZMQ 服务监听地址
    hostname: str = "127.0.0.1"
    # ZMQ 服务端口，与客户端 --robot-port 保持一致
    robot_port: int = 6001
    # 控制频率（Hz）
    hz: int = 100
    # 是否以无头模式运行（不显示 GUI）
    headless: bool = False

def main(args: Args):
    # 1) 创建并启动 MuJoCo 服务器，加载用户自定义场景
    server = MujocoRobotServer(
        mjcf_config=args.scene_xml,
        host=args.hostname,
        port=args.robot_port,
        control_rate_hz=args.hz,
        headless=args.headless,
    )
    print(f"Launching Mujoco with scene: {args.scene_xml}")
    print(f"ZMQ server listening on {args.hostname}:{args.robot_port}, control rate {args.hz}Hz")
    # 2) 运行服务器（阻塞调用，直到程序退出）
    server.run()

if __name__ == "__main__":
    main(tyro.cli(Args))

# File: launch_robot_server.py
#!/usr/bin/env python3

import os
import re
import tempfile
from dataclasses import dataclass
from pathlib import Path

import tyro

from gello.robots.robot import BimanualRobot, PrintRobot
from gello.zmq_core.robot_node import ZMQServerRobot

@dataclass
class Args:
    # 选择 sim_xarm 即加载自定义场景
    robot: str = "sim_xarm"
    robot_port: int = 6001
    hostname: str = "127.0.0.1"
    robot_ip: str = "192.168.1.10"
    # 指向原始场景 XML（含 keyframe 与相对 mesh 路径）
    scene_xml: str = ""

def strip_keyframes(xml: str) -> str:
    """删除所有 <keyframe>…</keyframe> 块"""
    return re.sub(r'<keyframe[\s\S]*?</keyframe>', '', xml, flags=re.IGNORECASE)

def prepare_scene(orig_path: Path) -> Path:
    """
    1. 读取原始 XML，删除 keyframe
    2. 把相对路径 file="...“ 转为绝对路径
    3. 写入临时文件并返回路径
    """
    raw = orig_path.read_text(encoding='utf-8')
    no_key = strip_keyframes(raw)

    orig_dir = orig_path.parent
    def fix_file(m: re.Match) -> str:
        rel = m.group(1)
        # 如果已经是绝对路径或 URL，就不改
        if os.path.isabs(rel) or "://" in rel:
            return m.group(0)
        # 否则拼成指向原始场景目录下的绝对路径
        abs_path = orig_dir / rel.lstrip("./")
        return f'file="{abs_path}"'

    fixed = re.sub(r'file="([^"]+)"', fix_file, no_key)

    # 写入临时文件
    tf = tempfile.NamedTemporaryFile(mode='w', suffix='.xml', delete=False, encoding='utf-8')
    tf.write(fixed)
    tf.flush()
    return Path(tf.name)

def launch_robot_server(args: Args):
    port = args.robot_port

    if args.robot == "sim_xarm":
        from gello.robots.sim_robot import MujocoRobotServer

        if args.scene_xml:
            orig = Path(args.scene_xml)
            if not orig.is_file():
                raise FileNotFoundError(f"指定的场景文件不存在: {orig}")
            xml_path = prepare_scene(orig)
        else:
            # 回退到 menagerie 自带的模型
            MEN = Path(__file__).parent.parent / "third_party" / "mujoco_menagerie"
            xml_path = MEN / "ufactory_xarm7" / "xarm7.xml"

        server = MujocoRobotServer(
            xml_path=xml_path,
            gripper_xml_path=None,
            port=port,
            host=args.hostname
        )
        server.serve()

    elif args.robot == "sim_ur":
        from gello.robots.sim_robot import MujocoRobotServer
        MEN = Path(__file__).parent.parent / "third_party" / "mujoco_menagerie"
        xml = MEN / "universal_robots_ur5e" / "ur5e.xml"
        grip = MEN / "robotiq_2f85" / "2f85.xml"
        server = MujocoRobotServer(xml_path=xml, gripper_xml_path=grip,
                                  port=port, host=args.hostname)
        server.serve()

    elif args.robot == "sim_panda":
        from gello.robots.sim_robot import MujocoRobotServer
        MEN = Path(__file__).parent.parent / "third_party" / "mujoco_menagerie"
        xml = MEN / "franka_emika_panda" / "panda.xml"
        server = MujocoRobotServer(xml_path=xml, gripper_xml_path=None,
                                  port=port, host=args.hostname)
        server.serve()

    else:
        # 硬件或打印模式
        if args.robot == "xarm":
            from gello.robots.xarm_robot import XArmRobot
            robot = XArmRobot(ip=args.robot_ip)
        elif args.robot == "ur":
            from gello.robots.ur import URRobot
            robot = URRobot(robot_ip=args.robot_ip)
        elif args.robot == "panda":
            from gello.robots.panda import PandaRobot
            robot = PandaRobot(robot_ip=args.robot_ip)
        elif args.robot == "bimanual_ur":
            from gello.robots.ur import URRobot
            left  = URRobot(robot_ip="192.168.2.10")
            right = URRobot(robot_ip="192.168.1.10")
            robot = BimanualRobot(left, right)
        elif args.robot in ("none", "print"):
            robot = PrintRobot(8)
        else:
            raise NotImplementedError(
                f"Robot {args.robot} 未实现；可选: sim_xarm, sim_ur, sim_panda, xarm, ur, panda, bimanual_ur, none"
            )

        server = ZMQServerRobot(robot, port=port, host=args.hostname)
        print(f"Starting robot server on port {port}")
        server.serve()

def main(args: Args):
    launch_robot_server(args)

if __name__ == "__main__":
    main(tyro.cli(Args))

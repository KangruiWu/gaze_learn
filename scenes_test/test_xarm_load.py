#!/usr/bin/env python3
"""
test_xarm7_viewer.py
用途: 直接加载 xArm7 模型并打开渲染窗口持续模拟。

依赖:
    pip install mujoco mujoco-viewer
"""

import os
import argparse
import mujoco
from mujoco import viewer
import numpy as np

DEFAULT_MODEL = "/home/krw517/krw_project/third_party/mujoco_menagerie/ufactory_xarm7/xarm7.xml"

def print_model_info(model: mujoco.MjModel):
    print("===== Model Info =====")
    print("nq (DOF coords):", model.nq)
    print("nv (velocities):", model.nv)
    print("na (actuator internals):", model.na)
    print("njnt (joints):", model.njnt)
    print("nbody:", model.nbody)
    print("ngeom:", model.ngeom)
    # 列出转动关节名称
    print("Joints:")
    for j in range(model.njnt):
        name = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_JOINT, j)
        joint_type = model.jnt_type[j]
        if name:
            print(f"  {j:2d}  {name:20s}  type={joint_type}")
    print("======================")

def main(xml_path: str, realtime: bool):
    if not os.path.isfile(xml_path):
        raise FileNotFoundError(f"模型文件不存在: {xml_path}")

    print(f"Loading model from: {xml_path}")
    model = mujoco.MjModel.from_xml_path(xml_path)
    data = mujoco.MjData(model)
    print_model_info(model)

    # 可选：设置初始关节角（示例）
    # 示例：把所有关节设置为 0.0
    data.qpos[:] = 0.0
    mujoco.mj_forward(model, data)

    with viewer.launch_passive(model, data) as v:
        print("Viewer launched. 关闭窗口或 Ctrl+C 退出。")
        # 可以调高摄像机
        if v.cam is not None:
            v.cam.distance *= 1.2  # 拉远一些

        # 主循环
        while v.is_running():
            # 如果需要实时同步
            mujoco.mj_step(model, data)

            if realtime:
                v.sync()  # 与显示刷新同步 (passive 模式)
            else:
                # 非实时：手动控制步数
                for _ in range(5):  # 多步快速推进
                    mujoco.mj_step(model, data)
                v.sync()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MuJoCo xArm7 viewer test")
    parser.add_argument("--model", "-m", default=DEFAULT_MODEL, help="xarm7.xml 路径")
    parser.add_argument("--no-realtime", action="store_true", help="关闭实时同步，加快仿真")
    args = parser.parse_args()
    main(args.model, realtime=not args.no_realtime)

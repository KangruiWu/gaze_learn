#!/usr/bin/env python3
"""
test_viewer_keep_key.py

- 读取整合场景 XML
- 保留文件中的 <keyframe>，以应用你修改的 xArm7 初始姿态
- 使用 mujoco 创建模型并启动 viewer
"""

import os
import argparse
import mujoco
from mujoco import viewer   # pip install mujoco-viewer

THIS = os.path.dirname(__file__)
DEFAULT_MODEL = os.path.join(THIS, "table_with_tangram_xarm7.xml")

def main(xml_path: str, realtime: bool):
    if not os.path.isfile(xml_path):
        raise FileNotFoundError(f"模型文件不存在: {xml_path}")

    # 1) 直接读取 XML，保留 <keyframe>
    raw = open(xml_path, "r", encoding="utf-8").read()

    # 2) 写入临时文件，以便 MjModel.from_xml_path 正确处理 include
    tmp_path = os.path.join(THIS, "_tmp_with_key.xml")
    with open(tmp_path, "w", encoding="utf-8") as f:
        f.write(raw)

    try:
        # 3) 加载模型
        m = mujoco.MjModel.from_xml_path(tmp_path)
    finally:
        os.remove(tmp_path)

    # 4) 创建仿真数据并前向一步，应用 keyframe 中的初始状态
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)

    # 5) 启动被动 viewer
    with viewer.launch_passive(m, d) as v:
        print("viewer launched (Esc 退出)")
        if v.cam:
            v.cam.distance *= 1.2
        while v.is_running():
            mujoco.mj_step(m, d)
            v.sync() if realtime else v.sync()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="加载含 <keyframe> 的场景并应用 xArm7 初始姿态"
    )
    parser.add_argument(
        "-m", "--model",
        default=DEFAULT_MODEL,
        help="场景 XML 路径（默认：table_with_tangram_xarm7.xml）"
    )
    parser.add_argument(
        "--no-realtime",
        action="store_true",
        help="非实时渲染（不锁定帧率）"
    )
    args = parser.parse_args()

    main(args.model, realtime=not args.no_realtime)

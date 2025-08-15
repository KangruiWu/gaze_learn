#!/usr/bin/env python3
"""
test_viewer_nokey.py
- 读取整合场景 XML
- 在内存中删除所有 <keyframe> ... </keyframe> 块
- 再用 mujoco 创建模型
这样完全不用改 xarm7.xml，也不会再报 "invalid qpos size".
"""

import os, re, argparse, mujoco
from mujoco import viewer   # pip install mujoco-viewer

THIS = os.path.dirname(__file__)
DEFAULT_MODEL = os.path.join(THIS, "table_with_tangram_xarm7.xml")

def strip_keyframe(xml_text: str) -> str:
    """删除 <keyframe>...</keyframe>，支持跨行"""
    return re.sub(r'<keyframe[\s\S]*?</keyframe>', '', xml_text, flags=re.IGNORECASE)

def main(xml_path: str, realtime: bool):
    if not os.path.isfile(xml_path):
        raise FileNotFoundError(xml_path)

    raw = open(xml_path, "r", encoding="utf-8").read()
    xml_no_key = strip_keyframe(raw)

    # MuJoCo 需要临时文件才能 include 子文件；写到同目录 hidden 文件
    tmp_path = os.path.join(THIS, "_tmp_nokey.xml")
    with open(tmp_path, "w", encoding="utf-8") as f:
        f.write(xml_no_key)

    try:
        m = mujoco.MjModel.from_xml_path(tmp_path)
    finally:
        os.remove(tmp_path)

    d = mujoco.MjData(m); mujoco.mj_forward(m, d)

    with viewer.launch_passive(m, d) as v:
        print("viewer launched  (Esc 退出)")
        if v.cam: v.cam.distance *= 1.2 
        while v.is_running():
            mujoco.mj_step(m, d)
            v.sync() if realtime else v.sync()

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("-m", "--model", default=DEFAULT_MODEL,
                    help="主场景 XML（默认 table_with_tangram_xarm7.xml）")
    ap.add_argument("--no-realtime", action="store_true")
    args = ap.parse_args()
    main(args.model, realtime=not args.no_realtime)

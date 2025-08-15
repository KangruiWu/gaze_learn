#!/usr/bin/env python3
# File: launch_scene_server.py

import re
import tempfile
from pathlib import Path

from gello.robots.sim_robot import MujocoRobotServer

ORIG_XML = Path(__file__).parent / "scenes" / "table_with_tangram_xarm7.xml"

def strip_keyframe(xml_text: str) -> str:
    """删除所有 <keyframe>...</keyframe> 块（支持跨行）"""
    return re.sub(r'<keyframe[\s\S]*?</keyframe>', '', xml_text, flags=re.IGNORECASE)

def patch_mesh_paths(xml_text: str) -> str:
    pattern = re.compile(r'file="\s*\.?/([^"/]+\.obj)"')
    return pattern.sub(r'file="meshes_tangram/\1"', xml_text)

def ensure_top_level_freejoint(xml_text: str) -> str:
    """确保自由关节只用于顶层元素"""
    # 方案1：简单移除所有自由关节
    # return re.sub(r'<freejoint\s*/>', '', xml_text)
    
    # 方案2：修正自由关节位置（推荐）
    # 添加顶层的自由关节并移除原有的
    pattern = r'(<body[^>]+name="([^"]+)"[^>]*>)([\s\S]*?<freejoint\s*/>)'
    return re.sub(pattern, r'\1<freejoint name="\2_freejoint"/>\3', xml_text)

def prepare_xml() -> Path:
    raw = ORIG_XML.read_text(encoding="utf-8")
    patched = patch_mesh_paths(raw)
    
    # 先处理自由关节问题
    cleaned = ensure_top_level_freejoint(patched)
    
    # 再移除关键帧
    cleaned = strip_keyframe(cleaned)

    temp = tempfile.NamedTemporaryFile(
        mode="w", suffix=".xml", delete=False, encoding="utf-8",
        dir=str(ORIG_XML.parent))
    temp.write(cleaned)
    temp.flush()
    return Path(temp.name)

def main():
    if not ORIG_XML.exists():
        raise FileNotFoundError(f"找不到场景文件：{ORIG_XML}")

    fixed_xml = prepare_xml()
    print(f"Using patched scene: {fixed_xml}")

    server = MujocoRobotServer(
        xml_path=str(fixed_xml),
        gripper_xml_path=None,
        port=6001,
        host="127.0.0.1"
    )
    print("Server running on zmq://127.0.0.1:6001")
    server.serve()

if __name__ == "__main__":
    main()
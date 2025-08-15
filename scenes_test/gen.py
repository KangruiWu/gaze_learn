#!/usr/bin/env python3
"""
gen.py

生成一个合并的 tangram_rack.obj 网格文件，
用于 MuJoCo 场景中加载整体容纳框架 mesh。
"""

import os
import numpy as np

def make_box(center, size):
    """
    生成一个轴对齐 box 的 8 顶点与 12 三角面片（两面共 6 四边形）。
    center: (x, y, z) 中心坐标
    size:   (sx, sy, sz) 半尺寸
    返回 verts (N×3), faces (M×3)
    """
    cx, cy, cz = center
    sx, sy, sz = size
    # 顶点
    verts = np.array([
        [cx-sx, cy-sy, cz-sz],
        [cx+sx, cy-sy, cz-sz],
        [cx+sx, cy+sy, cz-sz],
        [cx-sx, cy+sy, cz-sz],
        [cx-sx, cy-sy, cz+sz],
        [cx+sx, cy-sy, cz+sz],
        [cx+sx, cy+sy, cz+sz],
        [cx-sx, cy+sy, cz+sz],
    ], dtype=float)
    # 面片（三角形索引）
    faces = np.array([
        [0,1,2], [0,2,3],    # bottom
        [4,7,6], [4,6,5],    # top
        [0,4,5], [0,5,1],    # front
        [1,5,6], [1,6,2],    # right
        [2,6,7], [2,7,3],    # back
        [3,7,4], [3,4,0],    # left
    ], dtype=int)
    return verts, faces

def write_obj(path, verts, faces):
    """
    将顶点与面写入 OBJ 文件。
    verts: N×3 数组
    faces: M×3 数组，0-based 索引
    """
    with open(path, "w") as f:
        for v in verts:
            f.write(f"v {v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n")
        for face in faces:
            # OBJ 格式使用 1-based 索引
            i, j, k = face + 1
            f.write(f"f {i} {j} {k}\n")

def main():
    # 输出路径：脚本同目录下
    THIS = os.path.dirname(__file__)
    mesh_path = os.path.join(THIS, "meshes_tangram_rack.obj")

    # 框架参数
    thickness = 0.005   # 墙厚
    nhalf = 0.10        # 内半边长
    height = 0.05       # 墙高
    offset = nhalf + thickness/2

    # 生成四面墙
    pieces = []
    # 北墙
    verts, faces = make_box(
        center=(0,  offset, height/2),
        size=(nhalf, thickness/2, height/2)
    )
    pieces.append((verts, faces))
    # 南墙
    verts, faces = make_box(
        center=(0, -offset, height/2),
        size=(nhalf, thickness/2, height/2)
    )
    pieces.append((verts, faces))
    # 东墙
    verts, faces = make_box(
        center=( offset, 0, height/2),
        size=(thickness/2, nhalf, height/2)
    )
    pieces.append((verts, faces))
    # 西墙
    verts, faces = make_box(
        center=(-offset, 0, height/2),
        size=(thickness/2, nhalf, height/2)
    )
    pieces.append((verts, faces))

    # 合并所有顶点与面
    all_verts = []
    all_faces = []
    vertex_offset = 0
    for verts, faces in pieces:
        all_verts.append(verts)
        all_faces.append(faces + vertex_offset)
        vertex_offset += verts.shape[0]
    all_verts = np.vstack(all_verts)
    all_faces = np.vstack(all_faces)

    # 写 OBJ
    write_obj(mesh_path, all_verts, all_faces)
    print(f"Rack mesh exported to: {mesh_path}")

if __name__ == "__main__":
    main()

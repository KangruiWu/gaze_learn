#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MuJoCo 场景交互测试：
- 同时支持自由体（七巧板等）与 xArm7 关节控制模式。
- GLFW + 原生渲染，不依赖 mujoco.viewer 的主动控制循环。

依赖:
    pip install mujoco glfw numpy

注意:
    - XML_FILE 指向整合场景 (含 <include xarm7.xml>)
    - 不修改你的 xarm7 模型文件，不区分 link_base/base_link 语义。
"""

import os
import sys
import json
import math
from pathlib import Path
import time
import numpy as np
import glfw
import mujoco

# ========== 配置区域 ==========
XML_FILE = "table_tangram_xarm7.xml"   # 你整合好的场景文件名（位于本文件同目录）
LAYOUT_FILE = "layout.json"

OBJECT_MOVE_STEP = 0.01      # 物体平移步
OBJECT_ROT_STEP = math.radians(5)
OBJECT_Z_STEP   = 0.01

JOINT_STEP = 0.02
JOINT_STEP_FAST = 0.1

CAM_SENS_ROT = 0.3
CAM_SENS_MOVE = 0.01
CAM_SENS_ZOOM = 0.05

# ========== Viewer 类 ==========
class Viewer:
    def __init__(self, model: mujoco.MjModel, data: mujoco.MjData):
        self.m = model
        self.d = data

        # GLFW init
        if not glfw.init():
            raise RuntimeError("GLFW 初始化失败")
        glfw.window_hint(glfw.SAMPLES, 4)
        self.window = glfw.create_window(1280, 768, "Scene + xArm7", None, None)
        if not self.window:
            glfw.terminate()
            raise RuntimeError("创建窗口失败")
        glfw.make_context_current(self.window)
        glfw.swap_interval(1)

        # 回调
        glfw.set_key_callback(self.window, self._key_cb)
        glfw.set_cursor_pos_callback(self.window, self._cursor_pos_cb)
        glfw.set_mouse_button_callback(self.window, self._mouse_button_cb)
        glfw.set_scroll_callback(self.window, self._scroll_cb)

        # 渲染上下文
        self.cam = mujoco.MjvCamera()
        self.opt = mujoco.MjvOption()
        mujoco.mjv_defaultCamera(self.cam)
        mujoco.mjv_defaultOption(self.opt)
        self.scene = mujoco.MjvScene(self.m, maxgeom=5000)
        self.ctx = mujoco.MjrContext(self.m, mujoco.mjtFontScale.mjFONTSCALE_150)

        # 相机初始
        self._init_camera()

        # 运行控制
        self.paused = False
        self.last_time = time.time()
        self.mode = 0      # 0=物体模式, 1=关节模式
        self.shift = False

        # 自由体集合（有 free joint 的 body）
        self.free_bodies = self._collect_free_bodies()
        self.selected_obj_idx = 0 if self.free_bodies else -1
        self.init_qpos_snapshot = self.d.qpos.copy()

        # Arm joints
        self.arm_joints = self._collect_arm_joints()
        self.arm_sel = 0 if self.arm_joints else -1

        # 末端 body
        self.ee_body_name = self._find_ee_body()
        self.show_ee = True

        # 鼠标
        self.mouse_pressed = {glfw.MOUSE_BUTTON_LEFT: False,
                              glfw.MOUSE_BUTTON_MIDDLE: False,
                              glfw.MOUSE_BUTTON_RIGHT: False}
        self.last_cursor = None

    # ---------- 收集函数 ----------
    def _collect_free_bodies(self):
        free_bodies = []
        for j in range(self.m.njnt):
            if self.m.jnt_type[j] == mujoco.mjtJoint.mjJNT_FREE:
                body_id = self.m.jnt_bodyid[j]
                name = mujoco.mj_id2name(self.m, mujoco.mjtObj.mjOBJ_BODY, body_id)
                free_bodies.append((body_id, name))
        print("[INFO] Free bodies:", free_bodies)
        return free_bodies

    def _collect_arm_joints(self):
        joints = []
        for j in range(self.m.njnt):
            if self.m.jnt_type[j] == mujoco.mjtJoint.mjJNT_HINGE:
                name = mujoco.mj_id2name(self.m, mujoco.mjtObj.mjOBJ_JOINT, j)
                if name and any(k in name.lower() for k in ["joint", "xarm", "link", "waist", "shoulder", "elbow", "wrist"]):
                    joints.append(j)
        print("[INFO] Arm hinge joints:", [mujoco.mj_id2name(self.m, mujoco.mjtObj.mjOBJ_JOINT, i) for i in joints])
        return joints

    def _find_ee_body(self):
        candidates = ["end_tool", "tool0", "ee_link", "flange", "link7", "tcp"]
        for c in candidates:
            try:
                mujoco.mj_name2id(self.m, mujoco.mjtObj.mjOBJ_BODY, c)
                print("[INFO] 找到末端 body:", c)
                return c
            except Exception:
                pass
        print("[WARN] 未找到末端 body（仅影响位姿显示）")
        return None

    # ---------- 相机 ----------
    def _init_camera(self):
        # 基于模型统计设置
        self.cam.lookat[:] = self.m.stat.center
        self.cam.distance = 2.0 * self.m.stat.extent
        self.cam.elevation = -25
        self.cam.azimuth = 135

    def _move_camera(self, dx, dy, action):
        if action == "ROT":
            self.cam.azimuth -= CAM_SENS_ROT * dx
            self.cam.elevation -= CAM_SENS_ROT * dy
        elif action == "MOVE":
            # 平移 lookat
            forward = self.cam.forward
            right = self.cam.right
            self.cam.lookat[0] += (-dx * right[0] + dy * forward[0]) * CAM_SENS_MOVE
            self.cam.lookat[1] += (-dx * right[1] + dy * forward[1]) * CAM_SENS_MOVE
            self.cam.lookat[2] += (-dx * right[2] + dy * forward[2]) * CAM_SENS_MOVE
        elif action == "ZOOM":
            self.cam.distance *= (1.0 + (dx + dy) * CAM_SENS_ZOOM * 0.01)
            self.cam.distance = max(0.05, self.cam.distance)

    # ---------- 输入回调 ----------
    def _key_cb(self, window, key, scancode, action, mods):
        if action == glfw.PRESS or action == glfw.REPEAT:
            self.shift = mods & glfw.MOD_SHIFT

            # 通用
            if key in [glfw.KEY_ESCAPE, glfw.KEY_Q]:
                glfw.set_window_should_close(self.window, True)
                return
            if key == glfw.KEY_SPACE and action == glfw.PRESS:
                self.paused = not self.paused
                print("[PAUSE]" if self.paused else "[RUN]")
            if key == glfw.KEY_M and action == glfw.PRESS:
                self.mode = 1 - self.mode
                print("[MODE]", "关节模式" if self.mode == 1 else "物体模式")

            # 物体模式
            if self.mode == 0:
                self._handle_object_keys(key, action)
            else:
                self._handle_joint_keys(key, action)

    def _handle_object_keys(self, key, action):
        if not self.free_bodies:
            return
        # 选择自由体
        if glfw.KEY_1 <= key <= glfw.KEY_9:
            idx = key - glfw.KEY_1
            if idx < len(self.free_bodies):
                self.selected_obj_idx = idx
                print(f"[OBJ] 选中 {idx}:{self.free_bodies[idx][1]}")
        # 平移
        if key == glfw.KEY_W:
            self._move_selected(dx=OBJECT_MOVE_STEP, dy=0, dz=0)
        elif key == glfw.KEY_S:
            self._move_selected(dx=-OBJECT_MOVE_STEP, dy=0, dz=0)
        elif key == glfw.KEY_A:
            self._move_selected(dx=0, dy=-OBJECT_MOVE_STEP, dz=0)
        elif key == glfw.KEY_D:
            self._move_selected(dx=0, dy=OBJECT_MOVE_STEP, dz=0)
        elif key == glfw.KEY_R:
            self._move_selected(dx=0, dy=0, dz=OBJECT_Z_STEP)
        elif key == glfw.KEY_F:
            self._move_selected(dx=0, dy=0, dz=-OBJECT_Z_STEP)
        # 旋转(绕自身Z)
        elif key == glfw.KEY_Z:
            self._rot_selected(OBJECT_ROT_STEP)
        elif key == glfw.KEY_X:
            self._rot_selected(-OBJECT_ROT_STEP)
        # 打印 / 保存 / 加载 / 重置
        elif key == glfw.KEY_P:
            self._print_free_body_poses()
        elif key == glfw.KEY_L and action == glfw.PRESS:
            self._save_layout()
        elif key == glfw.KEY_O and action == glfw.PRESS:
            self._load_layout()
        elif key == glfw.KEY_T and action == glfw.PRESS:
            self._reset_free_bodies()

    def _handle_joint_keys(self, key, action):
        if not self.arm_joints:
            return
        # 选关节
        if glfw.KEY_1 <= key <= glfw.KEY_9:
            idx = key - glfw.KEY_1
            if idx < len(self.arm_joints):
                self.arm_sel = idx
                name = mujoco.mj_id2name(self.m, mujoco.mjtObj.mjOBJ_JOINT, self.arm_joints[idx])
                print(f"[Joint] 选 {idx}:{name}")
        # 调整
        elif key in (glfw.KEY_COMMA, glfw.KEY_PERIOD):
            direction = -1 if key == glfw.KEY_COMMA else 1
            step = JOINT_STEP_FAST if self.shift else JOINT_STEP
            self._inc_joint(self.arm_sel, direction * step)
        elif key == glfw.KEY_V and action == glfw.PRESS:
            self._print_joint_states()
        elif key == glfw.KEY_E and action == glfw.PRESS:
            self.show_ee = not self.show_ee
            print("[EE 显示]", self.show_ee)

    def _cursor_pos_cb(self, window, xpos, ypos):
        if self.last_cursor is None:
            self.last_cursor = (xpos, ypos)
            return
        dx = xpos - self.last_cursor[0]
        dy = ypos - self.last_cursor[1]
        self.last_cursor = (xpos, ypos)

        if self.mouse_pressed[glfw.MOUSE_BUTTON_LEFT]:
            self._move_camera(dx, dy, "ROT")
        elif self.mouse_pressed[glfw.MOUSE_BUTTON_MIDDLE]:
            self._move_camera(dx, dy, "MOVE")
        elif self.mouse_pressed[glfw.MOUSE_BUTTON_RIGHT]:
            self._move_camera(dx, dy, "ZOOM")

    def _mouse_button_cb(self, window, button, action, mods):
        if button in self.mouse_pressed:
            self.mouse_pressed[button] = (action == glfw.PRESS)
        if action == glfw.RELEASE:
            self.last_cursor = None

    def _scroll_cb(self, window, xoff, yoff):
        factor = math.exp(-0.05 * yoff)
        self.cam.distance = max(0.05, self.cam.distance * factor)

    # ---------- 自由体操作 ----------
    def _move_selected(self, dx=0, dy=0, dz=0):
        if self.selected_obj_idx < 0:
            return
        body_id, _ = self.free_bodies[self.selected_obj_idx]
        j = self.m.body_jntnum[body_id]
        if j <= 0:
            return
        jadr = self.m.body_jntadr[body_id]
        # free joint qpos: [x y z qw qx qy qz]
        addr = self.m.jnt_qposadr[self.m.body_jntadr[body_id]]
        self.d.qpos[addr + 0] += dx
        self.d.qpos[addr + 1] += dy
        self.d.qpos[addr + 2] += dz
        mujoco.mj_forward(self.m, self.d)

    def _rot_selected(self, angle):
        if self.selected_obj_idx < 0: return
        body_id, _ = self.free_bodies[self.selected_obj_idx]
        addr = self.m.jnt_qposadr[self.m.body_jntadr[body_id]]
        # 当前四元数
        qw, qx, qy, qz = self.d.qpos[addr + 3: addr + 7]
        # 旋转绕 z 轴
        half = angle * 0.5
        cz, sz = math.cos(half), math.sin(half)
        # 新 = (cz, 0, 0, sz) * old
        nw = cz*qw - 0*qx - 0*qy - sz*qz
        nx = cz*qx + 0*qw + 0*qz - sz*qy
        ny = cz*qy - 0*qz + 0*qw + sz*qx
        nz = cz*qz + sz*qw - 0*qx - 0*qy
        self.d.qpos[addr + 3: addr + 7] = [nw, nx, ny, nz]
        # 归一化
        q = self.d.qpos[addr + 3: addr + 7]
        self.d.qpos[addr + 3: addr + 7] = q / np.linalg.norm(q)
        mujoco.mj_forward(self.m, self.d)

    def _print_free_body_poses(self):
        print("=== Free Bodies Pose ===")
        for i, (bid, name) in enumerate(self.free_bodies):
            addr = self.m.jnt_qposadr[self.m.body_jntadr[bid]]
            p = self.d.qpos[addr:addr+3]
            q = self.d.qpos[addr+3:addr+7]
            print(f"{i}:{name} pos=({p[0]:.3f},{p[1]:.3f},{p[2]:.3f}) quat=({q[0]:.3f},{q[1]:.3f},{q[2]:.3f},{q[3]:.3f})")
        print("========================")

    def _save_layout(self):
        arr = []
        for bid, name in self.free_bodies:
            addr = self.m.jnt_qposadr[self.m.body_jntadr[bid]]
            pose = self.d.qpos[addr:addr+7].tolist()
            arr.append({"name": name, "qpos": pose})
        with open(LAYOUT_FILE, "w", encoding="utf-8") as f:
            json.dump(arr, f, ensure_ascii=False, indent=2)
        print(f"[保存] {LAYOUT_FILE}")

    def _load_layout(self):
        if not Path(LAYOUT_FILE).exists():
            print("[加载] 无布局文件")
            return
        data = json.loads(Path(LAYOUT_FILE).read_text(encoding="utf-8"))
        name2 = {n: (bid, n) for bid, n in self.free_bodies}
        for item in data:
            nm = item["name"]
            if nm in name2:
                bid, _ = name2[nm]
                addr = self.m.jnt_qposadr[self.m.body_jntadr[bid]]
                self.d.qpos[addr:addr+7] = item["qpos"]
        mujoco.mj_forward(self.m, self.d)
        print(f"[加载] {LAYOUT_FILE}")

    def _reset_free_bodies(self):
        self.d.qpos[:] = self.init_qpos_snapshot
        mujoco.mj_forward(self.m, self.d)
        print("[重置] 所有自由体已复位")

    # ---------- 关节操作 ----------
    def _inc_joint(self, sel, delta):
        if sel < 0 or sel >= len(self.arm_joints): return
        j = self.arm_joints[sel]
        adr = self.m.jnt_qposadr[j]
        self.d.qpos[adr] += delta
        mujoco.mj_forward(self.m, self.d)

    def _print_joint_states(self):
        print("=== Arm Joints ===")
        for i, j in enumerate(self.arm_joints):
            adr = self.m.jnt_qposadr[j]
            name = mujoco.mj_id2name(self.m, mujoco.mjtObj.mjOBJ_JOINT, j)
            val = self.d.qpos[adr]
            print(f"{i}:{name}  {val:.4f} rad ({math.degrees(val):.2f}°)")
        print("==================")

    # ---------- 叠加文本 ----------
    def _draw_overlay(self):
        lines = []
        if self.mode == 0:
            lines.append("[物体模式] M=切换  1..9选  WASD/RF平移  Z/X旋转  P打印  L保存  O加载  T重置")
            if self.selected_obj_idx >= 0:
                _, nm = self.free_bodies[self.selected_obj_idx]
                lines.append(f"选中:{self.selected_obj_idx}:{nm}")
        else:
            lines.append("[关节模式] M=切换  1..9选  ,/.增减(Shift加速)  V打印  E末端开关")
            if self.arm_sel >= 0:
                j = self.arm_joints[self.arm_sel]
                name = mujoco.mj_id2name(self.m, mujoco.mjtObj.mjOBJ_JOINT, j)
                adr = self.m.jnt_qposadr[j]
                val = self.d.qpos[adr]
                lines.append(f"选关节:{self.arm_sel}:{name} = {val:.3f} rad")
        if self.show_ee and self.ee_body_name:
            try:
                bid = mujoco.mj_name2id(self.m, mujoco.mjtObj.mjOBJ_BODY, self.ee_body_name)
                pos = self.d.xpos[bid]
                quat = self.d.xquat[bid]
                lines.append(f"EE {self.ee_body_name} pos=({pos[0]:.3f},{pos[1]:.3f},{pos[2]:.3f}) "
                             f"quat=({quat[0]:.2f},{quat[1]:.2f},{quat[2]:.2f},{quat[3]:.2f})")
            except Exception:
                lines.append("EE未找到")
        lines.append("Space暂停  ESC退出")

        # 组装 overlay 字符串
        text = "\n".join(lines)
        # 渲染 overlay
        rect = mujoco.MjrRect(0, 0, 0, 0)
        mujoco.mjr_overlay(mujoco.mjtFontScale.mjFONTSCALE_100,
                           mujoco.mjtGridPos.mjGRID_TOPLEFT,
                           rect, text, "", self.ctx)

    # ---------- 主循环 ----------
    def loop(self):
        while not glfw.window_should_close(self.window):
            if not self.paused:
                mujoco.mj_step(self.m, self.d)

            mujoco.mjv_updateScene(self.m, self.d, self.opt, None, self.cam,
                                   mujoco.mjtCatBit.mjCAT_ALL, self.scene)
            w, h = glfw.get_framebuffer_size(self.window)
            vp = mujoco.MjrRect(0, 0, w, h)
            mujoco.mjr_render(vp, self.scene, self.ctx)

            self._draw_overlay()

            glfw.swap_buffers(self.window)
            glfw.poll_events()

        self.close()

    def close(self):
        glfw.destroy_window(self.window)
        glfw.terminate()

# ========== 主入口 ==========
def main():
    here = Path(__file__).resolve().parent
    xml_path = here / XML_FILE
    print("[DEBUG] 使用 XML:", xml_path)
    if not xml_path.exists():
        raise FileNotFoundError(f"{xml_path} 不存在")

    model = mujoco.MjModel.from_xml_path(str(xml_path))
    data = mujoco.MjData(model)

    viewer = Viewer(model, data)
    try:
        viewer.loop()
    finally:
        viewer.close()

if __name__ == "__main__":
    main()

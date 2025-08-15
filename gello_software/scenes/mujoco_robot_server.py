# mujoco_robot_server.py

import time
import pickle
import threading
import numpy as np
import zmq
import mujoco
import mujoco.viewer


class ZMQServerThread(threading.Thread):
    def __init__(self, server):
        super().__init__()
        self._server = server

    def run(self):
        self._server.serve()

    def terminate(self):
        self._server.stop()


class ZMQRobotServer:
    """A class representing a ZMQ server for a robot."""

    def __init__(self, robot, host="127.0.0.1", port=5556):
        self._robot = robot
        self._context = zmq.Context()
        self._socket = self._context.socket(zmq.REP)
        addr = f"tcp://{host}:{port}"
        self._socket.bind(addr)
        self._stop_event = threading.Event()

    def serve(self) -> None:
        """Serve the robot state and commands over ZMQ."""
        self._socket.setsockopt(zmq.RCVTIMEO, 1000)  # 1 s 超时
        while not self._stop_event.is_set():
            try:
                message = self._socket.recv()
                request = pickle.loads(message)

                method = request.get("method")
                args = request.get("args", {})
                if method == "num_dofs":
                    result = self._robot.num_dofs()
                elif method == "get_joint_state":
                    result = self._robot.get_joint_state()
                elif method == "command_joint_state":
                    result = self._robot.command_joint_state(**args)
                elif method == "get_observations":
                    result = self._robot.get_observations()
                else:
                    result = {"error": "Invalid method"}
                    raise NotImplementedError(f"Invalid method: {method}")

                self._socket.send(pickle.dumps(result))
            except zmq.error.Again:
                # 超时，重新循环
                continue

    def stop(self) -> None:
        self._stop_event.set()
        self._socket.close()
        self._context.term()


class MujocoRobotServer:
    """Combine your full XML scene with ZMQ control + passive viewer."""

    def __init__(
        self,
        xml_path: str,
        gripper_xml_path: str = None,
        host: str = "127.0.0.1",
        port: int = 5556,
        print_joints: bool = False,
    ):
        self._has_gripper = gripper_xml_path is not None

        # 直接加载你完整的 XML 场景
        self._model = mujoco.MjModel.from_xml_path(xml_path)
        self._data  = mujoco.MjData(self._model)

        self._num_joints = self._model.nu
        self._joint_state = np.zeros(self._num_joints)
        self._joint_cmd   = np.zeros(self._num_joints)

        # ZMQ server
        self._zmq_server = ZMQRobotServer(robot=self, host=host, port=port)
        self._zmq_thread = ZMQServerThread(self._zmq_server)

        self._print_joints = print_joints

    def num_dofs(self) -> int:
        return self._num_joints

    def get_joint_state(self) -> np.ndarray:
        return self._joint_state.copy()

    def command_joint_state(self, joint_state: np.ndarray) -> None:
        assert len(joint_state) == self._num_joints
        # 如果有 gripper，最后一个 dof 可能需要缩放
        if self._has_gripper:
            js = joint_state.copy()
            js[-1] *= 255
            self._joint_cmd = js
        else:
            self._joint_cmd = joint_state.copy()

    def freedrive_enabled(self) -> bool:
        return True

    def set_freedrive_mode(self, enable: bool):
        pass

    def get_observations(self) -> dict:
        qpos = self._data.qpos.copy()[: self._num_joints]
        qvel = self._data.qvel.copy()[: self._num_joints]
        # 末端位姿
        try:
            site_id = mujoco.mj_name2id(self._model, mujoco.mjtObj.mjOBJ_SITE, "link_tcp")
            ee_pos = self._data.site_xpos[site_id].copy()
            ee_mat = self._data.site_xmat[site_id].copy()
            ee_quat = np.zeros(4)
            mujoco.mju_mat2Quat(ee_quat, ee_mat)
        except Exception:
            ee_pos = np.zeros(3)
            ee_quat = np.array([1.0,0,0,0])
        gripper = self._data.qpos.copy()[self._num_joints - 1]
        return {
            "joint_positions": qpos,
            "joint_velocities": qvel,
            "ee_pos_quat": np.concatenate([ee_pos, ee_quat]),
            "gripper_position": gripper,
        }

    def serve(self) -> None:
        # 启动 ZMQ
        self._zmq_thread.start()
        # 启动被动 viewer
        with mujoco.viewer.launch_passive(self._model, self._data) as viewer:
            while viewer.is_running():
                # 写控制
                self._data.ctrl[:] = self._joint_cmd
                mujoco.mj_step(self._model, self._data)
                self._joint_state = self._data.qpos.copy()[: self._num_joints]

                if self._print_joints:
                    print(self._joint_state)

                with viewer.lock():
                    # 每两秒切换 contact point 显示
                    viewer.opt.flags[mujoco.mjtVisFlag.mjVIS_CONTACTPOINT] = int(self._data.time % 2)

                viewer.sync()
                # 保持实时步长
                time.sleep(max(0, self._model.opt.timestep - (time.time() % self._model.opt.timestep)))

    def stop(self) -> None:
        self._zmq_thread.terminate()

    def __del__(self):
        self.stop()

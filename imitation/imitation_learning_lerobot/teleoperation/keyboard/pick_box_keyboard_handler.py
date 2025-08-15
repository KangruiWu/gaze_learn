import numpy as np
from pynput import keyboard

from ..handler import Handler


class PickBoxKeyboardHandler(Handler):
    _name = "pick_box_keyboard"

    def __init__(self):
        super().__init__()

        self._action = np.zeros(4)

        self._done = False
        self._vel = 0.005
        self._started = False  # 标记是否已开始

        self._listener: keyboard.Listener = None

    def on_press(self, key):
        try:
            key_char = key.char
        except AttributeError:
            key_char = str(key)

        # Enter键：开始数据收集
        if key_char == 'Key.enter':
            if not self._started:
                # 第一次按Enter：开始收集
                self._started = True
                self._sync = True
                print("开始收集数据...")
            return

        # Esc键：停止数据收集
        if key_char == 'Key.esc':
            if self._started:
                self._done = True
                print("停止收集数据...")
            return

        # 空格键：暂停/继续
        if key_char == 'Key.space':
            if self._started:
                self._sync = not self._sync
                if self._sync:
                    print("继续收集数据...")
                else:
                    print("暂停收集数据...")
            return

        # 如果还没开始，不处理其他按键
        if not self._started or not self._sync:
            return

        # 方向键：X/Y轴移动
        if key_char == 'Key.left':
            self._action[0] -= self._vel  # X轴负向
        elif key_char == 'Key.right':
            self._action[0] += self._vel  # X轴正向
        elif key_char == 'Key.up':
            self._action[1] -= self._vel  # Y轴负向
        elif key_char == 'Key.down':
            self._action[1] += self._vel  # Y轴正向

        # -/+键：Z轴移动
        elif key_char == '-':
            self._action[2] -= self._vel  # Z轴负向
        elif key_char == '=' or key_char == '+':
            self._action[2] += self._vel  # Z轴正向

        # ./键：爪子控制
        elif key_char == '.':
            self._action[3] += 0.05  # 关闭爪子
        elif key_char == '/':
            self._action[3] -= 0.05  # 打开爪子

        # 限制爪子值在0-1之间
        self._action[3] = np.clip(self._action[3], 0.0, 1.0)

    def start(self):
        self._listener = keyboard.Listener(on_press=self.on_press)
        self._listener.start()

    def close(self):
        self._listener.stop()

    def print_info(self):
        print("------------------------------")
        print("开始收集:       Enter")
        print("停止收集:       Esc")
        print("暂停/继续:      空格键")
        print("X轴移动:        左右方向键")
        print("Y轴移动:        上下方向键")
        print("Z轴移动:        -/+")
        print("爪子控制:       ./")
        print("------------------------------")

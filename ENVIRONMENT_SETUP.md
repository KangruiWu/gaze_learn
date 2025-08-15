# KRBT 环境配置指南

## 环境概述

**环境名称**: `krbt`  
**Python 版本**: 3.10.18  
**Conda 环境路径**: `/home/krw517/anaconda3/envs/krbt`  
**创建日期**: 2025年8月15日  

## 激活环境

```bash
conda activate krbt
```

## 核心依赖库

### 机器人控制与仿真
- **MuJoCo**: 3.1.0 - 物理仿真引擎
- **dm-control**: 1.0.31 - DeepMind 控制套件
- **PIN**: 3.4.0 - Pinocchio 机器人动力学库
- **PyBullet**: 通过 gym 环境支持
- **Robotics Toolbox**: 1.1.1 - 机器人学工具箱

### 硬件接口
- **Dynamixel SDK**: 3.7.51 - Dynamixel 舵机控制
- **PyRealsense2**: 2.55.1.6486 - Intel RealSense 相机
- **PySerial**: 3.5 - 串口通信
- **HidAPI**: 0.14.0.post4 - HID 设备接口
- **EasyHID**: 0.0.10 - 简化 HID 操作

### 机器学习与深度学习
- **PyTorch**: 2.7.1 - 深度学习框架
- **TorchVision**: 0.22.1 - 计算机视觉
- **Stable Baselines3**: 2.6.0 - 强化学习算法
- **LeRobot**: 0.3.3 - 机器人学习框架
- **Diffusers**: 0.34.0 - 扩散模型

### 计算机视觉
- **OpenCV**: 4.12.0.88 - 计算机视觉库
- **PIL/Pillow**: 11.2.1 - 图像处理
- **ImageIO**: 2.37.0 - 图像输入输出
- **MediaPy**: 1.2.4 - 媒体处理

### 数据处理与科学计算
- **NumPy**: 1.26.4 - 数值计算
- **SciPy**: 1.15.2 - 科学计算
- **Pandas**: 2.3.1 - 数据分析
- **Matplotlib**: 3.7.0 - 数据可视化
- **PyArrow**: 20.0.0 - 高性能数据处理

### 手眼协调与输入设备
- **PyNput**: 1.8.1 - 输入设备控制
- **Evdev**: 1.9.2 - Linux 输入事件
- **JoyCon Python**: 0.2.4 - Nintendo JoyCon 控制器
- **PySpaceMouse**: 1.1.4 - 3D 鼠标支持
- **PyGame**: 2.6.1 - 游戏控制器接口

### 网络与通信
- **ZMQ/PyZMQ**: 26.4.0 - 分布式消息传递
- **Flask**: 3.1.1 - Web 框架
- **WebSockets**: 15.0.1 - WebSocket 通信
- **Requests**: 2.32.4 - HTTP 客户端

### 开发工具
- **IPython**: 8.36.0 - 交互式 Python
- **Jupyter**: 核心组件已安装
- **Pre-commit**: 4.2.0 - Git 钩子管理
- **Typo**: 0.9.26 - 类型检查工具

## GPU 支持

环境已配置 CUDA 支持：
- **NVIDIA CUDA**: 12.6.x 系列
- **cuDNN**: 9.5.1.17
- **NVIDIA 运行时库**: 完整安装

## 专用库

### GELLO 远程操作
- **GELLO**: 0.0.1 - 通用低成本远程操作框架

### 机器人描述与建模
- **URDF Parser**: 0.0.4 - URDF 文件解析
- **Robot Descriptions**: 1.18.0 - 机器人模型库
- **Modern Robotics**: 1.1.1 - 现代机器人学

### 路径规划
- **OMPL**: 1.7.0 - 开源运动规划库
- **TOPPRA**: 0.6.3 - 时间最优路径参数化

## 配置文件

### 1. 完整环境导出
```bash
# 文件: krbt_environment_config.yml
conda env export > krbt_environment_config.yml
```

### 2. Pip 依赖列表
```bash
# 文件: krbt_pip_requirements.txt
pip freeze > krbt_pip_requirements.txt
```

## 环境重建

### 从 Conda 环境文件重建
```bash
conda env create -f krbt_environment_config.yml
```

### 从 Pip 需求文件安装
```bash
pip install -r krbt_pip_requirements.txt
```

## 测试环境

### 1. 基础功能测试
```python
# 测试 MuJoCo
import mujoco
print(f"MuJoCo 版本: {mujoco.__version__}")

# 测试 PyTorch CUDA
import torch
print(f"PyTorch 版本: {torch.__version__}")
print(f"CUDA 可用: {torch.cuda.is_available()}")
print(f"CUDA 设备数: {torch.cuda.device_count()}")

# 测试 LeRobot
import lerobot
print(f"LeRobot 版本: {lerobot.__version__}")
```

### 2. 硬件接口测试
```python
# 测试 Dynamixel
from dynamixel_sdk import *
print("Dynamixel SDK 已加载")

# 测试 RealSense
import pyrealsense2 as rs
print("RealSense SDK 已加载")
```

## 注意事项

1. **环境隔离**: 此环境专门为 KRBT 项目配置，建议不要安装其他无关包
2. **CUDA 兼容性**: 确保系统 NVIDIA 驱动与 CUDA 版本兼容
3. **依赖冲突**: 某些包可能存在版本冲突，建议使用固定版本
4. **硬件要求**: 
   - NVIDIA GPU (支持 CUDA 12.6+)
   - 足够的 VRAM (建议 8GB+)
   - USB 接口用于硬件连接

## 故障排除

### 常见问题
1. **CUDA 不可用**: 检查 NVIDIA 驱动和 CUDA 安装
2. **MuJoCo 渲染问题**: 确保正确的 OpenGL 驱动
3. **硬件连接问题**: 检查 USB 权限和设备驱动

### 环境维护
```bash
# 清理 conda 缓存
conda clean --all

# 更新包列表
conda update --all

# 导出最新配置
conda env export > krbt_environment_config_updated.yml
```

## 版本历史

- **v1.0** (2025-08-15): 初始环境配置
  - 包含完整的机器人控制栈
  - 支持 GELLO 远程操作
  - 集成视觉和学习框架
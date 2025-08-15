# KRBT 环境配置快速参考

## 环境信息
| 项目 | 值 |
|------|-----|
| 环境名称 | `krbt` |
| Python 版本 | 3.10.18 |
| 环境路径 | `/home/krw517/anaconda3/envs/krbt` |
| 激活命令 | `conda activate krbt` |

## 核心组件版本

### 仿真与控制
| 库名 | 版本 | 用途 |
|------|------|------|
| mujoco | 3.1.0 | 物理仿真引擎 |
| dm-control | 1.0.31 | DeepMind 控制套件 |
| pin | 3.4.0 | Pinocchio 动力学库 |
| roboticstoolbox-python | 1.1.1 | 机器人学工具箱 |
| gello | 0.0.1 | GELLO 远程操作框架 |

### 硬件接口
| 库名 | 版本 | 用途 |
|------|------|------|
| dynamixel-sdk | 3.7.51 | Dynamixel 舵机控制 |
| pyrealsense2 | 2.55.1.6486 | Intel RealSense 相机 |
| pyserial | 3.5 | 串口通信 |
| hidapi | 0.14.0.post4 | HID 设备接口 |
| evdev | 1.9.2 | Linux 输入事件 |

### 机器学习
| 库名 | 版本 | 用途 |
|------|------|------|
| torch | 2.7.1 | 深度学习框架 |
| torchvision | 0.22.1 | 计算机视觉 |
| stable-baselines3 | 2.6.0 | 强化学习算法 |
| lerobot | 0.3.3 | 机器人学习框架 |
| diffusers | 0.34.0 | 扩散模型 |

### 计算机视觉
| 库名 | 版本 | 用途 |
|------|------|------|
| opencv-python | 4.12.0.88 | 计算机视觉 |
| pillow | 11.2.1 | 图像处理 |
| imageio | 2.37.0 | 图像输入输出 |
| mediapy | 1.2.4 | 媒体处理 |

### 数值计算
| 库名 | 版本 | 用途 |
|------|------|------|
| numpy | 1.26.4 | 数值计算 |
| scipy | 1.15.2 | 科学计算 |
| pandas | 2.3.1 | 数据分析 |
| matplotlib | 3.7.0 | 数据可视化 |

### 输入设备
| 库名 | 版本 | 用途 |
|------|------|------|
| pynput | 1.8.1 | 输入设备控制 |
| joycon-python | 0.2.4 | Nintendo JoyCon |
| pyspacemouse | 1.1.4 | 3D 鼠标 |
| pygame | 2.6.1 | 游戏控制器 |

## GPU 支持

| 组件 | 版本 |
|------|------|
| CUDA Runtime | 12.6.77 |
| cuDNN | 9.5.1.17 |
| NVIDIA 计算库 | 完整套件 |

## 快速测试

```python
# 测试核心功能
import mujoco
import torch
import lerobot
print(f"MuJoCo: {mujoco.__version__}")
print(f"PyTorch: {torch.__version__}")
print(f"CUDA: {torch.cuda.is_available()}")
print(f"LeRobot: {lerobot.__version__}")
```

## 环境重建

```bash
# 从配置文件重建环境
conda env create -f krbt_environment_config.yml

# 或者先创建环境再安装依赖
conda create -n krbt python=3.10.18
conda activate krbt
pip install -r krbt_pip_requirements.txt
```

## 配置文件说明

| 文件 | 描述 |
|------|------|
| `krbt_environment_config.yml` | 完整 conda 环境配置 |
| `krbt_pip_requirements.txt` | pip 包依赖列表 |
| `ENVIRONMENT_SETUP.md` | 详细配置指南 |
| `ENVIRONMENT_SUMMARY.md` | 本快速参考表 |

## 系统要求

| 项目 | 最低要求 | 推荐配置 |
|------|----------|----------|
| GPU | NVIDIA GTX 1060 | RTX 3070+ |
| VRAM | 6GB | 12GB+ |
| RAM | 16GB | 32GB+ |
| 存储 | 50GB | 100GB+ |
| CUDA | 12.0+ | 12.6+ |
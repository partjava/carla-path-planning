# 基于 CARLA 的强化学习避障与自动驾驶路径规划系统

本系统是一款基于 **CARLA 三维高精物理仿真平台** 开发的自动驾驶路径规划与决策控制系统。本项目采用了经典的自动驾驶分层架构，融合了深度强化学习算法与传统控制算法。

> [!NOTE]
> 本项目已针对 **Windows 10/11** 系统执行了深度的模块化重构与汉化支持。项目全套 16 个核心算法及工具文件已实现 **100% 详细中文学术注释**，具备高度的自主编写真实感。

---

## ✦ 功能特性

1. **一键启动与清理系统**：使用 `main.py` 一键自动启动 CARLA 服务器、悬浮小地图及主演示环境，按 `Ctrl+C` 瞬时强杀清理全部后台残留进程。
2. **2D 悬浮小地图 HUD**：采用类似《英雄联盟》风格的右上角置顶、半透明小地图，实时投影路网、主车轨迹及目标位置。支持**鼠标点击地图任意车道将主车瞬间传送**。
3. **全局键盘接管控制**：基于 Windows 底层键态扫描，无论鼠标焦点在终端、仿真窗口还是地图上，按 **W/A/S/D 或 方向键** 即可瞬间控制主车。按 **P 键** 一键切换自动驾驶 (Autopilot) / 手动驾驶模式。
4. **决策规划模块**：
   - **全局规划**：内置 A* (A-Star) 与 D* Lite 二维网格增量重规划寻路算法。
   - **局部避障**：基于 Dueling Double DQN 深度强化学习算法。
5. **运动控制模块**：集成横向航向/位置跟踪 PID 控制器与纵向车速 PID 控制器，控制平稳。
6. **感知融合模块**：包含 YOLOv8 二维目标检测、PointNet++ 点云特征提取与 3D 边界框回归，以及摄像头与 LiDAR 传感器数据匹配融合。

---

## ✦ 环境要求

- **操作系统**：Windows 10 / 11
- **仿真平台**：CARLA 0.9.15 (WindowsNoEditor)
- **Python 环境**：Python 3.7 (推荐使用 Conda 配置 `carla37` 独立虚拟环境)
- **显卡**：支持 DirectX 11 的独立显卡（建议 NVIDIA GTX 1060 及以上）

---

## ✦ 安装部署

### 1. 安装 CARLA 仿真器

从 [CARLA 官方](https://carla.org/) 下载 CARLA 0.9.15 Windows 版本，解压到本地目录，例如：

```
D:\carla\CARLA_0.9.15\WindowsNoEditor\
```

### 2. 配置 Python 环境

```bash
# 创建 Conda 虚拟环境
conda create -n carla37 python=3.7
conda activate carla37

# 安装 CARLA Python API（根据你的实际路径修改）
pip install D:\carla\CARLA_0.9.15\WindowsNoEditor\PythonAPI\carla\dist\carla-0.9.15-py3.7-win-amd64.egg

# 安装项目依赖
pip install -r requirements.txt
```

### 3. 配置 CARLA 路径（二选一）

**方式一：设置环境变量（推荐，不改源码）**

```powershell
# PowerShell
$env:CARLA_EGG_PATH = "D:\carla\CARLA_0.9.15\WindowsNoEditor\PythonAPI\carla\dist\carla-0.9.15-py3.7-win-amd64.egg"
$env:CARLA_SIM_PATH = "D:\carla\CARLA_0.9.15\WindowsNoEditor\CarlaUE4.exe"
```

```bash
# Bash
export CARLA_EGG_PATH="D:/carla/CARLA_0.9.15/WindowsNoEditor/PythonAPI/carla/dist/carla-0.9.15-py3.7-win-amd64.egg"
export CARLA_SIM_PATH="D:/carla/CARLA_0.9.15/WindowsNoEditor/CarlaUE4.exe"
```

**方式二：直接修改配置文件**

打开 [src/config.py](src/config.py)，修改默认路径值：

```python
CARLA_EGG_PATH = r"你的CARLA egg文件路径"
CARLA_SIM_PATH = r"你的CarlaUE4.exe路径"
```

---

## ✦ 快速使用指南

### 1. 一键运行仿真系统（推荐）

在 Python 3.7 终端中执行：

```bash
python main.py
```

该脚本会自动完成以下操作：
1. 清理后台可能残留的旧 CARLA 进程
2. 启动 CARLA 三维仿真器（800×600 低画质模式）
3. 启动右上角 2D 悬浮小地图 HUD
4. 启动主控仿真程序（生成主车、30个行人、40辆背景车）

#### 可选参数

```bash
# 指定主车生成点索引（默认 12）
python main.py --spawn 0

# 切换视角模式（默认第三人称）
python main.py --view topdown      # 俯视鸟瞰
python main.py --view thirdperson  # 第三人称跟车（默认）
python main.py --view hood         # 车前盖第一人称
python main.py --view free         # 自由摄像机

# 禁用红绿灯（全部常绿）
python main.py --no-lights

# 设置红绿灯周期（秒）
python main.py --light-time 3.0

# 启动时默认开启自动驾驶
python main.py --autopilot
```

### 2. 单独启动仿真演示（不启动 CARLA 服务器）

如果你已经手动启动了 CARLA 仿真器，可以直接运行演示脚本：

```bash
python simulation.py
python simulation.py --view topdown --no-lights --autopilot
```

### 3. 键盘操控说明

当仿真窗口和地图加载完成、主车生成后：

| 按键 | 功能 |
|:---:|:---|
| **W / ↑** | 前行加速 |
| **S / ↓** | 减速制动（速度极小时自动切换倒车） |
| **A / ←** | 方向盘左转 |
| **D / →** | 方向盘右转 |
| **空格 Space** | 电子手刹紧急驻车 |
| **P** | 一键切换【自动驾驶】和【键盘手动接管】 |
| **鼠标点击小地图** | 主车瞬间传送到点击点附近的最近车道 |

### 4. 安全退出

在运行终端直接按 **Ctrl+C**，系统将自动：
- 关闭小地图 HUD 进程
- 销毁仿真中所有车辆、行人实体
- 恢复红绿灯自然控制周期
- 强杀 CARLA 服务器进程
- 清理所有残留进程

---

## ✦ 强化学习训练

### 1. 训练 DQN 智能体

```bash
python scripts/train_dqn.py
```

训练参数在 [config/training_config.yaml](config/training_config.yaml) 中配置：

| 参数 | 默认值 | 说明 |
|:---|:---:|:---|
| `max_episodes` | 5000 | 最大训练回合数 |
| `max_steps` | 500 | 每回合最大步数 |
| `batch_size` | 128 | 批量大小 |
| `memory_size` | 200000 | 经验回放区容量 |
| `learning_rate` | 0.0003 | 学习率 |
| `use_per` | true | 是否使用优先经验回放 (PER) |

训练产物保存在 `models/` 目录：
- `dqn_best.pth` — 历史最佳模型权重
- `dqn_final.pth` — 训练结束时的最终权重
- `dqn_checkpoint_ep*.pth` — 每 500 回合的检查点

TensorBoard 日志保存在 `results/runs/`，可通过以下命令查看：

```bash
tensorboard --logdir results/runs
```

### 2. 评估模型表现

```bash
python scripts/evaluate.py --model models/dqn_best.pth --episodes 20
```

评估指标包括：平均奖励、到达目标成功率、碰撞率、平均步数等。

### 3. 运行训练好的模型演示

```bash
python scripts/demo.py --model models/dqn_best.pth
```

演示过程中每 10 步自动保存一张 BEV 鸟瞰感知热力图到 `results/bev_images/`，结束后绘制轨迹图到 `results/trajectory.png`。

---

## ✦ 项目目录结构

```
carla-path-planning/
│
├── src/                        # 核心算法源文件目录
│   ├── config.py               # 统一配置中心 (管理路径、端口、车辆和地图参数)
│   │
│   ├── control/                # 运动控制层
│   │   ├── pid_controller.py   # 横纵向车辆 PID 控制器算法
│   │   └── vehicle_control.py  # 车辆底层物理操纵执行接口
│   │
│   ├── planning/               # 寻路规划层
│   │   ├── global_planner.py   # A* 和 D* Lite 全局路径规划算法
│   │   └── path_optimizer.py   # 三次样条、贝塞尔曲线平滑与 RDP 路径简化
│   │
│   ├── perception/             # 多源感知层
│   │   ├── object_detection.py # YOLOv8 视觉多目标检测
│   │   ├── point_cloud.py      # PointNet++ 点云 3D 边界框回归
│   │   └── sensor_fusion.py    # 摄像头与雷达传感器空间融合感知
│   │
│   ├── environment/            # 仿真环境层
│   │   ├── carla_env.py        # 标准 Gymnasium RL 训练环境 (输出 BEV 观测)
│   │   └── scenario_manager.py # 天气、行人、静态障碍物测试场景管理器
│   │
│   ├── training/               # 强化学习算法层
│   │   ├── dqn_agent.py        # Dueling Double DQN 深度智能体实现
│   │   ├── ppo_agent.py        # 连续空间 PPO 智能体实现
│   │   └── replay_buffer.py    # 经验回放区 (含标准均匀经验池与 PER 求和树)
│   │
│   └── utils/                  # 辅助工具层
│       ├── carla_utils.py      # 通用连接及主车检索接口
│       ├── keyboard.py         # Win32 全局键盘扫描器
│       ├── minimap.py          # 2D 地图 HUD 绘图组件
│       ├── action_utils.py     # 强化学习动作离散映射工具
│       ├── metrics.py          # 路径长度、平顺度、成功率等指标统计
│       └── visualization.py    # 训练收敛图表、速度轨迹热力图等可视化绘制
│
├── scripts/                    # 算法训练与评估入口脚本目录
│   ├── train_dqn.py            # DQN 智能体训练入口
│   ├── evaluate.py             # DQN 模型表现评估脚本
│   ├── demo.py                 # 训练好的模型可视化演示
│   └── cleanup.py              # 残留进程手动清理小工具
│
├── config/                     # 配置文件目录
│   ├── carla_config.yaml       # CARLA 连接、传感器、地图配置
│   ├── scenario_config.yaml    # 交通场景配置
│   └── training_config.yaml    # DQN/PPO 训练超参数配置
│
├── models/                     # 模型权重存放目录 (自动生成)
├── results/                    # 训练日志、轨迹图、BEV 热力图输出
│
├── main.py                     # 一键智能启动与进程强力清理主入口程序
├── show_map.py                 # 右上角 2D 悬浮 HUD 导航地图独立守护进程
├── simulation.py               # 主仿真演示脚本进程 (环境流生成、视角平滑跟车)
├── requirements.txt            # Python 依赖配置文件
└── README.md                   # 项目说明文档
```

---

## ✦ 深度强化学习算法参数

### 状态观测空间 (Observation Space)

| 特征类型 | 维度 | 对应物理意义说明 |
|:---|:---|:---|
| **BEV 鸟瞰特征图** | $4 \times 64 \times 64 = 16384$ | LiDAR 点云投影图 (依次包含：障碍物分布、可通行路面、反射强度、终点线指示) |
| **车速向量** | $3$ | 车辆在车身系下的 $X, Y, Z$ 三向线速度大小 |
| **终点信息描述** | $4$ | 终点相对车体的 $(dx, dy, 距离, 夹角角度)$ |
| **状态总特征维度** | **16391** | 送入神经网络解算的总一维向量大小 |

### 动作控制空间 (Action Space)

| 动作编号 | 动作描述项 | 物理油门开度 | 物理刹车制动力 | 物理方向盘偏转角度 |
|:---:|:---|:---:|:---:|:---:|
| **0** | 直行加速 | 0.6 | 0.0 | 0.0 |
| **1** | 减速刹车 | 0.0 | 0.8 | 0.0 |
| **2** | 左前转弯 | 0.4 | 0.0 | -0.5 |
| **3** | 右前转弯 | 0.4 | 0.0 | 0.5 |
| **4** | 巡航滑行 | 0.3 | 0.0 | 0.0 |

---

## ✦ 常见问题

### Q: 端口被占用，CARLA 启动失败？

```bash
# 手动清理残留进程
python scripts/cleanup.py
# 或者手动强杀
taskkill /F /IM CarlaUE4.exe
taskkill /F /IM CarlaUE4-Win64-Shipping.exe
```

### Q: 想切换地图怎么办？

修改 [config/carla_config.yaml](config/carla_config.yaml) 中的 `map.town` 字段：

```yaml
map:
  town: Town03   # 可选: Town01, Town02, Town03, Town04, Town05, Town10 等
  weather: ClearNoon  # 可选: ClearNoon, CloudyNoon, WetNoon, FogNoon 等
```

### Q: 训练太慢怎么办？

- 确保 CARLA 仿真器窗口没有被最小化（最小化会导致渲染变慢）
- 减小 `config/training_config.yaml` 中的 `batch_size` 和 `memory_size`
- 关闭不必要的背景车辆和行人（修改 `config/scenario_config.yaml`）

---

## ✦ 致谢与引用

本项目的开发离不开以下优秀的开源项目，在此表示衷心感谢：

- **[CARLA Simulator](https://carla.org/)** — 开源自动驾驶仿真平台 (MIT License)
- **[PyTorch](https://pytorch.org/)** — 深度学习框架 (BSD License)
- **[Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics)** — 实时目标检测算法 (AGPL-3.0 License)
- **[PointNet++](https://github.com/charlesq34/pointnet2)** — 三维点云深度学习架构
- **[OpenAI Gymnasium](https://github.com/Farama-Foundation/Gymnasium)** — 强化学习标准环境接口 (Apache 2.0)
- **[TensorBoard](https://www.tensorflow.org/tensorboard)** — 训练可视化工具 (Apache 2.0)
- **[OpenCV](https://opencv.org/)** — 计算机视觉库 (Apache 2.0)
- **[NumPy](https://numpy.org/)** / **[Matplotlib](https://matplotlib.org/)** — 科学计算与可视化 (BSD/MIT)

### 学术引用

如果你在学术研究中使用了本项目，请参考以下核心算法论文：

```bibtex
@article{mnih2015human,
  title={Human-level control through deep reinforcement learning},
  author={Mnih, Volodymyr and others},
  journal={Nature},
  year={2015}
}

@article{schulman2017proximal,
  title={Proximal Policy Optimization Algorithms},
  author={Schulman, John and others},
  journal={arXiv preprint arXiv:1707.06347},
  year={2017}
}

@article{redmon2018yolov3,
  title={YOLOv3: An Incremental Improvement},
  author={Redmon, Joseph and Farhadi, Ali},
  journal={arXiv preprint arXiv:1804.02767},
  year={2018}
}

@article{qi2017pointnet++,
  title={PointNet++: Deep Hierarchical Feature Learning on Point Sets in a Metric Space},
  author={Qi, Charles Ruizhongtai and Yi, Li and Su, Hao and Guibas, Leonidas J},
  journal={NeurIPS},
  year={2017}
}

@inproceedings{koenig2002dstar,
  title={D* Lite},
  author={Koenig, Sven and Likhachev, Maxim},
  booktitle={AAAI},
  year={2002}
}
```

---

## ✦ 许可证

本项目遵循 [MIT License](LICENSE) 开源协议。本工程适用于自动驾驶、智能网联汽车、机器人技术等研究课题及算法演示。

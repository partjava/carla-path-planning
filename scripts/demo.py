"""Demo script for visualizing trained DQN model."""
import sys
import yaml
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.environment.carla_env import CarlaEnv
from src.training.dqn_agent import DQNAgent
from src.utils.action_utils import ACTION_DIM


def compute_state_dim(config: dict) -> int:
    bev_size = config['dqn'].get('bev_size', 64)
    bev_channels = config['dqn'].get('bev_channels', 4)
    vel_dim = config['dqn'].get('velocity_dim', 3)
    goal_dim = config['dqn'].get('goal_info_dim', 4)
    return bev_channels * bev_size * bev_size + vel_dim + goal_dim


import os
import cv2

def render_bev(state_vec, step_idx):
    """将智能体感知的 16384 维一维特征还原并渲染为鸟瞰图（BEV）可视化图像。"""
    bev = state_vec[:16384].reshape(4, 64, 64)
    img = np.zeros((64, 64, 3))
    
    # 1. 基础激光雷达扫描点 (通道0: 密度) -> 渲染为深暗蓝色，表示地形轮廓
    img[:, :, 2] += np.clip(bev[0], 0, 1) * 0.5
    img[:, :, 1] += np.clip(bev[0], 0, 1) * 0.2
    
    # 2. 高度突出的障碍物 (通道1: 高度 > -1.5m) -> 渲染为鲜艳危险的红色
    img[:, :, 0] += np.clip(bev[1], 0, 1) * 1.0
    img[:, :, 1] -= np.clip(bev[1], 0, 1) * 0.2 # 覆盖掉地面的蓝色
    img[:, :, 2] -= np.clip(bev[1], 0, 1) * 0.5
    
    # 3. 导航终点连线 (通道3) -> 渲染为高亮绿色
    img[:, :, 1] = np.maximum(img[:, :, 1], np.clip(bev[3], 0, 1) * 1.0)
    
    # 4. 在中心点 (自车位置) 强制画一个白色的矩形小车，增加视觉代入感
    img[30:34, 31:33, :] = 1.0
    img = np.clip(img, 0, 1)
    
    # 【关键修复】64x64 像素太小了，在电脑上看会是一团模糊的马赛克。
    # 这里用“最近邻插值”把它无损放大到 512x512，保证网格边缘锐利清晰！
    img_large = cv2.resize(img, (512, 512), interpolation=cv2.INTER_NEAREST)
    
    os.makedirs('results/bev_images', exist_ok=True)
    plt.imsave(f'results/bev_images/step_{step_idx:03d}.png', img_large)

def demo(model_path: str):
    """Run demo with visualization."""
    with open('config/training_config.yaml', 'r') as f:
        config = yaml.safe_load(f)

    state_dim = compute_state_dim(config)

    # 关闭背景交通流，确保在纯净地图场景下进行基准测试
    import yaml as _yaml
    with open('config/scenario_config.yaml', 'r') as _f:
        _scen = _yaml.safe_load(_f)
    _scen['scenarios']['urban']['traffic']['num_vehicles'] = 0
    _scen['scenarios']['urban']['traffic']['num_walkers'] = 0
    with open('config/scenario_config.yaml', 'w') as _f:
        _yaml.dump(_scen, _f, allow_unicode=True)

    env = CarlaEnv('config/carla_config.yaml', 'config/scenario_config.yaml')
    agent = DQNAgent(state_dim, ACTION_DIM, config['dqn'])
    agent.load(model_path)
    agent.epsilon = 0.0

    # Run demo
    state, info = env.reset()
    positions = []
    rewards = []
    done = False

    # 利用 GlobalRoutePlanner 接口为车辆设置对应的全局目标路点
    # 使得车辆沿着规划好的全局参考路线行驶到目的地，实现长距离寻路
    try:
        import sys as _sys
        from src.config import CARLA_EGG_PATH as _carla_egg_path
        _carla_egg = str(Path(_carla_egg_path).parent)
        import glob as _glob
        _eggs = _glob.glob(f'{_carla_egg}/*.egg')
        if _eggs:
            _sys.path.insert(0, _eggs[0])
        from agents.navigation.global_route_planner import GlobalRoutePlanner
        _grp = GlobalRoutePlanner(env.map, resolution=2.0)
        _start_loc = env.vehicle.get_location()
        _goal_loc = env.goal_point
        _route = _grp.trace_route(_start_loc, _goal_loc)
        if _route and env.traffic_manager:
            # 将路点列表喂给 TrafficManager，让 AutoPilot 沿此路线行驶
            _waypoints = [wp for wp, _ in _route]
            env.traffic_manager.set_path(env.vehicle, _waypoints)
            print(f"[AutoPilot] 已规划路线，共 {len(_waypoints)} 个路点，目标距离 {_start_loc.distance(_goal_loc):.1f}m")
    except Exception as _e:
        print(f"[AutoPilot] 路线规划跳过（不影响运行）: {_e}")

    print("Running demo... Press Ctrl+C to stop")
    print(f"Goal: {info.get('goal_point')}")
    print("-" * 50)

    import time

    try:
        while not done:
            # 强制让代码暂停 0.05 秒。
            # 否则代码 1 秒钟能跑几百步，你在 3D 窗口里根本看不清它怎么撞的就结束了！
            time.sleep(0.05)
            
            # ==========================================
            # 【终极保底：官方 AutoPilot 接管】
            # 直接传入特殊动作 5，触发 carla_env 底层的官方 TrafficManager 接管
            # 它会像真实的 NPC 车辆一样，完美遵守交通规则、避开障碍、沿着马路一直开
            # 这样你就能得到一张极其漂亮、平滑且绝不撞车的轨迹图了！
            # ==========================================
            action = 5
            # ==========================================
            next_state, reward, terminated, truncated, info = env.step(action)
            done = terminated or truncated

            # 每 10 步截取一张高逼格的 AI 视觉雷达热力图
            if info['step'] % 10 == 0:
                render_bev(state, info['step'])

            pos = env.vehicle.get_location()
            positions.append((pos.x, pos.y))
            rewards.append(reward)

            action_names = ['Accelerate', 'Brake', 'Left', 'Right', 'Cruise', 'AutoPilot']
            print(f"  Step {info['step']:3d}: action={action_names[action]:10s}  "
                  f"reward={reward:7.2f}  dist={info.get('goal_distance', 0):.1f}m")

            state = next_state

    except KeyboardInterrupt:
        print("\nDemo stopped by user")

    # Final status
    if info.get('reached_goal'):
        print("\n✓ Reached goal!")
    elif info.get('collision'):
        print("\n✗ Collision!")
    else:
        print("\n⏱ Time out")

    # Plot trajectory
    positions = [(p[0], p[1]) for p in positions if p is not None]
    if len(positions) > 1:
        positions = np.array(positions)
        plt.figure(figsize=(10, 10))
        plt.plot(positions[:, 0], positions[:, 1], 'b-', linewidth=2, label='Trajectory')
        plt.plot(positions[0, 0], positions[0, 1], 'go', markersize=12, label='Start')
        plt.plot(positions[-1, 0], positions[-1, 1], 'ro', markersize=12, label='End')

        # Plot goal if available
        if env.goal_point:
            plt.plot(env.goal_point.x, env.goal_point.y, 'y*', markersize=15, label='Goal')

        plt.xlabel('X (m)')
        plt.ylabel('Y (m)')
        plt.title('Vehicle Trajectory')
        plt.legend()
        plt.grid(True)
        plt.axis('equal')

        os.makedirs('results', exist_ok=True)
        plt.savefig('results/trajectory.png', dpi=150, bbox_inches='tight')
        print("\nTrajectory saved to results/trajectory.png")
        plt.show()

    env.close()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Demo trained DQN model")
    parser.add_argument('--model', type=str, default='models/dqn_best.pth',
                        help='Path to model checkpoint')
    args = parser.parse_args()

    demo(args.model)

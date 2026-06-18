"""
自动驾驶系统集成启动主程序入口
提供一键启动 CARLA 仿真器、右上角 2D 悬浮 HUD 导航地图、自动驾驶主控程序，并在退出时自动强杀清理所有进程。
"""
import subprocess
import sys
import os
import time
import argparse

# 将项目根目录加入 sys.path，保证 src 模块可直接导入
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.append(project_root)

from src.config import CARLA_EGG_PATH, CARLA_SIM_PATH

def cleanup_processes(proc, map_proc, sim_proc):
    """
    一键彻底关闭与清理所有仿真、小地图、仿真主控进程。
    """
    print("\n正在强力关闭系统所有相关服务进程，请稍候...")
    
    # 1. 尝试使用 Python 进程对象优雅关闭子进程，若无效应强杀
    for name, p in [("小地图服务", map_proc), ("系统主控程序", sim_proc)]:
        if p is not None:
            try:
                if p.poll() is None:
                    p.terminate()
                    # 轮询等待 1 秒
                    for _ in range(10):
                        if p.poll() is not None:
                            break
                        time.sleep(0.1)
                    if p.poll() is None:
                        p.kill()
            except Exception:
                pass

    # 2. 关闭 CARLA 启动器进程句柄
    if proc is not None:
        try:
            if proc.poll() is None:
                proc.kill()
        except Exception:
            pass

    # 3. 强力清理 Windows 下残留的所有 CARLA 核心仿真进程 (CarlaUE4-Win64-Shipping.exe)
    if os.name == 'nt':
        try:
            subprocess.run(
                ["taskkill", "/F", "/T", "/IM", "CarlaUE4.exe"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            subprocess.run(
                ["taskkill", "/F", "/T", "/IM", "CarlaUE4-Win64-Shipping.exe"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
        except Exception:
            pass
        
        # 4. 双重保险：使用 PowerShell 强杀任何可能挂起残留的 Python 脚本进程
        try:
            subprocess.run(
                ["powershell", "-Command", "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*show_map.py*' -or $_.CommandLine -like '*simulation.py*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
        except Exception:
            pass

    print("所有残留进程已清理，仿真环境安全关闭。")

def main():
    parser = argparse.ArgumentParser(description="一键智能启动 CARLA 演示系统与主控程序")
    parser.add_argument('--spawn', type=int, default=12, help="主车初始生成的点索引")
    parser.add_argument('--view', type=str, default='thirdperson', choices=['topdown', 'thirdperson', 'hood', 'free'],
                        help="Spectator 相机视角模式: 'topdown'(俯视), 'thirdperson'(第三人称), 'hood'(车前盖), 'free'(自由控制)")
    parser.add_argument('--no-lights', action='store_true', help="是否禁用红绿灯")
    parser.add_argument('--light-time', type=float, default=5.0, help="设置红绿灯周期 (秒)")
    parser.add_argument('--autopilot', action='store_true', help="主车默认启动时是否开启自动驾驶")
    args = parser.parse_args()

    proc = None
    map_proc = None
    sim_proc = None

    # 在运行前执行一次端口清理，杜绝因为上次异常强退导致的 2000 端口冲突
    if os.name == 'nt':
        print("正在清理后台可能残留的旧 CARLA 与地图服务，请稍候...")
        try:
            subprocess.run(
                ["taskkill", "/F", "/T", "/IM", "CarlaUE4.exe"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            subprocess.run(
                ["taskkill", "/F", "/T", "/IM", "CarlaUE4-Win64-Shipping.exe"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            subprocess.run(
                ["powershell", "-Command", "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*show_map.py*' -or $_.CommandLine -like '*simulation.py*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            time.sleep(1.5)  # 留出 1.5 秒让 Windows 释放网络端口
            print("清理完成，正在启动全新的仿真演示系统...")
        except Exception as e:
            print(f"清理提示：清理旧进程时出错: {e}")

    # 1. 启动 CARLA 官方三维仿真器 (分辨率 800x600，窗口低画质运行以最大化降低显存消耗)
    print(f"1. 正在启动 CARLA 仿真主进程: {CARLA_SIM_PATH}")
    proc = subprocess.Popen(
        [CARLA_SIM_PATH, "-windowed", "-ResX=800", "-ResY=600", "-quality-level=Low"],
    )
    print(f"CARLA 主服务器已拉起，进程 PID: {proc.pid}")

    # 2. 启动 2D HUD 地图悬浮进程 (show_map.py)
    print("\n2. 正在启动小地图 HUD 监测进程 (show_map.py)...")
    python_exe = sys.executable
    show_map_script = os.path.join(project_root, "show_map.py")
    
    map_proc = subprocess.Popen([python_exe, show_map_script])
    print(f"小地图 HUD 进程已拉起，进程 PID: {map_proc.pid}")

    # 等待仿真器完全载入
    print("\n正在等待仿真套接字就绪...")
    time.sleep(15.0)

    # 3. 启动主控车辆的仿真系统主程序 (simulation.py)
    print(f"\n3. 正在启动自动驾驶系统主控程序 (simulation.py)...")
    sim_script = os.path.join(project_root, "simulation.py")
    sim_cmd = [
        python_exe,
        sim_script,
        "--spawn", str(args.spawn),
        "--view", args.view,
        "--light-time", str(args.light_time)
    ]
    if args.no_lights:
        sim_cmd.append("--no-lights")
    if args.autopilot:
        sim_cmd.append("--autopilot")

    sim_proc = subprocess.Popen(sim_cmd)
    print(f"系统主程序已成功挂载！进程 PID: {sim_proc.pid}")
    
    print("\n[一键智能启动成功] 整个演示系统已全部就绪！")
    print("提示：若需要安全退出，直接在当前终端按下 Ctrl+C 即可一键清理现场。")

    try:
        # 持续循环监听 simulation.py 的生命周期状态
        while sim_proc is not None and sim_proc.poll() is None:
            time.sleep(0.5)
        print("\n系统仿真主程序已安全退出。")
    except KeyboardInterrupt:
        print("\n接收到 Ctrl+C 强退信号。")
    finally:
        # 无论正常完结还是键盘强退，都彻底终结所有子进程
        cleanup_processes(proc, map_proc, sim_proc)

if __name__ == "__main__":
    main()

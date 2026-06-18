"""Cleanup all vehicles and walkers in CARLA simulator"""
import sys
import os

carla_path = r'D:\carla\CARLA_0.9.15\WindowsNoEditor\PythonAPI\carla\dist\carla-0.9.15-py3.7-win-amd64.egg'
if os.path.exists(carla_path):
    sys.path.append(carla_path)

import carla

def cleanup():
    try:
        client = carla.Client('localhost', 2000)
        client.set_timeout(10.0)
        world = client.get_world()
        
        actors = world.get_actors()
        vehicles = actors.filter('vehicle.*')
        walkers = actors.filter('walker.*')
        controllers = actors.filter('controller.ai.walker')
        
        print(f"Found in world: {len(vehicles)} vehicles, {len(walkers)} walkers, {len(controllers)} controllers.")
        
        # Destroy controllers first
        for controller in controllers:
            controller.stop()
            controller.destroy()
            
        # Destroy walkers
        for walker in walkers:
            walker.destroy()
            
        # Destroy vehicles
        for vehicle in vehicles:
            vehicle.destroy()
            
        print("Cleanup completed successfully!")
    except Exception as e:
        print(f"Error during cleanup: {e}")

if __name__ == "__main__":
    cleanup()

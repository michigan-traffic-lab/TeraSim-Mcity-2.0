#!/usr/bin/env python3
"""
Load Mcity Digital Twin Map into CARLA
This script loads the Mcity map into the CARLA server.
"""

import carla
import argparse
import time
import sys


def load_mcity_map(host="127.0.0.1", port=2000, timeout=10.0):
    """
    Load the Mcity Digital Twin map into CARLA server.
    
    Args:
        host: CARLA server host
        port: CARLA server port
        timeout: Connection timeout in seconds
    """
    print(f"Connecting to CARLA server at {host}:{port}...")
    
    try:
        client = carla.Client(host, port)
        client.set_timeout(timeout)
        
        # Get current world info
        current_map = client.get_world().get_map().name
        print(f"Current map: {current_map}")
        
        # List available maps
        available_maps = client.get_available_maps()
        print(f"\nAvailable maps:")
        for map_name in available_maps:
            print(f"  - {map_name}")
        
        # Look for Mcity map
        mcity_map = None
        for map_name in available_maps:
            if "Mcity" in map_name or "mcity" in map_name.lower():
                mcity_map = map_name
                break
        
        if mcity_map is None:
            # Try common map names
            potential_names = [
                "/Game/McityMap/McityMap_Main",
                "/Game/McityMap/Maps/McityMap_Main", 
                "/Game/Carla/Maps/McityMap_Main",
                "McityMap_Main"
            ]
            for name in potential_names:
                if name in available_maps:
                    mcity_map = name
                    break
        
        if mcity_map is None:
            print("\nWarning: Could not find Mcity map in available maps.")
            print("Attempting to load with default path: /Game/McityMap/McityMap_Main")
            mcity_map = "/Game/McityMap/McityMap_Main"
        
        print(f"\nLoading map: {mcity_map}")
        client.load_world(mcity_map)
        
        # Wait for the world to load
        time.sleep(2.0)
        
        # Verify the map was loaded
        world = client.get_world()
        loaded_map = world.get_map().name
        print(f"Successfully loaded map: {loaded_map}")
        
        # Set synchronous mode for co-simulation
        settings = world.get_settings()
        settings.synchronous_mode = True
        settings.fixed_delta_seconds = 0.05  # 20 FPS
        world.apply_settings(settings)
        print("Set synchronous mode with 0.05s fixed delta")
        
        # Set weather to clear
        weather = carla.WeatherParameters.ClearNoon
        world.set_weather(weather)
        print("Set weather to ClearNoon")
        
        print("\nMcity Digital Twin loaded successfully!")
        print("You can now run the co-simulation scripts.")
        
        return client, world
        
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Load Mcity Digital Twin into CARLA")
    parser.add_argument("--host", type=str, default="127.0.0.1",
                        help="CARLA server host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=2000,
                        help="CARLA server port (default: 2000)")
    parser.add_argument("--timeout", type=float, default=10.0,
                        help="Connection timeout (default: 10.0)")
    
    args = parser.parse_args()
    
    load_mcity_map(args.host, args.port, args.timeout)


if __name__ == "__main__":
    main()

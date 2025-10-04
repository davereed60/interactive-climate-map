#!/usr/bin/env python3
"""
Climate Temperature Change Map - Main Runner

This script launches the interactive climate temperature change map
showing global temperature changes over the past 20 years from multiple sources.
"""

import sys
import os

def check_dependencies():
    """Check if required packages are installed."""
    required_packages = [
        'dash', 'plotly', 'pandas', 'numpy', 'requests'
    ]

    missing_packages = []

    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)

    if missing_packages:
        print("Missing required packages:")
        for package in missing_packages:
            print(f"  - {package}")
        print("\nPlease install missing packages with:")
        print("pip install " + " ".join(missing_packages))
        return False

    return True

def main():
    """Main function to run the climate map application."""
    print("Climate Temperature Change Interactive Map")
    print("=" * 50)

    if not check_dependencies():
        sys.exit(1)

    print("All dependencies satisfied.")
    print("Loading interactive climate map...")

    try:
        from interactive_climate_map import main as run_map
        run_map()
    except Exception as e:
        print(f"Error running climate map: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
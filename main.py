import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
SOURCE_DIR = os.path.join(PROJECT_ROOT, "src")

if SOURCE_DIR not in sys.path:
    sys.path.insert(0, SOURCE_DIR)

from apexrush.core.game import start_game

if __name__ == "__main__":
    print("Starting ApexRush F1 Racing...")
    start_game()

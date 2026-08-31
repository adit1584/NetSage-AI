"""Root entry point for NetSage AI Streamlit Application."""
import sys
from pathlib import Path

# Add workspace directory to path
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.app import run_app

if __name__ == "__main__":
    run_app()

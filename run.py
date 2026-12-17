"""
Root launcher script for AI-Powered IT Helpdesk & Incident Management System.
Usage: python run.py
"""

import sys
import os
import subprocess


def main():
    """Launch Streamlit application from root directory."""
    project_root = os.path.dirname(os.path.abspath(__file__))
    main_py_path = os.path.join(project_root, "app", "main.py")

    if not os.path.exists(main_py_path):
        print(f"Error: Could not find main.py at {main_py_path}")
        sys.exit(1)

    print("=========================================================")
    print(" 🚀 Launching AI IT Helpdesk & Incident Management System")
    print("=========================================================")

    # Run Streamlit using python subprocess
    cmd = [sys.executable, "-m", "streamlit", "run", main_py_path]
    try:
        subprocess.run(cmd, check=True)
    except KeyboardInterrupt:
        print("\nApplication stopped by user.")
    except Exception as e:
        print(f"Error launching Streamlit application: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

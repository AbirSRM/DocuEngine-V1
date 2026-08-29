import os
import subprocess
import sys
import venv
from pathlib import Path

def print_step(msg):
    print(f"\n\033[1;34m[DocuEngine Setup] {msg}\033[0m")

def print_error(msg):
    print(f"\033[1;31m[Error] {msg}\033[0m")
    sys.exit(1)

def main():
    root_dir = Path(__file__).parent.absolute()
    os.chdir(root_dir)

    print_step("Checking Python version...")
    if sys.version_info < (3, 10):
        print_error("Python 3.10 or higher is required.")
        
    venv_dir = root_dir / ".venv"
    
    print_step("Creating virtual environment...")
    if not venv_dir.exists():
        venv.create(venv_dir, with_pip=True)
        print("Virtual environment created at .venv/")
    else:
        print("Virtual environment already exists.")

    # Determine pip path
    if os.name == 'nt':
        pip_exe = venv_dir / "Scripts" / "pip"
    else:
        pip_exe = venv_dir / "bin" / "pip"

    if not pip_exe.exists():
        print_error("Pip executable not found in virtual environment.")

    print_step("Installing Python dependencies...")
    try:
        subprocess.run([str(pip_exe), "install", "-e", "."], check=True)
        print("Dependencies installed successfully.")
    except subprocess.CalledProcessError:
        print_error("Failed to install Python dependencies.")

    print_step("Checking for frontend setup...")
    frontend_dir = root_dir / "frontend"
    if frontend_dir.exists():
        print("Setting up frontend (requires npm)...")
        try:
            # Check if npm exists
            subprocess.run(["npm", "--version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            subprocess.run(["npm", "install"], cwd=frontend_dir, check=True)
            print("Frontend dependencies installed.")
        except FileNotFoundError:
            print("\033[1;33m[Warning] npm is not installed. Skipping frontend setup.\033[0m")
        except subprocess.CalledProcessError:
            print_error("Failed to install frontend dependencies.")
    else:
        print("Frontend directory not found. Skipping.")

    print_step("Setup complete! 🎉")
    print("To activate the virtual environment, run:")
    if os.name == 'nt':
        print(f"  .\\.venv\\Scripts\\activate")
    else:
        print(f"  source .venv/bin/activate")
    print("\nDon't forget to configure your .env file with GEMINI_API_KEY!")

if __name__ == "__main__":
    main()

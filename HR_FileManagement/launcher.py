import sys
import time
import subprocess
import webbrowser
from pathlib import Path

# detect root directory
if getattr(sys, 'frozen', False):
    root_dir = Path(sys.executable).parent
else:
    root_dir = Path(__file__).resolve().parent

# since SAME folder ang manage.py
django_project_dir = root_dir
manage_py = root_dir / "manage.py"

# embedded python
python_embedded = root_dir / "python-3.13.12-embed-amd64" / "python.exe"

# DEBUG CHECK
print("ROOT:", root_dir)
print("PYTHON:", python_embedded)
print("MANAGE:", manage_py)

if not python_embedded.exists():
    print("ERROR: python.exe NOT FOUND")
    input("Press Enter to exit...")
    sys.exit(1)

if not manage_py.exists():
    print("ERROR: manage.py NOT FOUND")
    input("Press Enter to exit...")
    sys.exit(1)

# run django server
process = subprocess.Popen(
    [str(python_embedded), str(manage_py), "runserver", "127.0.0.1:8000"],
    cwd=django_project_dir
)

# wait then open browser
time.sleep(3)
webbrowser.open("http://127.0.0.1:8000")

input("Press Enter to close...")

process.terminate()
import subprocess
import sys

process = None

def start_realtime():
    global process

    if process is not None and process.poll() is None:
        return "already running"

    python_exec = sys.executable       # <-- use venv interpreter
    script_path = r"H:\attendance system\src\attendance_system\real_time_attendance.py"

    process = subprocess.Popen([python_exec, script_path])
    return "started"

def stop_realtime():
    global process
    if process is None:
        return "not running"

    process.terminate()
    process = None
    return "stopped"

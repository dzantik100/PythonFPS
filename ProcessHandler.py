<<<<<<< HEAD
import subprocess
import sys
import os


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

processes = {}

def start(name, script_name, *serverName):
    script_path = os.path.join(SCRIPT_DIR, script_name)

    args = [sys.executable, script_path] + list(serverName)

    proc = subprocess.Popen(args, cwd=SCRIPT_DIR)
    processes[name] = proc
    print(f"{name} запущен, PID {proc.pid}, аргументы: {serverName}")
    return proc

=======
import subprocess
import sys
import os


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

processes = {}

def start(name, script_name, *serverName):
    script_path = os.path.join(SCRIPT_DIR, script_name)

    args = [sys.executable, script_path] + list(serverName)

    proc = subprocess.Popen(args, cwd=SCRIPT_DIR)
    processes[name] = proc
    print(f"{name} запущен, PID {proc.pid}, аргументы: {serverName}")
    return proc

>>>>>>> 159ce4b17c6f0359d38ce7e10b146aac48ea933c

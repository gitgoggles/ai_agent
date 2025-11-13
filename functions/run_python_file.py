import os
from google.genai import types
import subprocess
import sys

def run_python_file(working_directory: str, file_path: str, args=None):
    args = [] if args is None else args
    base = os.path.realpath(os.path.abspath(working_directory))
    target = os.path.realpath(os.path.join(working_directory, file_path))
    if os.path.commonpath([base, target]) != base:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.exists(target):
        return f'Error: File "{file_path}" not found.'
    if not target.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'
    new_args = [sys.executable, target, *args]
    try:
        completed_process = subprocess.run(new_args,cwd=base,capture_output=True,timeout=30,text=True)
        output = ""
        if len(completed_process.stdout) > 0 or len(completed_process.stderr) > 0:
            output += f"STDOUT: {completed_process.stdout} STDERR: {completed_process.stderr}"
        else:
            output += "No output produced."
        if completed_process.returncode != 0:
            output += f" Process exited with code {completed_process.returncode}"
        return output
    except Exception as e:
        return f"Error: executing Python file: {e}"
    
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Execute Python files with optional arguments, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
            "args": types.Schema(
                type=types.Type.STRING,
                description="A list of string args, optional.",
            ),
        },
    ),
)
    

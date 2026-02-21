import os
import subprocess
from google.genai import types
def run_python_file(working_directory, file_path, args=None):
    try: 
        abs_path = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(abs_path, file_path))
        valid_target_dir = os.path.commonpath([abs_path, target_dir]) == abs_path
        if not valid_target_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_dir):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if target_dir[-3:] != ".py":
            return f'Error: "{file_path}" is not a Python file'
        command = ["python",target_dir]
        if args:
            command.extend(args)
        cmd_runner = subprocess.run(text=True,timeout=30, cwd=abs_path, args=command, capture_output=True)
        output_string = ""
        if cmd_runner.returncode != 0:
            output_string += f"Process exited with code {cmd_runner.returncode}"
        if not (cmd_runner.stderr or cmd_runner.stdout):
            output_string += "\nNo output produced"
        else:
            output_string += f"STDOUT: {cmd_runner.stdout}" if cmd_runner.stdout else f"STDERR: {cmd_runner.stderr}"
        return output_string
    except Exception as e:
        return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="runs a python file by making a subprocess and returns an output string with stdout, stderr, exit code.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path of a python file to run as a subprocess.(Path is relative to the working directory.)",
            ),
            "args":types.Schema(
                type=types.Type.ARRAY,
                description="The function's inputs if any are taken by the python file or need for it to produce an output.",
                items=types.Schema(
                    type= types.Type.STRING
                )
            ),
        },
    ),
)
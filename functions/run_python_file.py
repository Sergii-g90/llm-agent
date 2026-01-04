import os.path
import subprocess


def run_python_file(working_directory, file_path, args=None):
    try:
        working_directory_abs = os.path.abspath(working_directory)
        target_file_path = os.path.normpath(os.path.join(working_directory_abs, file_path))
        valid_file_path = os.path.commonpath([working_directory_abs, target_file_path]) == working_directory_abs
        print(target_file_path)
        print(working_directory_abs)
        print(valid_file_path)
        if not valid_file_path:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if target_file_path[-3:] != '.py':
            return f'Error: "{file_path}" is not a Python file'
        command = ["python", target_file_path]
        if args:
            command.extend(args)
        command_run = subprocess.run(command, capture_output=True, text=True, timeout=30)
        output_str = ''
        if command_run.returncode != 0:
            output_str += f"Process exited with code {command_run.returncode}\n"
        if not (command_run.stdout or command_run.stderr):
            output_str += "No output produced\n"
        else:
            if command_run.stdout:
                output_str += f"STDOUT: {command_run.stdout}\n"
            if command_run.stderr:
                output_str += f"STDERR: {command_run.stderr}\n"
        return output_str
    except Exception as e:
        return f"Error: executing Python file: {e}"

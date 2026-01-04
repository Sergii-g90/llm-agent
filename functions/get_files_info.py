import os.path

def get_files_info(working_directory, directory="."):
    try:
        absolute_path_wd = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(absolute_path_wd, directory))
        if not os.path.isdir(target_dir):
            return f'Error: {target_dir} is not a directory'
        valid_target_dir = os.path.commonpath([absolute_path_wd, target_dir]) == absolute_path_wd

        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        info = ""

        for item in os.listdir(target_dir):
            info += f'- {item}: file_size={os.path.getsize(f'{target_dir}/{item}')} bytes, is_dir={os.path.isdir(f'{target_dir}/{item}')}\n'

        return info
    except Exception as e:
        return f'Error: {e}'
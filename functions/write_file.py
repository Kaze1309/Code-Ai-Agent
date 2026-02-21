import os
from google.genai import types
def write_file(working_directory, file_path, content):
    try:
        abs_path = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(abs_path,file_path))
        valid_target_dir = os.path.commonpath([abs_path, target_dir]) == abs_path

        
        if not valid_target_dir:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        if os.path.isdir(target_dir):
            return f'Error: Cannot write to "{file_path}" as it is a directory'
        
        os.makedirs(name=os.path.dirname(target_dir), exist_ok=True)

        with open(target_dir, "w") as f:
            f.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f'Error : something wrong when writing into file {e}'

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="can write into the files to given file path relative to working directory. write content into specified file on the file path",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path of the file to write into. we will be writing the content into the file(Path is relative to working directory)",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content that will be written into the file that is pointed by the file path."
            ),
        },
    ),
)
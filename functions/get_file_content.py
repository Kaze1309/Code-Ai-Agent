import os
from config import MAX_CHARS
from google.genai import types
def get_file_content(working_directory, file_path):
    try:
        abs_path = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(abs_path, file_path))
        valid_target_dir = os.path.commonpath([abs_path, target_dir]) == abs_path
        #print(os.path.isfile(target_dir))
        
        if not valid_target_dir:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_dir):
            return f'Error: File not found or is not a regular file: {file_path}'
        with open(target_dir, "r") as f:
            content = f.read(MAX_CHARS)
            if f.read(1):
                content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
    
        return (content)
    except Exception as e:
        return f"Problem with writing to the file :'{file_path}'"
    
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Gets the content of the file from the specified file path relative to working directory, providing the contents of file in a string",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path of the file to read it's content and return them. (Path is relative to the working directory)",
            ),
        },
    ),
)
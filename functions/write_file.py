from google.genai import types
import os

def write_file(working_directory: str, file_path: str, content: str):
    base = os.path.realpath(os.path.abspath(working_directory))
    target = os.path.realpath(os.path.join(working_directory, file_path))
    if os.path.commonpath([base, target]) != base:
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    dir_path = os.path.dirname(target)
    try:
        os.makedirs(dir_path, exist_ok=True)
        with open(target, "w") as f:
            _ = f.write(content)
            return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f"Error: {e}"

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Write or overwrite files",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path of the file you want to write to.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content that you wish to write to the file.",
            ),
        },
    ),
)


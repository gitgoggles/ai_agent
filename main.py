import time
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.call_function import call_function
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.run_python_file import schema_run_python_file
from functions.write_file import schema_write_file
import sys


def main():

    if len(sys.argv) < 2:
        sys.exit(1)

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    user_prompt = f"{sys.argv[1]}"
    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""    
    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_get_file_content,
            schema_run_python_file,
            schema_write_file
        ]
    )
    no_progress = 0
    counter = 1
    while counter <=20:
        try:
            counter += 1
            response = client.models.generate_content(
                model='gemini-2.0-flash-001',
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions], system_instruction=system_prompt
                )
            )

            if response.candidates:
                for candidate in response.candidates:
                    messages.append(candidate.content)

            if response.function_calls:
                for function_call_part in response.function_calls:
                    function_call_result = call_function(function_call_part)
                    if "result" not in function_call_result.parts[0].function_response.response:
                        raise Exception("Failed to get a result")
                    else:
                        # function_call_response = function_call_result.parts[0].function_response.response["result"]
                        # messages.append(types.Content(role="user", parts=[types.Part(text=function_call_response)]))
                        messages.append(types.Content(role="user", parts=function_call_result.parts))
                    if "--verbose" in sys.argv:
                        print(f"-> {function_call_result.parts[0].function_response.response}")
                        print(f"User prompt: {user_prompt}")
                        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
                        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
                no_progress = 0
                continue
            elif response.text:
                no_progress = 0
                print(response.text)
                time.sleep(2)
                break
            else:
                if no_progress == 2:
                    break
                no_progress += 1
                continue

        except Exception as e:
            if "RESOURCE_EXHAUSTED" in str(e):
                time.sleep(10)
            print(f"Error: {e}")

        


if __name__ == "__main__":
    main()

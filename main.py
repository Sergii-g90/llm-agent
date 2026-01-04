import os, argparse
import sys
from pyexpat.errors import messages
from tabnanny import verbose
from zoneinfo import available_timezones

from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from functions.call_function import call_function

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

prompt_token_count = 0
candidates_token_count = 0

client = genai.Client(api_key=api_key)

if api_key is None:
    raise RuntimeError("API key not found")

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads the file content",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to the file from which to read the content",
            ),
        },
    ),
)

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Gets file content",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path","content"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to the file to which we want to write content",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content that we want to write to the file",
            )
        },
    ),
)

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs the python file",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to the file to which we want to run",
            ),
            "args": types.Schema(
                type=types.Type.STRING,
                description="Additional arguments that we path to the file that we run",
            )
        },
    ),
)

available_functions = types.Tool(
    function_declarations=[schema_get_files_info,schema_get_file_content,schema_write_file,schema_run_python_file],
)

def call_llm(args, messages):
    global prompt_token_count, candidates_token_count
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt
        ),
    )
    if response.usage_metadata is None:
        raise RuntimeError("Usage metadata not found")

    if response.candidates:
        for candidate in response.candidates:
            messages.append(candidate.content)

    prompt_token_count = response.usage_metadata.prompt_token_count
    candidates_token_count = response.usage_metadata.candidates_token_count

    function_responses = []
    if response.function_calls:
        for func_call in response.function_calls:
            print(f"Calling function: {func_call.name}({func_call.args})")
            if args.verbose:
                function_call_result = call_function(func_call, verbose=True)
            else:
                function_call_result = call_function(func_call)
            if not function_call_result.parts:
                raise Exception
            if not function_call_result.parts[0].function_response.response:
                raise Exception
            if args.verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")
            function_responses.append(function_call_result.parts[0])
        messages.append(types.Content(role="user", parts=function_responses))
    else:
        print(f"Response: \n {response.text}")
        return True

def main():
    print("Hello from llm-agent!")

    parser = argparse.ArgumentParser(description="LLM agent")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")

    args = parser.parse_args()
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    is_done = False
    for _ in range(20):
        is_done= call_llm(args, messages)
        if is_done:
            break

    if not is_done:
        print("Maximum iterations without a final reponse reached")
        sys.exit(1)

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        print(f"Prompt tokens: {prompt_token_count}")
        print(f"Response tokens: {candidates_token_count}")


if __name__ == "__main__":
    main()

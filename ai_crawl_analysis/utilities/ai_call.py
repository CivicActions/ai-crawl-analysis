"""
Call an AI model with a given prompt and return the response.

Parameters:
  :param prompt: The prompt to send to the AI model.
  :param system_instructions: Instructions to guide the AI model's behavior.
  :param file: Optional JSON file path to provide the data to process. Will accept just the text prompt
    if no file is provided.
  :param content: Optional JSON content as string to provide directly instead of reading from a file.
  :param model: The AI model to use in provider/model-name format (default read from AI_MODEL env var).
    Examples: "gemini/gemini-2.5-pro-preview-06-05", "openai/gpt-4o",
    "anthropic/claude-3-5-sonnet-20241022".
    See https://docs.litellm.ai/docs/providers for all supported providers.
  :param temperature: The temperature for the model's response (default is 0.3).
  :param response_schema: Optional JSON Schema dict to enforce structured output.
  :return: The response from the AI model as a string.

Usage:
  from ai_crawl_analysis.utilities.ai_call import call_ai
  # With file:
  response = call_ai(prompt=prompt, file=json_file_path)
  # With direct content:
  response = call_ai(prompt=prompt, content=json_content)

  Run directly to test: python run ai_crawl_analysis.utilities.ai_call OR
  uv run -m ai_crawl_analysis.utilities.ai_call
"""

import os

import litellm
from dotenv import load_dotenv

load_dotenv()

DEFAULT_SYSTEM_INSTRUCTIONS = (
    "You are an AI assistant that provides insights based on the provided data."
)
DEFAULT_MODEL = os.getenv(
    "AI_MODEL",
    f"gemini/{os.getenv('GEMINI_MODEL', 'gemini-2.5-pro-preview-06-05')}",
)
DEFAULT_RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {"insights": {"type": "string"}},
}


def call_ai(
    prompt: str,
    file: str | None = None,
    content: str | None = None,
    system_instructions: str = DEFAULT_SYSTEM_INSTRUCTIONS,
    model: str = DEFAULT_MODEL,
    temperature: float = 0.3,
    response_schema=DEFAULT_RESPONSE_SCHEMA,
) -> str:

    if not prompt:
        raise ValueError("Prompt cannot be empty.")
    if not (0.0 <= temperature <= 1.0):
        raise ValueError("Temperature must be between 0.0 and 1.0.")

    json_content = None

    # If direct content is provided, use it
    if content:
        json_content = content
    # If a file path is provided, read its content
    elif file:
        if os.path.exists(file) and file.lower().endswith(".json"):
            try:
                with open(file, "r", encoding="utf-8") as f:
                    json_content = f.read()
            except FileNotFoundError:
                raise FileNotFoundError(f"The file '{file}' was not found.")
            except Exception as e:
                raise Exception(f"Error reading the JSON file: {str(e)}")
        else:
            raise ValueError(f"'{file}' is not a valid JSON file path.")

    # Build the message list (system + user)
    messages = [{"role": "system", "content": system_instructions}]
    user_content = f"{json_content}\n\n{prompt}" if json_content else prompt
    messages.append({"role": "user", "content": user_content})

    # Build response_format for structured output when a schema is provided
    response_format = None
    if response_schema:
        response_format = {
            "type": "json_schema",
            "json_schema": {
                "name": "response",
                "schema": response_schema,
            },
        }

    response = litellm.completion(
        model=model,
        messages=messages,
        temperature=temperature,
        response_format=response_format,
    )

    return response.choices[0].message.content


if __name__ == "__main__":
    # Example usage
    prompt = "Analyze the data in this JSON file and provide insights."
    file = "data/audit-outputs/extracted_columns.json"  # Change this to your input JSON file
    response = call_ai(prompt=prompt, file=file)
    print("\nAI Response:", response)

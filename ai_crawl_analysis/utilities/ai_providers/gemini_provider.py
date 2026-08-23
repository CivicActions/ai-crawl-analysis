"""
Gemini provider for the AI call dispatcher.

Wraps the `google-genai` SDK behind the common provider interface used by
`ai_crawl_analysis.utilities.ai_call.call_ai`.
"""

from google import genai
from google.genai import types

DEFAULT_MODEL = "gemini-3.5-flash-lite"
ENV_API_KEY = "GEMINI_API_KEY"
ENV_MODEL = "GEMINI_MODEL"


def call(
    prompt: str,
    json_content: str | None,
    system_instructions: str,
    model: str,
    temperature: float,
    response_schema: dict,
    api_key: str,
    base_url: str | None = None,
) -> str:
    """
    Call the Gemini API and return the text response.

    :param prompt: The prompt to send to the model.
    :param json_content: Optional JSON content to include alongside the prompt.
    :param system_instructions: Instructions to guide the model's behavior.
    :param model: The Gemini model name to use.
    :param temperature: The sampling temperature.
    :param response_schema: The JSON schema the response should conform to.
    :param api_key: The Gemini API key.
    :param base_url: Unused for Gemini; present for interface consistency.
    :return: The text response from the model.
    """
    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model=model,
        contents=[json_content, prompt] if json_content else prompt,
        config=types.GenerateContentConfig(
            temperature=temperature,
            system_instruction=system_instructions,
            response_schema=response_schema,
        ),
    )
    return response.text

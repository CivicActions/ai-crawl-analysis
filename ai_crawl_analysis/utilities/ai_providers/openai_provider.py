"""
OpenAI provider for the AI call dispatcher.

Wraps the `openai` SDK behind the common provider interface used by
`ai_crawl_analysis.utilities.ai_call.call_ai`.

The request logic lives in `_request()` so it can be reused by
`openai_compatible_provider.py`, which targets the same SDK but points at a
custom `base_url` (Ollama, vLLM, LM Studio, Groq, Together, etc.).
"""

from openai import OpenAI

DEFAULT_MODEL = "gpt-4o"
ENV_API_KEY = "OPENAI_API_KEY"
ENV_MODEL = "OPENAI_MODEL"


def _request(
    prompt: str,
    json_content: str | None,
    system_instructions: str,
    model: str,
    temperature: float,
    response_schema: dict,
    api_key: str,
    base_url: str | None = None,
    use_json_schema: bool = True,
) -> str:
    """
    Shared OpenAI-SDK request logic, reused by openai_provider and
    openai_compatible_provider.

    :param prompt: The prompt to send to the model.
    :param json_content: Optional JSON content to include alongside the prompt.
    :param system_instructions: Instructions to guide the model's behavior.
    :param model: The model name to use.
    :param temperature: The sampling temperature.
    :param response_schema: The JSON schema the response should conform to.
    :param api_key: The API key for the endpoint.
    :param base_url: Optional custom base URL (for OpenAI-compatible endpoints).
    :param use_json_schema: Whether to request structured output via
      `response_format` (native OpenAI). Compatible servers that don't
      support this should pass False and rely on prompt instructions instead.
    :return: The text response from the model.
    """
    client = OpenAI(api_key=api_key, base_url=base_url)

    user_content = f"{json_content}\n\n{prompt}" if json_content else prompt

    kwargs = {}
    if use_json_schema:
        kwargs["response_format"] = {
            "type": "json_schema",
            "json_schema": {
                "name": "response",
                "schema": response_schema,
                "strict": True,
            },
        }

    response = client.chat.completions.create(
        model=model,
        temperature=temperature,
        messages=[
            {"role": "system", "content": system_instructions},
            {"role": "user", "content": user_content},
        ],
        **kwargs,
    )
    return response.choices[0].message.content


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
    Call the OpenAI API and return the text response.

    :param prompt: The prompt to send to the model.
    :param json_content: Optional JSON content to include alongside the prompt.
    :param system_instructions: Instructions to guide the model's behavior.
    :param model: The OpenAI model name to use.
    :param temperature: The sampling temperature.
    :param response_schema: The JSON schema the response should conform to.
    :param api_key: The OpenAI API key.
    :param base_url: Unused for OpenAI; present for interface consistency.
    :return: The text response from the model.
    """
    return _request(
        prompt=prompt,
        json_content=json_content,
        system_instructions=system_instructions,
        model=model,
        temperature=temperature,
        response_schema=response_schema,
        api_key=api_key,
        base_url=None,
        use_json_schema=True,
    )

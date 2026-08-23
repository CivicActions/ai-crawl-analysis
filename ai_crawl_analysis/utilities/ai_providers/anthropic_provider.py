"""
Anthropic provider for the AI call dispatcher.

Wraps the `anthropic` SDK behind the common provider interface used by
`ai_crawl_analysis.utilities.ai_call.call_ai`.

Anthropic's API has no native "response schema" option, so structured output
is obtained by forcing the model to use a single tool whose input schema is
the requested `response_schema`. The tool's input (already a dict matching
the schema) is then serialized back to a JSON string so the return type
matches the other providers.
"""

import json

import anthropic

DEFAULT_MODEL = "claude-sonnet-4-5"
ENV_API_KEY = "ANTHROPIC_API_KEY"
ENV_MODEL = "ANTHROPIC_MODEL"

MAX_TOKENS = 8192
TOOL_NAME = "provide_response"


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
    Call the Anthropic API and return the response as a JSON string.

    :param prompt: The prompt to send to the model.
    :param json_content: Optional JSON content to include alongside the prompt.
    :param system_instructions: Instructions to guide the model's behavior.
    :param model: The Anthropic model name to use.
    :param temperature: The sampling temperature.
    :param response_schema: The JSON schema the response should conform to.
    :param api_key: The Anthropic API key.
    :param base_url: Unused for Anthropic; present for interface consistency.
    :return: A JSON string matching `response_schema`.
    """
    client = anthropic.Anthropic(api_key=api_key)

    user_content = f"{json_content}\n\n{prompt}" if json_content else prompt

    response = client.messages.create(
        model=model,
        max_tokens=MAX_TOKENS,
        temperature=temperature,
        system=system_instructions,
        messages=[{"role": "user", "content": user_content}],
        tools=[
            {
                "name": TOOL_NAME,
                "description": "Provide the structured response to the request.",
                "input_schema": response_schema,
            }
        ],
        tool_choice={"type": "tool", "name": TOOL_NAME},
    )

    for block in response.content:
        if block.type == "tool_use" and block.name == TOOL_NAME:
            return json.dumps(block.input)

    raise ValueError("Anthropic response did not include the expected tool use block.")

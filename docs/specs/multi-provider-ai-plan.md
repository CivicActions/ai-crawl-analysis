# Plan: Multi-Provider AI Support via LiteLLM

## Background
The AI-enhanced site crawl analyzer processes CSV files from site crawls and uses an LLM to:
1. Analyze pages and assign migration groups
2. Normalize sidebar content across similar pages

Currently, only Google Gemini is supported. Switching providers requires code changes, making
the app inflexible for teams that prefer or have access to different AI providers.

## Requirements

### Functional Requirements
- FR1: Users must be able to select an AI provider (Gemini, OpenAI, Anthropic, etc.) without
  modifying source code.
- FR2: Users must be able to specify the model name for their chosen provider.
- FR3: Users must be able to supply their API key for the chosen provider.
- FR4: The default behavior (Gemini) must be preserved when no new configuration is provided.
- FR5: Informative error messages must be shown when the model or API key is missing/invalid.

### Non-Functional Requirements
- NFR1: Provider switching must not require changes to any file other than `.env`.
- NFR2: The change must not alter the Streamlit UI.
- NFR3: The change must not alter the function signatures in `ai_call.py` (callers must be unaffected).
- NFR4: Secrets must not be committed to source control.

## User Stories

**US1 — Switching to OpenAI:**
> As a developer who has an OpenAI API key, I want to set `AI_MODEL=openai/gpt-4o` and
> `OPENAI_API_KEY=sk-...` in my `.env` file and run the app without any code changes, so that
> I can use GPT-4o instead of Gemini.

**US2 — Switching to Anthropic:**
> As a developer who prefers Claude, I want to set `AI_MODEL=anthropic/claude-3-5-sonnet-20241022`
> and `ANTHROPIC_API_KEY=sk-ant-...` and have the app work the same way.

**US3 — Using the default (Gemini):**
> As a developer already using Gemini, I want my existing `.env` setup to continue working after
> the update with no changes required on my part.

**US4 — Missing configuration:**
> As a developer who forgets to set the API key, I want a clear error message telling me which
> env var is missing, so I can fix it quickly.

## Problem
The app is tightly coupled to Google Gemini (`google-genai`). All AI calls go through
`ai_crawl_analysis/utilities/ai_call.py`, which hardcodes the Gemini client. Users cannot
switch providers (OpenAI, Anthropic, Ollama, etc.) without code changes.

## Approach
Replace `google-genai` with [LiteLLM](https://github.com/BerriAI/litellm), a lightweight
MIT-licensed package that provides a unified `completion()` interface across 100+ providers.
The provider is selected via a prefix in the model string (e.g., `gemini/gemini-2.5-pro`,
`openai/gpt-4o`, `anthropic/claude-3-5-sonnet`). LiteLLM auto-detects API keys from standard
env vars (`GEMINI_API_KEY`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, etc.).

Provider/model/key will be configured via environment variables only (no Streamlit UI change).

## Constraints
- Minimum changes
- No Streamlit UI changes
- JSON schemas in `/prompts/` are standard JSON Schema — no changes needed
- Keep best practices (no secrets in code, proper error handling)

## Files Changed

### 1. `pyproject.toml`
- Removed `google-genai>=1.19.0`
- Added `litellm>=1.72.0`

### 2. `ai_crawl_analysis/utilities/ai_call.py`
- Removed all `google.genai` / `google-genai` imports and usage
- Rewrote `call_ai()` to use `litellm.completion()`
- Model is read from `AI_MODEL` env var (e.g., `gemini/gemini-2.5-pro-preview-06-05`)
- API key: LiteLLM picks up provider-specific keys automatically from env
  (`GEMINI_API_KEY`, `OPENAI_API_KEY`, etc.)
- Structured output: passes `response_format` with JSON schema (LiteLLM normalizes
  provider differences for structured output)
- Same function signature preserved — callers (`crawl_analysis.py`) required no changes

### 3. `.env.example`
- Replaced `GEMINI_API_KEY=your_api_key_here` with documented multi-provider example:
  ```
  # Set the model using provider/model-name format (LiteLLM convention)
  AI_MODEL=gemini/gemini-2.5-pro-preview-06-05

  # Provide the API key for your chosen provider
  GEMINI_API_KEY=your_gemini_key_here
  # OPENAI_API_KEY=your_openai_key_here
  # ANTHROPIC_API_KEY=your_anthropic_key_here
  ```

## Files NOT Changed
- `crawl_analysis.py` — calls `call_ai()` with same signature, no changes needed
- `streamlit_app.py` — no UI changes requested
- `main.py` — no changes needed
- `/prompts/*.json` — JSON Schema format is provider-agnostic
- All other utilities

## Notes
- The current `response_schema` (Gemini-specific structured output) was replaced with
  LiteLLM's `response_format`. For providers that support JSON mode, this is transparent.
  LiteLLM supports `response_format={"type": "json_schema", ...}` for strict schema enforcement.
- LiteLLM handles provider-specific differences (Gemini uses `generateContent`, OpenAI uses
  `chat/completions`, Anthropic uses `messages`) transparently.
- See the full list of supported providers: https://docs.litellm.ai/docs/providers

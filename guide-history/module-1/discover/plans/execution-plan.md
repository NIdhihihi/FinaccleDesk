# Execution Plan - Module 1

## Files to change

### `gemini_client.py`
Replace the `raise NotImplementedError` line in `call_gemini()` with:
1. A decorated inner function that makes the actual API call
2. Timing logic to measure total duration
3. Response parsing to extract text and token counts
4. Return statement with the required dict structure

No changes to imports, `MODEL_NAME`, `GeminiAPIError`, or the `@traceable` decorator.

## Tests to run

1. **`uv run pytest tests/test_module1.py`**: All tests pass except the live test (which is skipped by default)
2. **`uv run ask.py "What is FinnacleDesk?" --as E012`**: Prints reply with real token counts > 0
3. **`uv run check.py`**: All seven checks pass

## What we will NOT do

- Not changing `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, or `tests/test_module1.py`
- Not adding new dependencies to `pyproject.toml`
- Not logging the API key or response in ways that could leak the key
- Not implementing conversation history (that's Module 3)
- Not implementing image handling (that's Module 2)
- Not adding custom retry logic beyond tenacity's decorators
- Not adding new test files (the locked tests are sufficient)

# Code Generation Plan - Module 1

## Steps

- [x] **Step 1**: Create an inner function `_make_call()` that uses `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and calls `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`

- [x] **Step 2**: Decorate `_make_call()` with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` to handle retries for network and server errors

- [x] **Step 3**: Add timing logic using `time.time()` before and after calling `_make_call()` to measure total duration including retries

- [x] **Step 4**: Extract the reply text from `response.text` (use empty string `""` if missing or None)

- [x] **Step 5**: Read token counts from `response.usage_metadata`: map `prompt_token_count` to `input_tokens`, `candidates_token_count` to `output_tokens`, `total_token_count` to `total_tokens`

- [x] **Step 6**: Return dict with keys `reply`, `usage_metadata`, and `duration`

- [x] **Step 7**: Wrap the inner function call in try/except to catch all retry failures and raise `GeminiAPIError` with the original exception message

- [x] **Step 8**: Add `logger.info()` statements for each retry attempt (tenacity will trigger these automatically)

- [x] **Step 9**: Run `uv run pytest tests/test_module1.py` and verify all tests pass (live test skipped)

- [x] **Step 10**: Run `uv run ask.py "What is FinnacleDesk?" --as E012` and verify real token counts appear in output

- [x] **Step 11**: Run `uv run check.py` and verify all checks pass

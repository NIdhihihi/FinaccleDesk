# Requirements - Module 1: Gemini Call

## Goal
Implement `call_gemini()` so FinnacleDesk can send employee questions to Google's Gemini API, get back answers, and report accurate token counts for cost tracking. The function must handle temporary API failures by retrying, so the desk stays reliable even when Gemini is overloaded.

## Functional Requirements

### FR1: Send question and system instruction to Gemini
The function receives `message_text` (the employee's question) and `system_instruction` (tells Gemini how to behave) and sends both to Gemini's `gemini-3.5-flash-lite` model using the Google GenAI client.

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, message text, and system instruction reach Gemini correctly.

### FR2: Return Gemini's answer text
Extract the answer from Gemini's response and return it in the `reply` field. If Gemini returns no text, use an empty string `""`.

**Test:** `test_it_returns_the_answer` checks the reply field contains Gemini's answer text.

### FR3: Return real token counts from Gemini
Read `prompt_token_count`, `candidates_token_count`, and `total_token_count` from the response's `usage_metadata`. Return them as `input_tokens`, `output_tokens`, `total_tokens`. Never estimate or make up these numbers: LangSmith calculates API cost from them.

**Test:** `test_it_returns_the_real_token_counts` verifies the returned counts match what Gemini reported (12, 5, 17 in the fake).

### FR4: Report total call duration
Measure how long the call took from start to finish, including all retry attempts and waits, in seconds. Return it as `duration`.

**Test:** `test_it_reports_how_long_the_call_took` checks the duration is a number >= 0.

### FR5: Retry failed calls up to 3 attempts
If a call fails (network error, 5xx server error), try again. Allow 3 attempts total, waiting longer between each retry (1 second, then 2, then 4). Use tenacity's `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`.

**Test:** `test_a_failure_is_retried` checks one failure is followed by a successful retry.

### FR6: Raise GeminiAPIError after 3 failures
If all 3 attempts fail, raise `GeminiAPIError` with a message that includes the original exception details. The handler will turn this into a friendly message for the employee.

**Test:** `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising the error.

## Guardrails

### G1: API key never leaves `.env`
The key is read from the environment using `os.getenv("GEMINI_API_KEY")`. It is never printed to console, logged to files, or included in any output.

**Enforcement:** The code only passes the key directly to `genai.Client(api_key=...)`. No logging statements touch the key. The Finish stage runs a grep check on staged files to verify no key was written.

**Test:** Manual inspection of code and the key-check command at Finish.

### G2: Token counts always come from Gemini
The `usage_metadata` values are read directly from Gemini's response. The code never calculates, estimates, or invents these numbers.

**Enforcement:** The only token values in the code are the ones read from `response.usage_metadata`. No fallback or default values.

**Test:** `test_it_returns_the_real_token_counts` asserts the counts match Gemini's response exactly.

### G3: Don't modify given code or locked tests
Only the body of `call_gemini()` in `gemini_client.py` changes. The `@traceable` decorator, imports, and `MODEL_NAME` stay as written. The locked test file `tests/test_module1.py` is never edited.

**Enforcement:** The execution plan lists only `gemini_client.py` as changing.

**Test:** Checklist review at Code Generation Plan and Finish stages.

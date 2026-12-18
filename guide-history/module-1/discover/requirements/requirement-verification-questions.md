# Requirement Verification Questions - Module 1

## Question 1: Timing measurement scope
When measuring the duration of the call, should it include:
- **A) Only the final successful API call time**
- **B) The total time including all retry attempts and waits** (recommended)
- **C) Just the network round-trip, excluding tenacity overhead**
- **D) Other (please describe)**

**Why B is recommended:** From a service desk perspective, users care about total response time, not just the last attempt. This also helps identify when retries are happening frequently.

**[Answer]:**B-Yes, The total time including all retry attempts and waits

---

## Question 2: Response text extraction
If Gemini's response has no text (empty or missing), should `call_gemini()`:
- **A) Return an empty string "" for the reply field** (recommended)
- **B) Raise GeminiAPIError**
- **C) Return a placeholder like "(no response)"**
- **D) Other (please describe)**

**Why A is recommended:** The docstring says 'reply: the answer's text ("" if there is none)', and handler.py can decide how to present an empty reply to the user.

**[Answer]:**A-Yes, Return an empty string "" for the reply field

---

## Question 3: Retry eligibility
Which errors should trigger a retry attempt?
- **A) Only network errors and 5xx server errors** (recommended)
- **B) All exceptions from generate_content()**
- **C) Only RuntimeError (to match the test)**
- **D) Other (please describe)**

**Why A is recommended:** Auth errors (invalid key), quota errors, and malformed requests won't be fixed by retrying. Only transient issues (503 overload, timeouts, network glitches) benefit from retries.

**[Answer]:**

---

## Question 4: GeminiAPIError message content
When all retries fail, the error message should:
- **A) Include the original exception type and message** (recommended)
- **B) Just say "Gemini API unavailable after 3 attempts"**
- **C) Include retry count and duration**
- **D) Other (please describe)**

**Why A is recommended:** Helps debugging when reviewing logs or LangSmith traces, while handler.py still shows users the friendly message.

**[Answer]:**

---

## Question 5: Logging strategy
During retries, should the function:
- **A) Log each retry attempt at INFO level** (recommended)
- **B) Log only the final failure at ERROR level**
- **C) Not log anything (tenacity can handle it)**
- **D) Other (please describe)**

**Why A is recommended:** The existing code has a logger configured, and seeing retry attempts in logs helps diagnose intermittent API issues without adding debugging code.

**[Answer]:**

---

## Question 6: Token count validation
If `usage_metadata` is missing or incomplete in the response, should the function:
- **A) Return zeros for missing token counts**
- **B) Raise GeminiAPIError**
- **C) This can't happen with the real API, so don't handle it** (recommended)
- **D) Other (please describe)**

**Why C is recommended:** Google's API always includes usage_metadata. The tests verify we read it correctly. Adding defensive code for impossible cases adds complexity without value.

**[Answer]:**

---

## Assumptions

1. **Environment**: The `.env` file exists and has a valid `GEMINI_API_KEY` before any real call is made (checked by `check.py`).

2. **Model availability**: `gemini-3.5-flash-lite` is the correct model name for the installed `google-genai` library version.

3. **Response structure**: Gemini's response object has `.text` for the answer and `.usage_metadata` with `prompt_token_count`, `candidates_token_count`, and `total_token_count` attributes.

4. **Tenacity configuration**: The wait times (exponential with multiplier=1, min=1, max=4 seconds) are acceptable for a local help desk where a user might wait a few extra seconds for reliability.

5. **LangSmith tracing**: The `@traceable` decorator automatically reads `usage_metadata` from the returned dict; we just need to structure it correctly with the keys `input_tokens`, `output_tokens`, `total_tokens`.

6. **Concurrency**: Only one call happens at a time per handler request; no need for thread safety or connection pooling in Module 1.

# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by cosine similarity; the best k kept (top-k retrieval) | Finds passages by meaning, not keyword matching - "What is my meal limit?" finds FIN-001 even though it doesn't say "limit" |
| 2 | The rule-ID check | A set of the IDs the search returned, then filter reply mentions against it | Membership check is O(1) - `found_rule_ids()` keeps FIN-099 out in constant time, however many rules the reply invents |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. **Architecture (Modules 1, 3a, 3b, 6):** I built a 4-part system in Module 1: the chat page UI (`ui/index.html`), the FastAPI server (`main.py`), the handler (`handler.py`), and the Gemini client (`gemini_client.py`). The handler receives a message dict with text, history, and image fields, checks for empty input or images (which Module 1 rejects), then calls `call_gemini()` which returns the reply, token counts, and duration. I kept these parts separate so the handler can be tested without calling the real API (using fake clients in tests), and the web server can be replaced with a CLI tool (like `ask.py`) without changing the handler.

2. **Answer correctness (Modules 2, 6):** In Module 2, I implemented RAG (retrieval-augmented generation) so answers come from the Finance handbook, not Gemini's memory. When a question arrives, `search()` in `handbook_search.py` embeds it with Gemini (task type RETRIEVAL_QUERY), queries Chroma for the TOP_K=5 closest rule passages by cosine similarity, and scores each as `max(0, min(1, 1 - distance))` - so a perfect match gets 1.0 and an unrelated passage gets close to 0. The handler passes these passages to Gemini as context. Then `found_rule_ids()` on line 73 of `handbook_search.py` extracts rule IDs the reply mentions (using regex `RULE_ID.findall(reply)`), builds a set of IDs from the passages the search actually found, and filters: only IDs in both lists are kept, in first-mention order with duplicates removed via `dict.fromkeys()`. When I asked "What is my meal limit?", the reply cited FIN-001 (score 0.71), and the citations array held only FIN-001. When I asked "What does rule FIN-099 say?", Gemini correctly said the handbook doesn't contain it, and the response had no "citations" field - `found_rule_ids()` filtered out FIN-099 because it wasn't in the search results. This guarantees a made-up rule ID can never appear as a source.

3. **Safety guardrails (Modules 3a, 3b, 4, 5):** In Module 1, the main safety is in `handler.py` lines 36-45: images are refused before any AI call ("I can only handle text messages for now"), and empty messages return early with no API call. The asker's employee_id comes from the server's authentication (passed into `handle()`), never from the message text the user typed, so a user can't pretend to be someone else.

4. **API failure handling (Module 1):** In `gemini_client.py` line 54, I decorated `_make_call()` with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` from the tenacity library. This means if Gemini returns a 503 "overloaded" error or the network times out, the function waits 1 second and tries again, then 2 seconds, then 4 seconds (exponential backoff). After 3 attempts fail, it raises `GeminiAPIError` and `handler.py` line 90 turns that into "I apologize, but I'm having trouble connecting right now." The test `test_it_gives_up_after_three_attempts` verified exactly 3 attempts are made (4.05s total with fake failures).

5. **Data privacy (Modules 1, 3a):** All sensitive data stays in `.env` - the API keys are read with `os.getenv()` on line 59 of `gemini_client.py` and never logged or printed. The employee data (`data/employees.csv`) is read by the server for display, but Module 1 doesn't send it to Gemini. The handler's system instruction (line 11 of `handler.py`) tells Gemini "Don't pretend to have access to internal systems", and when I tested "What is my meal limit?", Gemini correctly said it has no access rather than making up a number. The asker dict (employee_id and name) is built by the server from authenticated session data, not taken from user input.

6. **Data structures (Modules 2, 3b, 4, 5):** Module 1 uses **exponential backoff** for retries (1s, 2s, 4s) to give busy APIs recovery time. Module 2 added two key data structures: **embedding vectors with cosine similarity** for semantic search, and a **set for constant-time membership checks**. In `search()` (line 44 of `handbook_search.py`), the question is embedded into a 768-dimension vector, Chroma queries the index with `query_embeddings=[embedding], n_results=TOP_K`, and returns passages ranked by cosine distance (how "close" the direction of two vectors are in high-dimensional space). The score is `1 - distance`, clamped to [0, 1]. This finds "What is my meal limit?" matches FIN-001 (Meals) even though "limit" appears in the question but not the rule heading - semantic similarity beats keyword matching. In `found_rule_ids()` (line 73), I build `found_ids = {p["rule_id"] for p in passages}`, a Python set, then filter `mentioned_ids` from the reply: `[rule_id for rule_id in mentioned_ids if rule_id in found_ids]`. Set membership check is O(1) average case, so filtering 10 mentioned IDs against 5 found IDs takes constant time per ID, not linear. When Gemini hallucinated "FIN-099" in a reply, the set check excluded it instantly because FIN-099 wasn't in the 5 passages the search returned. This prevents made-up sources from appearing to users, which is critical for a finance team auditing answers.

7. **Cost and latency (Modules 1-4, 6):** A simple "Hello" costs 61 tokens (39 input + 22 output) and takes 1.02 seconds. A longer question "What is my meal limit?" costs 99 tokens (44 input + 55 output) and takes 1.37 seconds. These numbers come from Gemini's `usage_metadata` which I read on lines 78-82 of `gemini_client.py` and return in the response - LangSmith calculates cost from these real token counts. The Module 1 commit `f5dd3d7` added only the Gemini call implementation; `git diff --stat HEAD~1` shows 352 insertions in 7 files (mostly documentation).

8. **My work and workflow (All modules):** I built the body of `call_gemini()` in `gemini_client.py` following the G.U.I.D.E. classroom workflow recorded in `guide-docs/`: requirements document (6 functional requirements + 3 guardrails), execution plan (1 file changed, 3 tests to run), code generation plan (11 steps with checkboxes), then implementation. Kiro generated requirements questions in `requirement-verification-questions.md` with options A-D and I approved the recommended answers (measure total duration including retries, return empty string for missing text, retry on network/5xx errors, include exception details in GeminiAPIError, log retry attempts, don't handle impossible missing token counts). The commit is tagged `module-1` and the audit trail in `guide-docs/audit.md` has timestamps from `date -u` for every stage.

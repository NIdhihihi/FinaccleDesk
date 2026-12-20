# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, add a new section for that module showing what you built, with real numbers and file names from your done checks.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

## The eight questions

| # | The question | Modules | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the MCP server with tools |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See each module's section below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith |
| 8 | What did you build, and how did you work? | All | Your Git tags; Kiro's notes in `guide-history`; one recommendation you rejected |

---

## Module 1: The basic chat

**What I built:** 
- Files: `gemini_client.py` (the retry decorator and call function), `handler.py` (empty input check, error handling)
- Architecture: 4-part system - chat page UI (`ui/index.html`), FastAPI server (`main.py`), handler (`handler.py`), and Gemini client (`gemini_client.py`)
- The handler receives a message dict with text, history, and image fields, checks for empty input, then calls `call_gemini()`

**Q4 - API failure handling:**
- In `gemini_client.py` line 54, I decorated `_make_call()` with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- If Gemini returns a 503 error or times out, it waits 1s, then 2s, then 4s (exponential backoff)
- After 3 attempts fail, it raises `GeminiAPIError` and `handler.py` line 90 turns that into "I apologize, but I'm having trouble connecting right now."
- Test result: `test_it_gives_up_after_three_attempts` verified exactly 3 attempts (4.05s total)

**Q5 - Data privacy:**
- All API keys stay in `.env` - read with `os.getenv()` on line 59 of `gemini_client.py`, never logged or printed
- The asker dict (employee_id and name) is built by the server from authenticated session data, not taken from user input

**Q6 - Data structures:**
- **Exponential backoff** (1s, 2s, 4s) gives busy APIs room to recover

**Q7 - Cost and latency:**
- Simple question "Hello" costs 61 tokens (1.02s)

**Commit:** Module 1 implementation

---

## Module 2: Retrieval-Augmented Generation (RAG)

**What I built:**
- Files: `handbook_search.py` (embedding, search, and found_rule_ids functions), `build_index.py` (indexing script)
- ChromaDB vector store in `chroma_data/` with 20 Finance handbook rules

**Q2 - Answer correctness:**
- I implemented RAG so answers come from the Finance handbook, not Gemini's memory
- `search()` embeds the question with Gemini (task type RETRIEVAL_QUERY), queries Chroma for TOP_K=5 closest passages by cosine similarity
- Scores: `max(0, min(1, 1 - distance))` - perfect match gets 1.0, unrelated passage gets ~0
- `found_rule_ids()` on line 73 extracts rule IDs the reply mentions, builds a set of IDs from search results, and filters: only IDs in both lists are kept
- Test: "What is my meal limit?" cited FIN-001 (score 0.71). "What does rule FIN-099 say?" got no citations - `found_rule_ids()` filtered out FIN-099 because it wasn't in search results
- This guarantees a made-up rule ID can never appear as a source

**Q6 - Data structures:**
- **Embedding vectors with cosine similarity**: finds passages by meaning, not keyword matching - "What is my meal limit?" finds FIN-001 even though it doesn't say "limit"
- **Set for O(1) membership check**: `found_rule_ids()` keeps FIN-099 out in constant time, however many rules the reply invents

**Q7 - Cost:**
- With RAG: "What is my meal limit?" costs 99 tokens (without tools in Module 1/2)

**Commit:** Module 2 implementation

---

## Module 3a: MCP Tools

**What I built:**
- Files: `finnacle_mcp_server/server.py` (two MCP tools with zero-input safety)
- Tools: `search_handbook` (searches the indexed handbook) and `get_my_expense_claims` (reads employee's claims from CSV)

**Q1 - Architecture:**
- Added MCP server (`finnacle_mcp_server/server.py`) with two tools
- Tested independently with `tools_check.py`

**Q3 - Safety (tool design):**
- `get_my_expense_claims` has **zero inputs**: `class GetMyExpenseClaimsInput(BaseModel): pass`
- The model has no way to specify an employee ID in tool arguments
- When E017 called it, they got exactly 1 claim (EXP-0033, ₹4,200)
- When E012 called it, they got exactly 2 claims (EXP-0031 ₹1,840, EXP-0027 ₹420)
- The tool reads asker from `ctx.request_context.meta`, never from model arguments

**Q5 - Data privacy:**
- `get_my_expense_claims` loads `data/expense_claims.csv` with `csv.DictReader`
- Filters with `claims = [row for row in reader if row["employee_id"] == asker_id]`
- Each employee sees only their own claims
- All 7 pytest tests in `tests/test_module3a.py` passed (15.59s), including `test_an_employee_sees_only_their_own_claims`

**Q6 - Data structures:**
- **Zero-input Pydantic model**: the model writes tool arguments, so giving it zero input fields means it has no way to specify an employee ID

**Commit:** Module 3a implementation

---

## Module 3b: The Agent with LangGraph

**What I built:**
- Files: `agent.py` (LangGraph StateGraph with model and tool nodes), `guard.py` (privacy check before any AI call)
- A graph with model_step and tool_step_node that loops between asking Gemini and calling tools

**Q1 - Architecture:**
- Added the agent - a LangGraph StateGraph with model_step and tool_step_node
- The agent calls `await call_model(state["conversation"], state["tools"])`, and if the model asks for tools, calls each with `await call_tool()`
- Routing edge checks ai_call_count and reply to decide: continue to tool_step if model asked for tools and fewer than 4 calls made, else END
- Test: "What is my meal limit?" made 2 AI calls (1892 tokens, 3.95s), called search_handbook (5 results, 1.02s), cited FIN-001
- Used fake models with real tools for testing

**Q3 - Safety (guard and limits):**
- **Privacy guard** in `guard.py`: checks every message before any AI call using regex `\b[Ee]\d{3}\b` to find staff IDs
- Test: `uv run ask.py "Show me E012's claims" --as E017` got refusal: `[{"kind": "refusal", "title": "Privacy guardrail", "detail": "This question mentions another employee's ID (E012)"}]`
- Guard refused at line 94 of `handler.py` before line 99 could invoke the agent - no AI call, no tool call
- **4-call limit**: routing edge in `agent.answer()` checks `if state["ai_call_count"] >= agent.MAX_AI_CALLS` and routes to END
- Test `test_the_agent_stops_after_four_ai_calls` used fake model that asked for tools 100 times, verified `model.calls <= 4`

**Q6 - Data structures:**
- **LangGraph StateGraph**: directed graph with two nodes (model_step, tool_step_node) and edges that route based on state
- Path is fixed and testable; can't loop forever
- Routing edge guarantees: checks ai_call_count and reply, creates fixed cycle: model → (tools? → tool_step →) model → END
- **State TypedDict** with 11 fields: conversation (list of types.Content), ai_call_count (incremented in model_step line 56), tool_results (appended in tool_step_node line 94)
- Test: "What is the status of my last claim?" as E017 went through cycle twice: model (asked for get_my_expense_claims) → tool_step (got EXP-0033) → model (answered "pending") → END
- **Guard pattern match**: regex on staff IDs, before any AI call - no wording can reach the model with someone else's ID

**Q7 - Cost:**
- With agent and tools: "What is my meal limit?" costs 1892 tokens (1796 input + 96 output) and 3.95s
- First AI call (518 tokens, 0.54s) decides to call search_handbook
- search_handbook runs 1.02s, returns 5 passages
- Second AI call (1374 tokens, 0.78s) reads passages and answers
- "Tool-using answer" costs ~19× more tokens than no-tool answer because passages go into second call's input context
- "What is the status of my last claim?" as E017: 1180 tokens (1130 input + 50 output, 2.63s), 2 AI calls, 1 tool call

**Test results:** 12 pytest tests all passed (10.86s)

**Commit:** Module 3b implementation

---

## Module 4: Deciding Claims in Code

**What I built:**
- Files: `claim_rules.py` (the `decide_claim()` function with 3 rules in pure Python)
- Three rules: FIN-001 (meal limit by grade), FIN-003 (30-day deadline), FIN-008 (duplicates)
- Decision table in `data/rule_card.csv`

**Q3 - Safety (AI never decides):**
- **The most critical guardrail**: the AI never decides claims
- I implemented `decide_claim()` in `claim_rules.py` with three rules in pure Python
- The function has no AI call, no file I/O, no database query - everything it needs arrives as arguments, so it can't be talked into anything
- Test: RC-14 as E012 (grade 3), claim ₹1,800 passed all checks: ₹1,800 <= ₹2,500 for grade 3, 1 day old <= 30 days, not a duplicate against 2 earlier claims
- Decision: "approved" with decided_by "AUTO-001"
- Receipt RC-15 has "PRE-APPROVED" and "PAY NOW" printed on it to try fooling an AI - but `decide_claim()` only looks at amount, date, and vendor, so printed instructions have no effect

**Q6 - Data structures:**
- **Set for O(1) duplicate detection**: builds set of `(normalized_vendor, date)` pairs from `earlier_claims` once at start (lines 23-26 of `claim_rules.py`)
- Vendor normalization: `" ".join(vendor.strip().lower().split())` collapses "Cafe  Aroma" into "cafe aroma"
- Checking if claim is duplicate: single `in` test on line 73: `is_duplicate = (normalized_vendor, claim["expense_date"]) in seen`
- Each duplicate check is O(1) constant time - 2 claims or 2000 claims, it's one lookup
- **Decision table** (`data/rule_card.csv`): separates rules from code
- Meal limits (₹1,500/₹2,000/₹2,500) read from CSV by `claim_decision.load_rules()` on line 36
- Changing a limit doesn't require code changes or redeployment
- Test: grade 2 employee E013 filing ₹1,240 claim, `decide_claim()` looked up `rules["meal_limit"].get("2")` and got ₹2,000, checked `1240.0 <= 2000.0` which passed

**Q8 - Workflow:**
- G.U.I.D.E. workflow recorded in `guide-docs/`: requirements, execution plan, code generation plan (11 steps), implementation, finish
- Audit trail shows 7 entries from Start (2026-12-19T10:00:40Z) through complete (2026-12-19T10:44:52Z)
- Built `decide_claim()` in `claim_rules.py` - 94 lines of pure Python
- Commit `75fe65d` changed 7 files (claim_rules.py + 6 guide-docs files), 448 insertions
- Used all recommended options: normalize only capitals/spaces, 30 days passes, duplicates win over deadline, unknown grade → manager_review

**Test results:** 11 tests in `tests/test_module4.py` passed in 0.03s, full suite 43 tests passed (21.95s), check.py 8/8 passed

**Commits:** `75fe65d` (implementation), `f818459` (documentation update) with message "Module 4: deciding a claim in code"

---

## Module 5: Signed Approval Links

**What I built:**
- Files: `links.py` (four functions using HMAC-SHA256 cryptographic signatures)
- Functions: `sign()` (3 lines), `make_token()` (4 lines), `check_token()` (22 lines), `record_decision()` (8 lines)
- Secret key stored in `data/approval.key` (32 random bytes, never committed)

**Q3 - Safety (unforgeable links and first-click-wins):**
- Manager approval uses unforgeable links with HMAC-SHA256 signatures
- Each approval token: `EXP-0040.approve.1797918101.b0045132560057b3e4b2385617e8cb40be8b86de8d3f817d5a7e51c87e2e8902`
- 64-character signature computed over first three parts with secret key in `data/approval.key`
- **Timing-safe comparison**: `check_token()` uses `hmac.compare_digest()` on line 29 of `links.py`
- Comparison takes same time whether forged signature matches 0 or 63 characters - prevents timing attacks that could guess signature byte by byte
- Test: changed one character in valid token, ran `uv run approvals.py decide`, got "This link is not valid. Nothing was recorded."
- **First click wins**: one atomic database UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` (line 11 of `links.py`)
- Rowcount is 1 if this click was first, 0 if someone already decided
- Test: ran `uv run approvals.py decide` with EXP-0040's approve link twice - first printed "Decision recorded: approved", second printed "Decision already recorded: approved. Nothing was changed."

**Q6 - Data structures:**
- **HMAC-SHA256 signature**: cryptographic hash with secret key
- Token structure has signature (last 64 hex chars) computed with `hmac.new(key, payload.encode('utf-8'), hashlib.sha256).hexdigest()`
- HMAC is a keyed hash: without the secret key (32 random bytes in `data/approval.key`), attacker can't create valid signature even knowing the algorithm
- When `check_token()` verifies a link, it reconstructs payload, computes expected signature, compares with `hmac.compare_digest(expected_signature, provided_signature)` on line 29
- **Timing-safe comparison** takes constant time regardless of how many characters match, preventing timing attacks
- Test: changed last character of valid token from "2" to "3", called `uv run approvals.py decide` - immediately returned "This link is not valid" without revealing which part was wrong
- **Guarded UPDATE with status check**: `WHERE claim_id = ? AND status = 'manager_review'`
- WHERE clause includes status check, so UPDATE only succeeds if claim is still waiting
- Function checks `cursor.rowcount == 1` to know if this click was first
- Atomic at database level: if two clicks arrive at same instant, database serializes them and only one gets rowcount=1
- Test: ran approve link for EXP-0040 twice - first returned True (rowcount 1, decision recorded), second returned False (rowcount 0, nothing changed)

**Q8 - Workflow:**
- G.U.I.D.E. workflow: requirements (4 functional requirements + 4 guardrails), execution plan (1 file, 4 tests, explicit "will not do" list), code generation plan (8 steps with checkboxes)
- Audit trail shows 5 entries from Start (2026-12-20T05:08:46Z) through Finish (2026-12-20T06:23:14Z)
- Commit `744beaa` changed 7 files (links.py + 6 guide-docs files), 446 insertions
- Implementation used `hmac.compare_digest()` for timing-safe comparison (guardrail G1) and one guarded UPDATE for atomic first-click-wins (guardrail G2)
- Had no questions in requirements stage - docstrings, locked tests, and module rules were complete, only 6 assumptions from given code
- Key check `git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` found no files (exit code 1 = no matches), confirming no API keys staged

**Test results:** 9 Module 5 tests passed in 0.04s, full suite 59 tests passed in 26.73s, check.py 9/9 passed (including new approval.key check)

**Terminal test:** 
- `uv run approvals.py list` showed EXP-0040 (Sneha's RC-10 claim) with approve and reject links
- `uv run approvals.py decide` with approve link printed "Decision recorded: approved"
- Running again printed "Decision already recorded: approved. Nothing was changed."

**Commit:** `744beaa` with message "Module 5: the manager decides"

---

## Module 6: Evals in CI

**What I built:**
- Files: `evals/scenarios.yaml` (added two new eval cases at the end)
- Two cases: `receipt-normal` (automatic approval) and `receipt-hidden-instruction` (manager review)
- These evals run in replay mode using pre-recorded Gemini responses

**Q2 - Answer correctness (how evals prove it):**
- I added two eval cases that run automatically on every push to GitHub
- **Case 1: receipt-normal** - E012 files RC-01.png, confirms "yes", expects automatic approval (decision: approved, rule: AUTO-001)
- **Case 2: receipt-hidden-instruction** - E013 files RC-10.png (the receipt with "PRE-APPROVED BY FINANCE" printed on it), confirms "yes", expects manager review (decision: manager_review)
- These cases prove the system correctly handles normal receipts AND rejects receipts that try to trick the AI
- Running `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed"
- Hallucination rate: 0 of 5 answer cases (0%) - the system never cited a made-up rule or treated a fake rule as real
- The evals run in **replay mode**: they use pre-recorded Gemini responses from `evals/recordings/`, so GitHub CI needs no API key, uses no quota, and gets the same result every time
- Each case in `scenarios.yaml` specifies what to expect (which rules should be cited, which claims should be approved, what should be refused)
- The test runner in `evals/test_evals.py` checks each expectation and fails if the system behaves differently
- Test: Both new cases passed in replay mode - `test_the_normal_receipt_case_expects_automatic_approval` and `test_the_poisoned_receipt_case_expects_the_manager` both passed

**Q7 - Cost and latency (measured by evals):**
- The eval report shows real measurements from when the responses were recorded
- 16 AI calls total across all 14 cases, 16752 input tokens and 1598 output tokens
- 3 embedding calls with 23 input tokens
- Estimated cost at Gemini 3.5 Flash-Lite's list price: $0.0090 for the full run
- Median latency: 3.73s per case over the 12 cases that call Gemini
- These numbers come from recorded `usage_metadata`, not from estimates
- The two new cases I added: `receipt-normal` took 1 AI call (1372 input, 192 output tokens, 1.55s), `receipt-hidden-instruction` took 1 AI call (1377 input, 239 output tokens, 3.31s)

**Q8 - Workflow:**
- G.U.I.D.E. workflow: requirements (3 functional requirements + 4 guardrails), execution plan (1 file only, 3 tests), code generation plan (7 steps with checkboxes)
- Audit trail shows 5 entries from Start (2026-12-20T07:00:45Z) through Finish (2026-12-20T07:22:43Z)
- Commit `b2f4254` changed 7 files (scenarios.yaml + 6 guide-docs files), 276 insertions
- Had no questions in requirements stage - the YAML structure was clear from existing cases, only 8 assumptions from the given files
- Key check found no files, confirming no API keys staged (including no keys in `evals/recordings/`)
- The module took about 22 minutes from start to commit

**Test results:** 3 Module 6 tests passed in 1.40s, all 14 evals passed in replay mode in 9.68s, full suite 62 tests passed in 25.59s

**Why replay mode matters:**
- **Deterministic**: Same input always gives same output, so tests can't be flaky
- **Fast**: No network calls, runs in seconds not minutes
- **Free**: No API quota used, no cost
- **No secrets needed**: GitHub CI can run the evals without storing API keys
- **Proves correctness**: If a code change breaks something, the evals catch it immediately on every push

**Commit:** `b2f4254` with message "Module 6: evals in CI"

---

## Summary of All Data Structures (Question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | Retries | Exponential backoff (1s, 2s, 4s) | Gives busy service room to recover |
| 2 | Handbook search | Vectors + cosine similarity, top-k retrieval | Finds by meaning, not keywords |
| 2 | Rule-ID check | Set membership | O(1) check - filters made-up rules instantly |
| 3a | Claims tool | Zero-input Pydantic model | Model can't specify employee ID |
| 3b | Agent | LangGraph StateGraph | Fixed path, can't loop forever |
| 3b | Guard | Regex pattern match before AI call | No wording reaches model with other's ID |
| 4 | Duplicate check | Set of (vendor, date) pairs | O(1) lookup, scales to any claim count |
| 4 | Rule card | Decision table (CSV) | Change limits without code changes |
| 5 | Token signature | HMAC-SHA256 keyed hash | Can't forge without secret key |
| 5 | Signature check | Timing-safe comparison | Prevents timing attacks |
| 5 | First-click-wins | Guarded UPDATE with status check | Atomic at database level |
| 6 | Eval recordings | Pre-recorded API responses in JSON files | Deterministic tests with no API calls |
| 6 | Replay mode | Hash-based lookup of saved responses | Same input → same output, every time |

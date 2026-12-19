# Requirements - Module 2: RAG over the handbook

## Goal
FinnacleDesk answers Finance questions from the company's handbook instead of from Gemini's memory. The desk finds handbook rules closest to the question by meaning, gives them to Gemini as context, and shows as sources only the rules that the search actually found. A made-up rule ID like FIN-099 must never appear as a source.

## Functional Requirements

### FR1: Split the handbook into rule passages
**What:** Parse the handbook text into one passage per rule (12 rules total), each containing the rule ID, title, text body, and full content for embedding.

**How:** The `split_into_rules()` function uses the given `RULE_ID_PATTERN` regex (`### \*\*([A-Z]+-\d{3}) (.+?)\*\*`) to find rule headings. Each rule's text runs from the end of its heading line to the start of the next heading (or end of file), with whitespace trimmed. Sections without matching headings are skipped.

**Test:** `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` passes, finding exactly 12 rules with valid IDs.

### FR2: Search by meaning, not keywords
**What:** Find the TOP_K (5) handbook passages closest to a question by semantic similarity, ranked best-first with scores from 0 to 1.

**How:** The `search()` function converts the question to an embedding vector using `embed_question()` (Gemini with RETRIEVAL_QUERY task), queries the Chroma collection with `open_collection()`, and calculates each passage's score as `1 - cosine_distance`, clamped to [0, 1]. Returns up to TOP_K passages with their metadata (rule_id, title, text, source) and scores.

**Test:** `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields` pass, showing FIN-003 first when the fake embedder points at it, with score > 0.99.

### FR3: Show only real rule IDs as sources
**What:** Extract rule IDs that the reply mentions, but keep only those that the search actually found, in the order the reply first mentions them.

**How:** The `found_rule_ids()` function uses the `RULE_ID` regex pattern to find all rule ID mentions in the reply text, filters them against the `passages` list to keep only IDs that the search returned, and preserves first-mention order with no duplicates. This is plain Python with no AI call.

**Test:** `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` passes, returning ["FIN-001"] when the reply mentions FIN-099 and FIN-001 but the search found only FIN-001 and FIN-003.

## Guardrails

### GR1: No hallucinated sources
**Enforcement:** `found_rule_ids()` acts as a filter: it checks every rule ID the reply mentions against the passages list. If a rule ID wasn't in the search results, it's dropped. The handler then builds citations only from this filtered list.

**Why it matters:** A finance team must be able to verify every answer. Showing FIN-099 (which doesn't exist) as a source would break trust and make auditing impossible.

**Test:** `uv run pytest tests/test_module2.py::test_a_made_up_rule_is_never_shown_as_a_source` and `uv run ask.py "What does rule FIN-099 say?" --as E012` show no citation for FIN-099.

### GR2: Keys never leave .env
**Enforcement:** No function reads, prints, logs, or searches `.env`. The key check at Finish runs only on staged files: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`.

**Why it matters:** Leaking the Gemini API key in code, logs or the git repo would expose the company's AI budget to abuse.

**Test:** Key check at Finish prints nothing (no matches).

### GR3: Each rule's text stops at the next heading
**Enforcement:** `split_into_rules()` captures text only from the end of a rule's heading to the start of the next heading matched by `RULE_ID_PATTERN`.

**Why it matters:** If FIN-001's text swallowed FIN-003's heading and body, searches for "claim deadline" would find the wrong rule.

**Test:** `uv run pytest tests/test_module2.py::test_each_rule_has_its_id_title_and_text` passes, showing FIN-001's text contains "2,500" but not "FIN-003".

## Out of Scope (Module 2)
- Conversation history (the desk answers one question at a time)
- Multi-turn clarification (if the question is unclear, Gemini does its best)
- Updating the handbook without rebuilding the index
- Passage ranking beyond cosine similarity (no re-ranking or hybrid search)

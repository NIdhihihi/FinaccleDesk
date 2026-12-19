# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py`
**Function:** `split_into_rules(text)`  
**Changes:** Fill the function body to parse the handbook into 12 rule passages.
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings with their positions
- Extract text between each heading and the next (or end of file)
- Build dict for each rule with `rule_id`, `title`, `text`, and `full_content`
- Return list of rule dicts in handbook order

### 2. `handbook_search.py`
**Function:** `search(question)`  
**Changes:** Fill the function body to find the TOP_K closest passages.
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Query the collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract passages from query results with metadata fields
- Calculate score as `max(0, min(1, 1 - distance))` for each passage
- Return list of passage dicts with rule_id, title, text, source, and score

**Function:** `found_rule_ids(reply, passages)`  
**Changes:** Fill the function body to filter rule IDs.
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- Build set of rule IDs from passages for fast lookup
- Filter reply IDs to keep only those in the passages set
- Preserve first-mention order and remove duplicates
- Return list of filtered rule IDs

## Files NOT Changed
- `handler.py` - already calls `search()` and `found_rule_ids()`
- `gemini_client.py` - Module 1 is complete
- `main.py`, `ask.py`, `check.py` - CLI and server work as-is
- `ui/` - chat page works as-is
- `tests/test_module2.py` - locked test file
- `.env` - keys stay unchanged
- `pyproject.toml` - chromadb pinned at 1.5.9

## Tests to Run

### During development
1. `uv run pytest tests/test_module2.py -v` - run all module 2 tests (live test skipped)
2. `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules -v` - verify splitting
3. `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first -v` - verify search scoring

### Final verification (all 5 success criteria)
1. `uv run pytest tests/test_module2.py` - all tests pass (live skipped)
2. `uv run build_index.py` - ends with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - shows no citation for FIN-099
5. `uv run check.py` - all lines PASS

## What We Will NOT Do
- Change the embedding model or add re-ranking
- Modify the given helper functions
- Add conversation history or multi-turn features
- Change library versions or add new dependencies
- Create extra test files (the locked tests are sufficient)

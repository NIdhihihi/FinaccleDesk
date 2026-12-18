# Code Generation Plan - Module 2

## Implementation Steps

### Part 1: `split_into_rules()` in build_index.py

- [x] **Step 1:** Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their match objects
- [x] **Step 2:** Store each match's start position and extract rule_id (group 1) and title (group 2)
- [x] **Step 3:** For each rule, calculate where its text starts (end of heading line) and ends (start of next heading or end of text)
- [x] **Step 4:** Extract and strip the text for each rule between start and end positions
- [x] **Step 5:** Build the full_content string as `f"{rule_id} {title}\n\n{text}"`
- [x] **Step 6:** Return list of dicts with rule_id, title, text, and full_content fields

### Part 2: `search()` in handbook_search.py

- [x] **Step 7:** Call `embedding = embed_question(question)` to get the question vector
- [x] **Step 8:** Call `collection = open_collection()` to get the Chroma collection
- [x] **Step 9:** Query with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] **Step 10:** Extract ids, distances, and metadatas from the query result
- [x] **Step 11:** For each passage, calculate score as `max(0, min(1, 1 - distance))` and build dict with rule_id, title, text, source from metadata, plus score
- [x] **Step 12:** Return the list of passage dicts (already in best-first order from Chroma)

### Part 3: `found_rule_ids()` in handbook_search.py

- [x] **Step 13:** Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply text
- [x] **Step 14:** Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] **Step 15:** Filter the reply IDs to keep only those in the passages set, preserving order
- [x] **Step 16:** Remove duplicates while preserving first-mention order (use dict.fromkeys() trick)
- [x] **Step 17:** Return the filtered list as a regular list

### Part 4: Testing

- [x] **Step 18:** Run `uv run pytest tests/test_module2.py -v` and verify all tests pass (live test skipped)
- [x] **Step 19:** Run `uv run build_index.py` and verify it ends with "Rules indexed: 12"
- [x] **Step 20:** Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] **Step 21:** Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no citation for FIN-099
- [x] **Step 22:** Run `uv run check.py` and verify all lines pass

## Notes

- **Why finditer?** We need both the matched text and its position in the document to know where each rule's body starts and ends.

- **Why max(0, min(1, ...)) for score?** Cosine distance should be 0-2, but we clamp the score just in case to guarantee it's always between 0 and 1 as the requirements state.

- **Why dict.fromkeys()?** It's a Python trick to remove duplicates from a list while preserving order: `list(dict.fromkeys(items))` keeps the first occurrence of each item.

- **Test order matters:** We test the functions bottom-up (split first, then search, then the integration), but the final tests run top-down (ask.py uses all three functions).

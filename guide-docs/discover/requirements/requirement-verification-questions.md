# Requirements Verification Questions - Module 2

## Questions

### Q1: How should `split_into_rules()` handle rules without a matching heading pattern?
If the handbook text has sections that don't match `RULE_ID_PATTERN` (like the intro or "How to claim" section), should they be:

**A.** Ignored completely (only split out the 12 rules with IDs)  
**B.** Included as separate passages without rule IDs  
**C.** Attached to the previous rule  
**D.** Other (please describe)

**[Recommended: A]** - The tests expect exactly 12 rules, so non-matching sections should be skipped.

[Answer]:

---

### Q2: What should `search()` do if the Chroma collection returns fewer than TOP_K results?
If the handbook has only 12 rules but TOP_K is 5, Chroma will return all 12. But what if the index had fewer passages than TOP_K?

**A.** Return whatever Chroma gives (could be fewer than TOP_K)  
**B.** Pad with empty passages up to TOP_K  
**C.** Raise an error  
**D.** Other (please describe)

**[Recommended: A]** - Return the actual results; TOP_K is a maximum, not a requirement.

[Answer]:

---

### Q3: Should the score calculation handle negative cosine distances?
Chroma uses cosine distance (0 to 2, where 0 is identical). The score formula is `1 - distance`. If distance is ever > 1, the score could go negative.

**A.** Clamp the score to [0, 1] range using max(0, min(1, score))  
**B.** Trust that cosine distance is always 0-2 and don't clamp  
**C.** Raise an error if score is out of range  
**D.** Other (please describe)

**[Recommended: A]** - The requirements say "kept between 0 and 1", so clamp for safety.

[Answer]:

---

### Q4: In `found_rule_ids()`, how should we match rule IDs in the reply text?
The reply might have "FIN-001", "FIN-001)", "see FIN-001." or even "FIN-099 (made up)".

**A.** Use the given `RULE_ID` regex pattern to find all matches, then filter against the passages  
**B.** Look for exact word matches only  
**C.** Parse sentences and look for capitalized patterns  
**D.** Other (please describe)

**[Recommended: A]** - The `RULE_ID` regex is already defined in `handbook_search.py` for this purpose.

[Answer]:

---

### Q5: Should `found_rule_ids()` preserve duplicate rule IDs if the reply mentions them multiple times?
If the reply says "FIN-001 covers meals (FIN-001)", should the result be:

**A.** ["FIN-001"] - unique IDs only, in order of first mention  
**B.** ["FIN-001", "FIN-001"] - all mentions preserved  
**C.** Other (please describe)

**[Recommended: A]** - The requirements say "in the order the reply first names them", implying uniqueness.

[Answer]:

---

### Q6: What should `search()` return if the question embedding fails?
If `embed_question()` raises an exception (network issue, API key problem):

**A.** Let the exception propagate up to `handler.py`  
**B.** Return an empty list  
**C.** Retry the embedding call  
**D.** Other (please describe)

**[Recommended: A]** - Handler.py already has error handling; let it deal with failures.

[Answer]:

---

## Assumptions

1. **The handbook format is stable**: The given `RULE_ID_PATTERN` matches all rule headings in the saved handbook exactly as shown (`### **FIN-001 Meals**`).

2. **Chroma returns distances correctly**: The collection was created with `metadata={"hnsw:space": "cosine"}`, so the `distances[0]` list in query results contains cosine distances.

3. **One passage per rule is sufficient**: We don't need to split long rules into smaller chunks; each rule becomes exactly one passage.

4. **The order matters for citations**: The student guide says citations should appear "in the order the reply first names them", so we preserve mention order.

5. **The 12 rules are FIN-001, FIN-003, FIN-004, FIN-005, FIN-006, FIN-007, FIN-008, FIN-009, FIN-010, FIN-011, FIN-014, and AUTO-001**: Based on reading the saved handbook file.

6. **No authentication changes**: The `.env` file already has `GEMINI_API_KEY`, and we're not adding or changing any keys.

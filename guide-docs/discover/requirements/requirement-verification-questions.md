# Requirements Verification Questions - Module 3a

## Questions

### Q1: What should the tool return when an employee has no claims?
If E999 (unknown employee) or a new employee with no claims calls the tool:

**A.** Return an empty list `[]`  
**B.** Return an error message  
**C.** Return `{"claims": [], "message": "No claims found"}`  
**D.** Other (please describe)

**[Recommended: A]** - The tests expect an empty list, and that's the simplest response.

[Answer]:

---

### Q2: How should dates be formatted in the returned JSON?
The CSV has dates like "2026-12-07":

**A.** Keep as strings in YYYY-MM-DD format  
**B.** Convert to ISO 8601 with time (2026-12-07T00:00:00Z)  
**C.** Convert to epoch timestamps  
**D.** Other (please describe)

**[Recommended: A]** - The rules say "dates as YYYY-MM-DD", and strings are simpler than datetime objects.

[Answer]:

---

### Q3: Should the tool validate that the asker_id exists in employees.csv?
If asker_id is "E999" (not in employees.csv):

**A.** Return an empty list (no claims for this employee)  
**B.** Raise an error "Unknown employee"  
**C.** Check employees.csv and reject unknown IDs  
**D.** Other (please describe)

**[Recommended: A]** - The test `test_an_unknown_employee_gets_no_claims` expects `[]`. The tool doesn't need to know about employees, only claims.

[Answer]:

---

### Q4: What error message should appear when asker_id is missing from _meta?
If `getattr(ctx.request_context.meta, "asker_id", None)` returns None:

**A.** "No asker_id in request metadata"  
**B.** "Authentication required"  
**C.** "Missing asker information"  
**D.** Other (please describe)

**[Recommended: C]** - The test checks that "asker" is in the error message (lowercase), and this is clearest for the model.

[Answer]:

---

### Q5: Should the tool handle CSV parsing errors gracefully?
If expense_claims.csv is missing or malformed:

**A.** Let the exception propagate (MCP will wrap it)  
**B.** Return an empty list  
**C.** Return an error message in the tool result  
**D.** Other (please describe)

**[Recommended: A]** - If the data file is broken, the desk can't work. Fail fast and let operations fix it.

[Answer]:

---

### Q6: How should amount values be represented in the JSON?
The CSV has amounts like "4200" (rupees as integers):

**A.** Keep as integers  
**B.** Convert to floats (4200.0)  
**C.** Format as strings with currency symbol ("₹4200")  
**D.** Other (please describe)

**[Recommended: A]** - The description says "amounts in rupees" and integers are simpler. The model can format them if needed.

[Answer]:

---

## Assumptions

1. **CSV structure is stable**: The expense_claims.csv has exactly these columns: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on. Any extra columns are ignored.

2. **Newest first means by expense_date**: The requirement "newest first" means sorted by expense_date descending, not submitted_on. If two claims have the same expense_date, their order doesn't matter.

3. **Status values are as-is**: The tool returns status exactly as written in the CSV ("approved", "pending", "rejected"), without validation or transformation.

4. **The decided_by field can be empty**: For pending claims, decided_by is blank in the CSV. The tool returns it as an empty string.

5. **MCP meta is always present**: The ctx.request_context.meta object exists but may not have asker_id. We use getattr() with a default of None to check.

6. **The CSV file path is relative to the server's working directory**: The server runs from the project root, so `data/expense_claims.csv` is the correct path.

7. **No pagination needed**: Even if an employee has 100 claims, return them all. Module 3a has no limit on result size.

8. **Logging goes to stderr**: The server uses `logging.getLogger(__name__)` which FastMCP configures to write to stderr, not stdout.

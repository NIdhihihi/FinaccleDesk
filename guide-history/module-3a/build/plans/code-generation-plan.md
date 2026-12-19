# Code Generation Plan - Module 3a

## Implementation Steps

### Part 1: Pydantic Input Model (empty)

- [x] **Step 1:** Define `GetMyExpenseClaimsInput(BaseModel)` class with `pass` (no fields)

### Part 2: Tool Function Declaration

- [x] **Step 2:** Add `@mcp.tool()` decorator
- [x] **Step 3:** Define function signature: `get_my_expense_claims(ctx: Context) -> str:`
- [x] **Step 4:** Write comprehensive docstring for the AI model covering:
  - What it returns (asker's claims, newest first, no input needed)
  - Each field and its format (claim_id example, dates YYYY-MM-DD, amounts as integer rupees)
  - Status values (approved, pending, rejected)
  - That decided_by may be empty for pending claims

### Part 3: Get Asker from Meta

- [x] **Step 5:** Call `asker_id = asker_id_from(ctx)` to read from `_meta`
- [x] **Step 6:** Add check: `if asker_id is None: raise ValueError("Missing asker information")`
- [x] **Step 7:** Log with `logger.info("get_my_expense_claims called by %s", asker_id)`

### Part 4: Load and Filter Claims

- [x] **Step 8:** Import `csv` and `Path` modules at the top
- [x] **Step 9:** Define `claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] **Step 10:** Open file with `open(claims_file, encoding="utf-8")` and csv.DictReader
- [x] **Step 11:** Filter claims: `claims = [row for row in reader if row["employee_id"] == asker_id]`

### Part 5: Sort and Transform

- [x] **Step 12:** Sort by expense_date descending: `claims.sort(key=lambda c: c["expense_date"], reverse=True)`
- [x] **Step 13:** Convert amount field to int for each claim: `c["amount"] = int(c["amount"])`
- [x] **Step 14:** Keep all 8 fields as-is (no field removal or renaming)

### Part 6: Return JSON

- [x] **Step 15:** Return `json.dumps(claims, ensure_ascii=False)`

### Part 7: Testing

- [x] **Step 16:** Run `uv run pytest tests/test_module3a.py::test_the_tool_exists -v`
- [x] **Step 17:** Run `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs -v`
- [x] **Step 18:** Run `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims -v`
- [x] **Step 19:** Run `uv run pytest tests/test_module3a.py::test_claims_come_newest_first -v`
- [x] **Step 20:** Run `uv run pytest tests/test_module3a.py -v` (all tests)
- [x] **Step 21:** Run `uv run tools_check.py --as E017` and verify shows EXP-0033 only
- [x] **Step 22:** Run `uv run tools_check.py --as E012` and verify shows EXP-0031, EXP-0027 (E012's claims)
- [x] **Step 23:** Run `uv run check.py` and verify all lines PASS

## Notes

- **Why no input model validation?** Even though the model is empty, defining it shows the pattern and makes the tool's "no inputs" explicit in code.

- **Why Path(__file__).parent.parent?** The server runs from `finnacle_mcp_server/server.py`, so parent.parent gets to the project root where `data/` is.

- **Why sort by expense_date, not submitted_on?** "Newest first" means the most recent expense, not when it was submitted.  Expense date is what matters for financial reporting.

- **Why convert amount to int?** The CSV stores amounts as strings like "4200". Converting to int makes them easier for the model to work with (sum, compare) and matches the description "integer rupees".

- **Why ensure_ascii=False in json.dumps()?** Indian names and vendors may have Unicode characters. Keeping them readable is better than escaped sequences like \u0905.

- **Why log the asker_id?** Following the pattern from search_handbook - it helps debug tool calls and audit which employees are using the tool.

"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.

class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims (no fields - tool takes no input)."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the authenticated employee's expense claims.

    No input required - automatically returns claims for the employee who is asking.
    
    Returns: JSON list of the asker's expense claims, newest first (by expense_date). Each claim has:
    - claim_id: string, e.g., "EXP-0033"
    - employee_id: string, the employee who submitted it
    - expense_date: string in YYYY-MM-DD format, when the expense occurred
    - vendor: string, merchant or service name
    - category: string, one of: meal, local_conveyance, or client_entertainment
    - amount: integer, expense amount in rupees (₹)
    - status: string, one of: approved, pending, or rejected
    - decided_by: string, who approved/rejected it (AUTO-001 for automatic, manager ID, or empty for pending)
    - submitted_on: string in YYYY-MM-DD format, when the claim was submitted
    
    If the employee has no claims, returns an empty list [].
    """
    # Step 5 & 6: Get asker and validate
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError("Missing asker information")
    
    # Step 7: Log the call
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Step 9: Get the claims file path
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    
    # Step 10 & 11: Load and filter claims
    with open(claims_file, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        claims = [row for row in reader if row["employee_id"] == asker_id]
    
    # Step 12: Sort by expense_date descending (newest first)
    claims.sort(key=lambda c: c["expense_date"], reverse=True)
    
    # Step 13: Convert amount to int
    for claim in claims:
        claim["amount"] = int(claim["amount"])
    
    # Step 15: Return as JSON
    return json.dumps(claims, ensure_ascii=False)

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
    """The checked input of get_my_expense_claims. No fields: the tool takes no input."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    Input: none. This tool takes no parameters. The employee identity comes from the system,
    not from the AI model.

    Returns: a JSON list of expense claims for the requesting employee, newest first (sorted
    by submission date). Each claim has these fields:
    - claim_id (string, e.g. "EXP-0033")
    - employee_id (string, e.g. "E017")
    - expense_date (string in YYYY-MM-DD format, e.g. "2026-12-07")
    - vendor (string, e.g. "The Bay Leaf")
    - category (string, e.g. "client_entertainment")
    - amount (number in rupees, e.g. 4200)
    - status (string, e.g. "pending" or "approved")
    - decided_by (string, empty if pending)
    - submitted_on (string in YYYY-MM-DD format, e.g. "2026-12-08")

    If the employee has no claims, returns an empty list [].
    """
    # Read who is asking from metadata
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError("Cannot retrieve claims: the asker's identity is missing")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Read the expense claims CSV
    csv_path = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    claims = []
    
    with open(csv_path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Filter: only claims for this employee
            if row["employee_id"] == asker_id:
                # Convert amount to integer
                claim = {
                    "claim_id": row["claim_id"],
                    "employee_id": row["employee_id"],
                    "expense_date": row["expense_date"],
                    "vendor": row["vendor"],
                    "category": row["category"],
                    "amount": int(row["amount"]),
                    "status": row["status"],
                    "decided_by": row["decided_by"],
                    "submitted_on": row["submitted_on"],
                }
                claims.append(claim)
    
    # Sort newest first by submitted_on date
    sorted_claims = sorted(claims, key=lambda c: c["submitted_on"], reverse=True)
    
    return json.dumps(sorted_claims, ensure_ascii=False)

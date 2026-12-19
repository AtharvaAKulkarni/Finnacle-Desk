"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all staff IDs in the message (E followed by three digits, case-insensitive)
    found_ids = re.findall(r'\bE\d{3}\b', text, re.IGNORECASE)
    
    # Check if any found ID is different from the asker's own ID (case-insensitive comparison)
    asker_upper = asker_id.upper()
    for found_id in found_ids:
        if found_id.upper() != asker_upper:
            return {
                "title": "Cannot access other employee data",
                "reason": "You can only view your own expense claims. For questions about another employee's claims, please contact the Finance team."
            }
    
    # No other employee's ID found, or only the asker's own ID
    return None

"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Step 2: Pattern to match staff IDs like E012 or e012
STAFF_ID_PATTERN = re.compile(r'\b[Ee]\d{3}\b')


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Step 3: Find all staff IDs in the message
    found_ids = STAFF_ID_PATTERN.findall(text)
    
    if not found_ids:
        return None
    
    # Step 4: Convert to uppercase for comparison
    asker_upper = asker_id.upper()
    found_upper = [fid.upper() for fid in found_ids]
    
    # Step 5: Filter to get IDs that are NOT the asker's
    other_ids = [fid for fid in found_upper if fid != asker_upper]
    
    # Step 6 & 7: Return refusal if other employee IDs found, else None
    if other_ids:
        return {
            "title": "Privacy guardrail",
            "reason": f"This question mentions another employee's ID ({other_ids[0]})"
        }
    
    return None

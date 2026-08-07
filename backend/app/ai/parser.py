"""
Deterministic AI Quick-Add Mock Parser for TaskFlow / Bujo Task Management.
Implements the exact Section 3 Task 3 algorithm required by the Masai Capstone specification.
Runs with zero API keys and zero network calls.
"""

from __future__ import annotations

import re
from typing import TypedDict


class ParsedTaskDict(TypedDict):
    title: str
    priority: str
    due_date_hint: str | None


GROUP_1_KEYWORDS = ["urgent", "asap"]
GROUP_2_KEYWORDS = ["whenever", "low priority"]
ALL_PRIORITY_KEYWORDS = ["urgent", "asap", "whenever", "low priority"]

DATE_KEYWORDS = [
    "today",
    "tomorrow",
    "next week",
    "next monday",
    "next tuesday",
    "next wednesday",
    "next thursday",
    "next friday",
    "next saturday",
    "next sunday",
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday",
]


def parse_quick_add(description: str | None) -> ParsedTaskDict:
    """
    Deterministic rule-based parser implementing Section 3 Task 3 specification.

    Returns a dict with keys: `title`, `priority`, `due_date_hint`.
    """
    raw_desc = description if description is not None else ""
    lower_desc = raw_desc.lower()

    # --- Step (b): Priority ---
    # (i) Check group (i)
    has_g1 = any(kw in lower_desc for kw in GROUP_1_KEYWORDS)
    # (ii) Check group (ii)
    has_g2 = any(kw in lower_desc for kw in GROUP_2_KEYWORDS)

    if has_g1:
        priority = "high"
    elif has_g2:
        priority = "low"
    else:
        priority = "medium"

    # --- Step (c): Due-date hint ---
    matched_date_phrase: str | None = None
    for kw in DATE_KEYWORDS:
        # Check whole-word / boundary matching
        pattern = r"\b" + re.escape(kw) + r"\b"
        if re.search(pattern, lower_desc):
            matched_date_phrase = kw
            break

    # --- Step (d): Title derivation ---
    # Remove every occurrence of group (i) and (ii) keywords found anywhere in lower-cased text
    title_working = raw_desc

    # Remove priority keywords (case-insensitive replace)
    for kw in ALL_PRIORITY_KEYWORDS:
        pattern = re.compile(r"\b" + re.escape(kw) + r"\b", flags=re.IGNORECASE)
        title_working = pattern.sub("", title_working)

    # Remove date keyword if matched
    if matched_date_phrase:
        pattern = re.compile(r"\b" + re.escape(matched_date_phrase) + r"\b", flags=re.IGNORECASE)
        title_working = pattern.sub("", title_working)

    # Clean whitespace and fallback
    cleaned_title = title_working.strip()
    if not cleaned_title:
        final_title = "Untitled task"
    else:
        final_title = cleaned_title

    return {
        "title": final_title,
        "priority": priority,
        "due_date_hint": matched_date_phrase,
    }

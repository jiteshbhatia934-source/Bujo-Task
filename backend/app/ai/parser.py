"""Simple rule-based parser for the AI Quick Add feature.

This parser extracts a task `title`, optional `assignee` (user name),
optional `priority`, and an optional `due_date` phrase from a short
natural-language string such as:

  "Finish login API tomorrow assign Rahul high priority"

The parser is intentionally dependency-free and conservative: it
returns simple text/phrases that the service layer can further
interpret or map to database objects.
"""
from __future__ import annotations

import re
from typing import Optional, Dict


WEEKDAY_WORDS = r"monday|tuesday|wednesday|thursday|friday|saturday|sunday"


def _pop_pattern(text: str, pattern: re.Pattern) -> (str, Optional[re.Match]):
    m = pattern.search(text)
    if not m:
        return text, None
    # remove the matched span from the text
    new = text[: m.start()] + text[m.end() :]
    return new.strip(), m


def parse_quick_add(text: str) -> Dict[str, Optional[str]]:
    """Parse a short natural-language task description into structured fields.

    Returns a dict with keys: `title`, `assignee`, `priority`, `due_date`.
    All values are strings or None. The `due_date` is returned as the
    raw phrase the user typed (e.g. "tomorrow", "by Friday", "2026-08-05").
    The caller/service should convert these to a Date object when needed.
    """

    original = text or ""
    s = original.strip()

    # 1) Extract assignee: patterns like "assign Rahul", "assign to Rahul",
    #    "assigned to Rahul"
    assignee = None
    assign_re = re.compile(r"\bassign(?:ed)?(?: to)? (?P<name>[A-Z][a-z]+(?: [A-Z][a-z]+)?)\b", re.I)
    s, m = _pop_pattern(s, assign_re)
    if m:
        assignee = m.group("name")

    # also support short forms "to Rahul" when used near end
    if not assignee:
        to_re = re.compile(r"\bto (?P<name>[A-Z][a-z]+(?: [A-Z][a-z]+)?)\b")
        s, m = _pop_pattern(s, to_re)
        if m:
            assignee = m.group("name")

    # 2) Extract priority (explicit words)
    priority = None
    for kw, val in [
        (r"\burgent\b", "urgent"),
        (r"\bhigh priority\b", "high"),
        (r"\bhigh\b", "high"),
        (r"\bmedium priority\b", "medium"),
        (r"\bmedium\b", "medium"),
        (r"\blow priority\b", "low"),
        (r"\blow\b", "low"),
    ]:
        pat = re.compile(kw, re.I)
        s, m = _pop_pattern(s, pat)
        if m:
            priority = val
            break

    # 3) Extract due date phrases like "tomorrow", "today", "by Friday",
    #    "on Aug 5", or bare weekday names.
    due_date = None
    # "by <phrase>"
    by_re = re.compile(r"\bby (?P<d>next\s+\w+|tomorrow|today|" + WEEKDAY_WORDS + r"|on\s+[^,\.]+)\b", re.I)
    s, m = _pop_pattern(s, by_re)
    if m:
        due_date = m.group("d")
    else:
        # standalone phrases
        standalone_re = re.compile(r"\b(?P<d>tomorrow|today|next\s+\w+|" + WEEKDAY_WORDS + r")\b", re.I)
        s, m = _pop_pattern(s, standalone_re)
        if m:
            due_date = m.group("d")

    # 4) Clean and produce title: remove filler words and leftover punctuation
    title = re.sub(r"\b(and|then|please|also)\b", " ", s, flags=re.I)
    title = re.sub(r"[\n\r]+", " ", title)
    title = re.sub(r"\s+", " ", title).strip(" .,-")

    if not title:
        # Fallback to the raw input when everything else was consumed
        title = original.strip()

    return {
        "title": title or None,
        "assignee": assignee,
        "priority": priority,
        "due_date": due_date,
    }


if __name__ == "__main__":
    # quick manual sanity-check examples
    examples = [
        "Finish login API tomorrow assign Rahul high priority",
        "Write README by Friday assign Alice",
        "Refactor sorting algorithm urgent",
        "Fix bug in dashboard to John",
        "Plan sprint meeting next Monday",
    ]
    for e in examples:
        print(e)
        print(parse_quick_add(e))
        print("---")

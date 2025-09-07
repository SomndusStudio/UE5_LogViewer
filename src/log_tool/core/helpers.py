# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.

import re

# --- Regex to capture Unreal Engine log categories ---
# Examples:
#   "[2024.05.01-12.34.56:123][  42][GameThread]LogAudio: Warning: ..."
#   "LogNet: Error: ..."
#
# Pattern explanation:
# - (?:\[[^\]]*\])*  → non-capturing group matching any number of "[...]" blocks
# - \s*              → optional whitespace after blocks
# - (?P<cat>\w+):    → capture the last word before ":" as the category
#
# Resulting groups: "LogAudio", "LogNet", etc.
RE_CATEGORY = re.compile(
    r'(?:\[[^\]]*\])*\s*(?P<cat>\w+):',
    re.ASCII
)


def extract_categories(lines: list[str]) -> list[str]:
    """
    Extract all unique Unreal Engine log categories from a list of log lines.

    Parameters
    ----------
    lines : list[str]
        Raw log file lines.

    Returns
    -------
    list[str]
        Sorted list of unique categories (case-insensitive sort).
        Examples: ["LogAudio", "LogCore", "LogNet"]

    Notes
    -----
    - Categories are identified by the last word before a colon (`:`),
      ignoring any leading "[...]" timestamp/thread markers.
    - Example:
        "[2024.05.01-12.34.56:123][  42][GameThread]LogAudio: Warning..."
        → category = "LogAudio"
    """
    cats = set()
    for line in lines:
        m = RE_CATEGORY.match(line)
        if m:
            cats.add(m.group('cat'))
    return sorted(cats, key=str.lower)

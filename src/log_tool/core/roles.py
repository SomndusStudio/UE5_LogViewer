# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.

import re

from PySide6 import QtCore

SeverityRole       = QtCore.Qt.ItemDataRole.UserRole + 1
CriticalBlockRole  = QtCore.Qt.ItemDataRole.UserRole + 2


RE_CRIT_HEADER = re.compile(r'===\s*Critical\s+error\s*:?\s*===', re.I)
RE_TS          = re.compile(r'^\[\d{4}\.\d{2}\.\d{2}-\d{2}\.\d{2}\.\d{2}:\d+\]')


def _is_inside_critical_payload(txt: str) -> bool:
    payload = txt
    if RE_TS.match(txt):
        parts = txt.split(']')
        payload = parts[-1] if parts else txt
    payload = payload.strip()
    if not payload: return True
    if '[Callstack]' in payload: return True
    if 'Error:' in payload: return True
    return False

def mark_critical_blocks(lines: list[str]) -> list[bool]:
    marks = [False]*len(lines)
    in_block = False
    for i, txt in enumerate(lines):
        if RE_CRIT_HEADER.search(txt):
            in_block = True
            marks[i] = True
            continue
        if in_block:
            if RE_TS.match(txt) and not _is_inside_critical_payload(txt):
                in_block = False
                continue
            marks[i] = True
    return marks
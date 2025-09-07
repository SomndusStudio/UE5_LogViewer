# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.

from typing import Iterable, Set
from PySide6 import QtCore

from src.log_tool.core.log_model import Severity
from src.log_tool.filters.base import LogFilter
from src.log_tool.core.roles import SeverityRole


class SeverityAnyFilter(LogFilter):
    """
    Accept rows whose severity is in a configurable set (OR logic).
    If the set is empty, the filter accepts everything (acts as disabled).
    """
    id = "severity_any"
    label = "Severity (Any)"

    def __init__(self, levels: Iterable[Severity] | None = None) -> None:
        self._levels: Set[Severity] = set(levels or [])

    # ---- API you call from UI ----
    def set_levels(self, levels: Iterable[Severity]) -> None:
        self._levels = set(levels)

    def add_level(self, level: Severity) -> None:
        self._levels.add(level)

    def remove_level(self, level: Severity) -> None:
        self._levels.discard(level)

    def is_active(self) -> bool:
        """Returns False if no levels are selected (filter is effectively off)."""
        return bool(self._levels)

    # ---- LogFilter interface ----
    def accepts(self, source_index: QtCore.QModelIndex, source_model: QtCore.QAbstractItemModel) -> bool:
        if not self._levels:
            return True  # not active → do not filter anything out
        sev = source_model.data(source_index, SeverityRole)
        return sev in self._levels

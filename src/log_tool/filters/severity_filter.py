# severity_filter.py
# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.

from PySide6 import QtCore
from src.log_tool.core.roles import SeverityRole
from .base import LogFilter
from ..core.log_model import Severity


class SeverityFilter(LogFilter):
    """
    Keep only rows whose severity matches the given level.
    """
    def __init__(self, sev: Severity, fid: str | None = None, label: str | None = None) -> None:
        self.sev = sev
        # Provide stable id/label for UI
        self.id = fid or f"severity_{sev.name.lower()}"
        self.label = label or sev.name.capitalize()

    def accepts(self, source_index: QtCore.QModelIndex, source_model: QtCore.QAbstractItemModel) -> bool:
        return source_model.data(source_index, SeverityRole) == self.sev

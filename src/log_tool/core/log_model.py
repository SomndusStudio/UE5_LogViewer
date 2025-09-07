# log_model.py
# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.
import re
from enum import Enum, auto

from PySide6 import QtCore

from src.log_tool.core.roles import CriticalBlockRole, SeverityRole, mark_critical_blocks


class Severity(Enum):
    """
    Enumeration of log message severity levels.
    Used to categorize each log line for filtering, highlighting, or analysis.
    """
    NONE = auto()
    VERY_VERBOSE = auto()
    VERBOSE = auto()
    MESSAGE = auto()  # aka "Log"
    WARNING = auto()
    ERROR = auto()


# Regex patterns to detect severity keywords inside a log line
RE_VVERY_VERBOSE = re.compile(r'\bVeryVerbose:', re.I)
RE_VERBOSE = re.compile(r'\bVerbose:', re.I)
RE_WARNING = re.compile(r'\bWarning:', re.I)
RE_ERROR = re.compile(r'\b(Error|Fatal error|Critical error):', re.I)


def classify_severity(text: str) -> Severity:
    """
    Classify the severity of a single log line.

    Parameters
    ----------
    text : str
        A raw line from the log file.

    Returns
    -------
    Severity
        - Severity.ERROR   if the line contains "Error", "Fatal error", or "Critical error"
        - Severity.WARNING if the line contains "Warning"
        - Severity.NONE    otherwise

    Notes
    -----
    - The matching is case-insensitive.
    - "Error" detection is broader and includes fatal/critical variants.
    """
    if RE_VVERY_VERBOSE.search(text):
        return Severity.VERY_VERBOSE
    if RE_VERBOSE.search(text):
        return Severity.VERBOSE
    if RE_WARNING.search(text):
        return Severity.WARNING
    if RE_ERROR.search(text):
        return Severity.ERROR
        # Default case: treat as a normal log message
    return Severity.MESSAGE


class LogTableModel(QtCore.QAbstractTableModel):
    """
    A Qt table model for displaying Unreal Engine log files.

    Each row in the model represents a single line of the log file.
    The model provides both textual content (for display) and metadata
    (severity and critical-block flags) via custom roles.

    Columns
    -------
    0 : str
        Line number (1-based)
    1 : str
        Raw log line text

    Roles
    -----
    Qt.DisplayRole
        Returns the visible content (line number or log message).
    SeverityRole
        Returns the `Severity` of the line (NONE, WARNING, ERROR).
    CriticalBlockRole
        Returns True if the line belongs to a "Critical error" block,
        otherwise False.
    """

    HEADERS = ["#", "Message"]

    def __init__(self, lines=None, parent=None):
        """
        Parameters
        ----------
        lines : list[str], optional
            A list of log lines to load immediately.
        parent : QObject, optional
            Parent Qt object.
        """
        super().__init__(parent)
        # Each row = (text: str, severity: Severity, in_critical_block: bool)
        self._rows: list[tuple[str, Severity, bool]] = []
        if lines:
            self.load_lines(lines)

    def rowCount(self, parent=QtCore.QModelIndex()) -> int:
        """Return the number of log lines in the model."""
        return 0 if parent.isValid() else len(self._rows)

    def columnCount(self, parent=QtCore.QModelIndex()) -> int:
        """Return the number of columns (always 2: line number, message)."""
        return 0 if parent.isValid() else 2

    def data(self, index: QtCore.QModelIndex, role=QtCore.Qt.DisplayRole):
        """Return the data for a given cell and role."""
        if not index.isValid():
            return None
        row, col = index.row(), index.column()
        text, sev, in_crit = self._rows[row]

        if role == QtCore.Qt.DisplayRole:
            # Column 0: line number, Column 1: log text
            return (row + 1) if col == 0 else text

        if role == SeverityRole:
            return sev

        if role == CriticalBlockRole:
            return in_crit

        return None

    def headerData(self, section, orientation, role=QtCore.Qt.DisplayRole):
        """Return header labels for the table view."""
        if role == QtCore.Qt.DisplayRole and orientation == QtCore.Qt.Horizontal:
            return self.HEADERS[section]
        return None

    def load_lines(self, lines: list[str]):
        """
        Load a new set of log lines into the model.

        Parameters
        ----------
        lines : list[str]
            Raw log file lines.

        Notes
        -----
        - Each line is analyzed for severity using `classify_severity()`.
        - Critical error blocks are marked using `mark_critical_blocks()`.
        - The model is fully reset to reflect the new data.
        """
        self.beginResetModel()
        marks = mark_critical_blocks(lines)  # List[bool], same length as `lines`
        self._rows = [(ln, classify_severity(ln), marks[i]) for i, ln in enumerate(lines)]
        self.endResetModel()

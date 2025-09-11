# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.

from PySide6 import QtCore

from src.log_tool.filters.base import LogFilter


class TextContainsFilter(LogFilter):
    """
    Keep rows whose message contains *all* tokens of the query (AND, case-insensitive).
    Tokens are split on whitespace. Empty query accepts everything.
    """
    id = "text_contains"
    label = "Text Search"

    def __init__(self, query: str = "") -> None:
        self._set_tokens(query)

    def set_query(self, query: str) -> None:
        self._set_tokens(query)

    def _set_tokens(self, query: str) -> None:
        self._tokens = [t.lower() for t in (query or "").split() if t]

    def accepts(self, source_index: QtCore.QModelIndex, source_model: QtCore.QAbstractItemModel) -> bool:
        # Read the message from column 1 (DisplayRole). Adjust if you expose a MessageRole.
        msg_idx = source_model.index(source_index.row(), 1)
        text = (source_model.data(msg_idx, QtCore.Qt.ItemDataRole.DisplayRole) or "")
        if not self._tokens:
            return True
        low = text.lower()
        # AND across tokens
        return all(tok in low for tok in self._tokens)

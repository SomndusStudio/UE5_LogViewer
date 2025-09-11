# category_filter_proxy.py
# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.
import logging
from typing import overload

from PySide6 import QtCore

logger = logging.getLogger(__name__)

# Proxy: "contains all words" (AND), case-insensitive
class CategoryFilterProxy(QtCore.QSortFilterProxyModel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._tokens: list[QtCore.QRegularExpression] = []
        self.setFilterCaseSensitivity(QtCore.Qt.CaseInsensitive)
        self.setFilterRole(QtCore.Qt.ItemDataRole.DisplayRole)
        self.setFilterKeyColumn(0)

    def setQuery(self, text: str):
        text = (text or "").strip()
        if not text:
            self._tokens = []
            self.invalidateFilter()
            return

        # Split by spaces → all tokens must match somewhere in the string
        tokens = [t for t in text.split() if t]
        opts = QtCore.QRegularExpression.CaseInsensitiveOption | QtCore.QRegularExpression.UseUnicodePropertiesOption
        self._tokens = [
            QtCore.QRegularExpression(QtCore.QRegularExpression.escape(tok), opts)
            for tok in tokens
        ]
        self.invalidateFilter()

    def filterAcceptsRow(self, source_row: int, source_parent: QtCore.QModelIndex) -> bool:
        if not self._tokens:
            return True
        idx = self.sourceModel().index(source_row, 0, source_parent)
        s = self.sourceModel().data(idx, self.filterRole()) or ""

        # All tokens must match (logical AND)
        for rx in self._tokens:
            if rx.match(s).hasMatch() is False:
                return False
        return True

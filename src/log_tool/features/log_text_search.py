# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.
"""
Debounced wiring for free-text search on the log table.
Applies a TextContainsFilter as the proxy's post-filter.
"""

from typing import Optional
from PySide6 import QtCore, QtWidgets
from src.log_tool.core.log_filter_proxy import LogFilterProxy
from src.log_tool.gui.widgets.text_contains import TextContainsFilter


class LogTextSearchController(QtCore.QObject):
    """
    Connects a QLineEdit to a LogFilterProxy post-filter using a debounced text query.
    """
    def __init__(
        self,
        line_edit: QtWidgets.QLineEdit,
        proxy: LogFilterProxy,
        interval_ms: int = 120,
        parent: Optional[QtCore.QObject] = None
    ) -> None:
        super().__init__(parent)
        self._le = line_edit
        self._proxy = proxy
        self._filter = TextContainsFilter("")

        self._timer = QtCore.QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(interval_ms)

        self._le.setClearButtonEnabled(True)
        self._le.textChanged.connect(self._on_text_changed)
        self._timer.timeout.connect(self._apply)

    def _on_text_changed(self, _text: str) -> None:
        self._timer.start()

    def _apply(self) -> None:
        query = self._le.text()
        # If empty, drop the post-filter for best performance
        if not query.strip():
            self._proxy.clearPostFilter()
            return
        self._filter.set_query(query)
        self._proxy.setPostFilter(self._filter)

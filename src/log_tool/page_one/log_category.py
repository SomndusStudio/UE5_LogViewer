# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.
"""
Category search wiring (debounced) for the category list view.

This controller binds a QLineEdit to a CategoryFilterProxy and applies
a debounced text filter (AND across tokens, case-insensitive).
"""

from PySide6 import QtCore, QtWidgets
from typing import Optional


class CategorySearchController(QtCore.QObject):
    """
    Connects a search QLineEdit to a CategoryFilterProxy with debounce.

    Parameters
    ----------
    line_edit : QLineEdit
        The input where the user types the category search.
    proxy : QSortFilterProxyModel
        The proxy that exposes `setQuery(str)` to filter categories.
        (Your existing CategoryFilterProxy fits this contract.)
    interval_ms : int, default 120
        Debounce interval in milliseconds.

    Notes
    -----
    - Call `dispose()` if you need to tear down connections manually.
    - Exposes `set_query(text)` and `set_interval(ms)` helpers.
    """

    def __init__(self,
                 line_edit: QtWidgets.QLineEdit,
                 proxy: QtCore.QSortFilterProxyModel,
                 interval_ms: int = 120,
                 parent: Optional[QtCore.QObject] = None) -> None:
        super().__init__(parent)
        self._line_edit = line_edit
        self._proxy = proxy

        self._timer = QtCore.QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.setInterval(interval_ms)

        # wiring
        self._line_edit.setClearButtonEnabled(True)
        self._line_edit.textChanged.connect(self._on_text_changed)
        self._timer.timeout.connect(self._apply)

    # ---- public API -------------------------------------------------------------

    def set_query(self, text: str) -> None:
        """Set the query immediately (no debounce)."""
        # If your CategoryFilterProxy exposes setQuery, use it directly:
        if hasattr(self._proxy, "setQuery"):
            self._proxy.setQuery(text)
        else:
            # fallback: standard Qt API if you ever swap proxy impl
            self._proxy.setFilterFixedString(text)

    def set_interval(self, ms: int) -> None:
        """Update debounce interval."""
        self._timer.setInterval(ms)

    def dispose(self) -> None:
        """Disconnect signals if you need manual teardown."""
        try:
            self._line_edit.textChanged.disconnect(self._on_text_changed)
        except Exception:
            pass
        try:
            self._timer.timeout.disconnect(self._apply)
        except Exception:
            pass

    # ---- internal slots ---------------------------------------------------------

    def _on_text_changed(self, _text: str) -> None:
        self._timer.start()

    def _apply(self) -> None:
        text = self._line_edit.text()
        self.set_query(text)

    def force_apply(self):
        self._apply()

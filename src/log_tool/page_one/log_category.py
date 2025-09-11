# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.
"""
Category search wiring (debounced) for the category list view.

This controller binds a QLineEdit to a CategoryFilterProxy and applies
a debounced text filter (AND across tokens, case-insensitive).
"""

from PySide6 import QtCore, QtWidgets, QtGui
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

def set_checks_by_predicate(model: QtGui.QStandardItemModel,
                            role: int = QtCore.Qt.ItemDataRole.CheckStateRole,
                            predicate=None):
    """
    Apply check state to each row using a predicate(row:int, text:str) -> bool.
    True  -> Checked, False -> Unchecked.
    """
    if predicate is None:
        return
    rows = model.rowCount()
    for r in range(rows):
        idx = model.index(r, 0)
        text = model.data(idx, QtCore.Qt.ItemDataRole.DisplayRole) or ""
        state = QtCore.Qt.CheckState.Checked if predicate(r, text) else QtCore.Qt.CheckState.Unchecked
        model.setData(idx, state, role)

def on_cat_view_context_menu(self, pos: QtCore.QPoint):
    """Context menu for category list (proxy-aware)."""
    lv = self.ctx.ui_page_one().listViewLogCategory
    proxy = self._cat_proxy
    src = self._cat_model

    pidx = lv.indexAt(pos)
    gpos = lv.viewport().mapToGlobal(pos)

    menu = QtWidgets.QMenu(lv)

    def _checked_set_all(state: bool):
        set_checks_by_predicate(src, predicate=lambda _r, _t: state)

    def _checked_only(src_row: int):
        set_checks_by_predicate(src, predicate=lambda r, _t: r == src_row)

    def _checked_all_except(src_row: int):
        set_checks_by_predicate(src, predicate=lambda r, _t: r != src_row)

    def _invert_all():
        for r in range(src.rowCount()):
            idx = src.index(r, 0)
            st = src.data(idx, QtCore.Qt.ItemDataRole.CheckStateRole)
            new_state = QtCore.Qt.CheckState.Unchecked if st == QtCore.Qt.CheckState.Checked else QtCore.Qt.CheckState.Checked
            src.setData(idx, new_state, QtCore.Qt.ItemDataRole.CheckStateRole)
        # self._apply_category_filter_from_model()

    # Row-specific actions (clicked on an item)
    if pidx.isValid():
        sidx = proxy.mapToSource(pidx)
        src_row = sidx.row()
        cat_text = sidx.data(QtCore.Qt.ItemDataRole.DisplayRole) or ""

        act_only = menu.addAction(f"Check only '{cat_text}'")
        act_except = menu.addAction(f"Check all except '{cat_text}'")
        act_toggle = menu.addAction(f"Toggle '{cat_text}'")
        menu.addSeparator()
        act_all = menu.addAction("Check all")
        act_none = menu.addAction("Uncheck all")
        act_invert = menu.addAction("Invert selection")
        menu.addSeparator()
        act_copy = menu.addAction("Copy category name")

        chosen = menu.exec(gpos)
        if chosen is None:
            return

        if chosen is act_only:
            _checked_only(src_row)
        elif chosen is act_except:
            _checked_all_except(src_row)
        elif chosen is act_toggle:
            idx = src.index(src_row, 0)
            st = src.data(idx, QtCore.Qt.ItemDataRole.CheckStateRole)
            new_state = QtCore.Qt.CheckState.Unchecked if st == QtCore.Qt.CheckState.Checked else QtCore.Qt.CheckState.Checked
            src.setData(idx, new_state, QtCore.Qt.ItemDataRole.CheckStateRole)
            self._apply_category_filter_from_model()
        elif chosen is act_all:
            _checked_set_all(True)
        elif chosen is act_none:
            _checked_set_all(False)
        elif chosen is act_invert:
            _invert_all()
        elif chosen is act_copy:
            QtWidgets.QApplication.clipboard().setText(cat_text)

    # Blank-area actions (clicked on empty space)
    else:
        act_all = menu.addAction("Check all")
        act_none = menu.addAction("Uncheck all")
        act_invert = menu.addAction("Invert selection")
        chosen = menu.exec(gpos)
        if chosen is act_all:
            _checked_set_all(True)
        elif chosen is act_none:
            _checked_set_all(False)
        elif chosen is act_invert:
            _invert_all()
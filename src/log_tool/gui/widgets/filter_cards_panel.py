# filter_cards_panel.py
# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.

from __future__ import annotations

from PySide6 import QtWidgets, QtCore, QtGui
from PySide6.QtCore import Signal, Qt

from src.log_tool.gui.windows.ui_filter_cards_content import Ui_FilterCardsContent


class FilterCardsPanel(QtWidgets.QWidget):
    """
    Sidebar widget for managing log filters as a list of checkable "cards".

    Each item in the list view represents a filter (identified by a unique `fid`)
    that the user can enable or disable. Whenever the user toggles a filter,
    the panel emits the `cardToggled` signal, which higher-level controllers
    (e.g., `LogUi`) connect to in order to apply/remove filters.

    Signals
    -------
    cardToggled(fid: str, checked: bool)
        Emitted whenever a filter card is toggled on/off by the user or programmatically.
    """

    cardToggled = Signal(str, bool)  # (filter id, checked state)

    def __init__(self, parent: QtCore.QObject | None = None):
        """
        Parameters
        ----------
        parent : QObject | None
            Optional parent object (for ownership and lifetime management).
        """
        super().__init__()

        self.parent = parent

        # Load UI definition (.ui built with Qt Designer)
        self.ui_content = Ui_FilterCardsContent()
        self.ui_content.setupUi(self)

        # TODO: Might migrate to QSplitter in the future for resizable panels
        self.setMaximumWidth(250)

        lv = self.ui_content.listViewFilterCard

        # Model for checkable items
        self._model = QtGui.QStandardItemModel(self)
        lv.setModel(self._model)

        lv.clicked.connect(self._toggle_on_click_filter)

        # Forward item state changes to the signal
        self._model.itemChanged.connect(self._on_item_changed)

    def _toggle_on_click_filter(self, index):
        if not index.isValid():
            return
        st = self._model.data(index, Qt.CheckStateRole)
        if st is not None:  # seulement si l’item est checkable
            self._model.setData(index, Qt.Unchecked if st == Qt.Checked else Qt.Checked, Qt.CheckStateRole)

    def add_card(self, label: str, fid: str, checked: bool = False):
        """
        Add a new filter card to the panel.

        Parameters
        ----------
        label : str
            Text label displayed for the filter.
        fid : str
            Unique identifier of the filter (used for lookups).
        checked : bool, default False
            Whether the card is initially checked.
        """
        it = QtGui.QStandardItem(label)
        it.setEditable(False)
        it.setCheckable(True)
        it.setCheckState(QtCore.Qt.Checked if checked else QtCore.Qt.Unchecked)
        it.setData(fid, QtCore.Qt.UserRole + 1)  # store filter id
        # Optional: size hint for a more "card-like" appearance
        it.setSizeHint(QtCore.QSize(160, 32))

        self._model.appendRow(it)

    def set_checked(self, fid: str, checked: bool):
        """
        Programmatically check/uncheck a card by its filter id.

        Parameters
        ----------
        fid : str
            Identifier of the filter to update.
        checked : bool
            Desired checked state.

        Notes
        -----
        - Signals are temporarily blocked to avoid duplicate `itemChanged` events.
        - After updating, `cardToggled` is emitted manually.
        """
        for row in range(self._model.rowCount()):
            it = self._model.item(row)
            if it.data(QtCore.Qt.UserRole + 1) == fid:
                block = self._model.blockSignals(True)
                it.setCheckState(QtCore.Qt.Checked if checked else QtCore.Qt.Unchecked)
                self._model.blockSignals(block)
                self.cardToggled.emit(fid, checked)
                break

    def _on_item_changed(self, item: QtGui.QStandardItem):
        """
        Internal slot triggered when a user toggles a card.

        Emits the `cardToggled` signal with the filter id and new checked state.
        """
        fid = item.data(QtCore.Qt.UserRole + 1)
        checked = (item.checkState() == QtCore.Qt.Checked)
        if fid is not None:
            self.cardToggled.emit(str(fid), bool(checked))

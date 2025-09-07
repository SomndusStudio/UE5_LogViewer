# ui_delegate.py
# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.

from PySide6 import QtWidgets, QtGui

from src.log_tool.core.log_model import SeverityRole, Severity

class SeverityDelegate(QtWidgets.QStyledItemDelegate):
    """
    Custom delegate that applies severity-based text coloring in the log table.

    This delegate relies on two qproperties (`colorWarning`, `colorError`)
    set on the QTableView via QSS or Python, allowing the theme to control colors
    without hardcoding them in the code.

    Behavior
    --------
    - If severity is WARNING → text color = `qproperty-colorWarning`
    - If severity is ERROR   → text color = `qproperty-colorError`
    - Otherwise → use the default palette
    """

    def paint(self, painter: QtGui.QPainter, option: QtWidgets.QStyleOptionViewItem, index):
        """
        Render a table cell with optional severity-based coloring.

        Parameters
        ----------
        painter : QPainter
            The painter used for drawing the item.
        option : QStyleOptionViewItem
            The standard style options for the item.
        index : QModelIndex
            Index of the item being painted.
        """
        # Prepare the standard style option (default rendering context)
        opt = QtWidgets.QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)

        # Retrieve severity from the model
        sev = index.data(SeverityRole)

        # Resolve colors via QSS qproperties on the parent widget (the QTableView)
        w = option.widget

        if sev == Severity.WARNING:
            c = w.property("colorWarning")
            if isinstance(c, QtGui.QColor):
                opt.palette.setColor(QtGui.QPalette.Text, c)
            elif isinstance(c, str) and c:
                # QSS may provide colors as strings (e.g. "#D99100")
                opt.palette.setColor(QtGui.QPalette.Text, QtGui.QColor(c))

        elif sev == Severity.ERROR:
            c = w.property("colorError")
            if isinstance(c, QtGui.QColor):
                opt.palette.setColor(QtGui.QPalette.Text, c)
            elif isinstance(c, str) and c:
                opt.palette.setColor(QtGui.QPalette.Text, QtGui.QColor(c))

        # Fallback to the widget's style if none is provided
        style = w.style() if w else QtWidgets.QApplication.style()

        # Draw the item with possibly updated palette
        style.drawControl(QtWidgets.QStyle.ControlElement.CE_ItemViewItem, opt, painter, w)
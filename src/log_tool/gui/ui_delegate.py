# ui_delegate.py
# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.

from PySide6 import QtWidgets, QtGui, QtCore

from src.log_tool.core.log_model import SeverityRole, Severity

DEFAULT_CAT_COLOR = "#8a95aa"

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

    def __init__(self, color_map: dict[str, str],
                 category_role: int | None = None,
                 category_column: int | None = None,
                 parent: QtWidgets.QWidget | None = None):
        super().__init__(parent)
        self.color_map = color_map or {}
        self.category_role = category_role
        self.category_column = category_column

    def _resolve_category(self, index: QtCore.QModelIndex) -> str | None:
        """Return the category string from the given index."""
        if self.category_role is not None:
            cat = index.data(self.category_role)
            return str(cat) if cat else None
        if self.category_column is not None:
            cat_idx = index.sibling(index.row(), self.category_column)
            cat = cat_idx.data(QtCore.Qt.ItemDataRole.DisplayRole)
            return str(cat) if cat else None
        return None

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
        else:
            # 2) Category fallback color
            cat = self._resolve_category(index)
            if cat:
                hex_color = self.color_map.get(cat)
                if hex_color:
                    opt.palette.setColor(QtGui.QPalette.ColorRole.Text, QtGui.QColor(hex_color))

        # Fallback to the widget's style if none is provided
        style = w.style() if w else QtWidgets.QApplication.style()

        # Draw the item with possibly updated palette
        style.drawControl(QtWidgets.QStyle.ControlElement.CE_ItemViewItem, opt, painter, w)

class CategoryColorDelegate(QtWidgets.QStyledItemDelegate):
    def __init__(self, color_map: dict[str, str], parent=None):
        super().__init__(parent)
        self.color_map = color_map

    def get_highlight_color(self):
        highlight_color = QtGui.QColor(0, 120, 215)
        highlight_color.setAlpha(30)
        return highlight_color

    def painter_highlight(self, painter, option):
        painter.save()
        painter.setBrush(QtGui.QBrush(self.get_highlight_color()))
        painter.setPen(QtCore.Qt.NoPen)
        painter.drawRect(option.rect)
        painter.restore()

    def paint(self, painter, option, index):
        cat = index.data(QtCore.Qt.ItemDataRole.DisplayRole)
        hex_color = self.color_map.get(cat, DEFAULT_CAT_COLOR)
        color = QtGui.QColor(hex_color)

        highlight_color = QtGui.QColor(0, 120, 215)  # blue
        highlight_color.setAlpha(50)  # transparency (0=fully transparent, 255=opaque)

        # Background highlight if checked
        if index.data(QtCore.Qt.ItemDataRole.CheckStateRole) == QtCore.Qt.CheckState.Checked:
            self.painter_highlight(painter, option)

        # Selection highlight (keep default look)
        # if option.state & QtWidgets.QStyle.State_Selected:
        #     self.painter_highlight(painter, option)

        # Draw colored dot
        rect = option.rect
        size = 10
        dot = QtCore.QRect(rect.left() + 6, rect.center().y() - size // 2, size, size)

        painter.save()
        painter.setRenderHint(QtGui.QPainter.Antialiasing, True)
        painter.setBrush(QtGui.QBrush(color))
        painter.setPen(QtCore.Qt.NoPen)
        painter.drawEllipse(dot)
        painter.restore()

        # Draw text next to the dot
        text_rect = QtCore.QRect(dot.right() + 6, rect.top(), rect.width() - dot.width() - 10, rect.height())
        painter.save()
        painter.setPen(option.palette.text().color())
        painter.drawText(text_rect, QtCore.Qt.AlignVCenter | QtCore.Qt.TextSingleLine, cat)
        painter.restore()

    def editorEvent(self, event, model, option, index):
        """Toggle check state when user clicks anywhere on the item row."""
        if event.type() == QtCore.QEvent.MouseButtonRelease and event.button() == QtCore.Qt.LeftButton:
            checked = index.data(QtCore.Qt.ItemDataRole.CheckStateRole) == QtCore.Qt.CheckState.Checked
            model.setData(index, QtCore.Qt.CheckState.Unchecked if checked else QtCore.Qt.CheckState.Checked, QtCore.Qt.ItemDataRole.CheckStateRole)
            return True
        return super().editorEvent(event, model, option, index)
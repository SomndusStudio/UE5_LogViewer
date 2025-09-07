# log_table_view.py
# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.

from PySide6 import QtCore, QtGui, QtWidgets

class LogTableView(QtWidgets.QTableView):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self._colorWarning = QtGui.QColor()
        self._colorError = QtGui.QColor()

    @QtCore.Property(QtGui.QColor)
    def colorWarning(self):
        return self._colorWarning
    @colorWarning.setter
    def colorWarning(self, c: QtGui.QColor):
        self._colorWarning = c

    @QtCore.Property(QtGui.QColor)
    def colorError(self):
        return self._colorError
    @colorError.setter
    def colorError(self, c: QtGui.QColor):
        self._colorError = c

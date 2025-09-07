# critical.py
# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.

from PySide6 import QtCore

from src.log_tool.core.roles import CriticalBlockRole
from .base import LogFilter


class CriticalErrorFilter(LogFilter):
    """
    A filter that keeps only the rows belonging to a "Critical error" block.

    Critical error blocks start with a line containing
    "=== Critical error ===" and include all subsequent lines
    of the error payload and callstack until the block ends.

    Attributes
    ----------
    id : str
        Unique identifier of the filter ("critical").
    label : str
        Human-readable label ("Critical Error").
    """

    id = "critical"
    label = "Critical Error"

    def accepts(
            self,
            source_index: QtCore.QModelIndex,
            source_model: QtCore.QAbstractItemModel
    ) -> bool:
        """
        Check if the given row is part of a critical error block.

        Parameters
        ----------
        source_index : QModelIndex
            Index of the row in the source model (any column).
        source_model : QAbstractItemModel
            The source model providing the log data.

        Returns
        -------
        bool
            True if the row belongs to a critical error block,
            False otherwise.
        """
        return bool(source_model.data(source_index, CriticalBlockRole))

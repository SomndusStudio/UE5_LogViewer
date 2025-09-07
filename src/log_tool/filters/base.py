# base.py
# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.

from abc import ABC, abstractmethod

from PySide6 import QtCore


class LogFilter(ABC):
    """
    Abstract base class for log filters.

    A filter defines a simple rule that decides whether a given row
    from the source model should be visible in the filtered view.

    Attributes
    ----------
    id : str
        Unique identifier for the filter (used to add/remove it from a proxy).
    label : str
        Human-readable label (used in the UI, e.g. filter cards or list view).
    """

    id: str
    label: str

    @abstractmethod
    def accepts(
            self,
            source_index: QtCore.QModelIndex,
            source_model: QtCore.QAbstractItemModel
    ) -> bool:
        """
        Decide whether the given row should be accepted by this filter.

        Parameters
        ----------
        source_index : QModelIndex
            Index of the row in the source model (any column).
        source_model : QAbstractItemModel
            The source model providing the log data.

        Returns
        -------
        bool
            True if the row should be kept (visible),
            False if the row should be filtered out.
        """
        ...

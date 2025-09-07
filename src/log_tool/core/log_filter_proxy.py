from typing import Optional

from PySide6 import QtCore

from src.log_tool.filters.base import LogFilter


class LogFilterProxy(QtCore.QSortFilterProxyModel):
    """
    A proxy model that applies one or more `LogFilter` instances
    on top of a source log table model.

    The proxy implements a logical AND across all active filters:
    a row is visible only if it is accepted by *all* filters.

    Typical usage
    -------------
    - Wraps a `LogTableModel` as its source.
    - Filters (e.g., `CriticalErrorFilter`) are added/removed dynamically
      in response to user interaction (filter cards, checkboxes, etc.).
    - After each change, `invalidateFilter()` is called to refresh the view.
    """

    def __init__(self, parent=None):
        """
        Parameters
        ----------
        parent : QObject, optional
            Optional parent for lifetime management.
        """
        super().__init__(parent)
        self._filters: list[LogFilter] = []
        self._post_filter: Optional[LogFilter] = None

    def setFilters(self, filters: list[LogFilter] | None):
        """
        Replace the entire filter set.

        Parameters
        ----------
        filters : list[LogFilter] | None
            New filters to apply. If None or empty, no filtering is applied.
        """
        self._filters = list(filters) if filters else []
        self.invalidateFilter()

    def addFilter(self, f: LogFilter):
        """
        Add a new filter to the active filter set.

        Parameters
        ----------
        f : LogFilter
            Filter instance to append.
        """
        self._filters.append(f)
        self.invalidateFilter()

    def removeFilterById(self, fid: str):
        """
        Remove a filter by its unique identifier.

        Parameters
        ----------
        fid : str
            Identifier of the filter to remove.
        """
        self._filters = [f for f in self._filters if getattr(f, "id", None) != fid]
        self.invalidateFilter()

    def clearFilters(self):
        """
        Remove all filters (the proxy becomes transparent).
        """
        self._filters.clear()
        self.invalidateFilter()

        # --- post filter API (applied after _filters) ---

    def setPostFilter(self, f: Optional[LogFilter]):
        self._post_filter = f
        self.invalidateFilter()

    def clearPostFilter(self):
        self._post_filter = None
        self.invalidateFilter()

        # AND across all filters, then post-filter

    def filterAcceptsRow(self, source_row: int, source_parent: QtCore.QModelIndex) -> bool:
        sm = self.sourceModel()
        idx = sm.index(source_row, 0, source_parent)

        # regular filters (AND)
        for f in self._filters:
            if not f.accepts(idx, sm):
                return False

        # post filter (e.g., free-text search), if any
        if self._post_filter and not self._post_filter.accepts(idx, sm):
            return False

        return True
# filters/category_filter.py
from PySide6 import QtCore

from src.log_tool.core.log_model import COL_CAT
from src.log_tool.filters.base import LogFilter


# Optional: if you already have a CategoryRole in your model, you can use it here.
# Otherwise, we read from the category column (index 1 by default).
# CategoryRole = QtCore.Qt.ItemDataRole.UserRole + 3  # (only if you expose it)

class CategorySelectionFilter(LogFilter):
    """
    LogFilter that accepts a row only if its log category is in the selected set.

    - If `selected_categories` is empty and `empty_means_all=True`, the filter lets everything pass.
    - The category can be resolved from a specific column (default=1) or via a custom role.
    """

    id = "category-selection"

    def __init__(self,
                 selected_categories: set[str] | None = None,
                 category_column: int | None = COL_CAT,
                 category_role: int | None = None,
                 empty_means_all: bool = True):
        super().__init__()
        self.selected = set(selected_categories or [])
        self.category_column = category_column
        self.category_role = category_role
        self.empty_means_all = empty_means_all

    def setSelected(self, cats: set[str]):
        """Update the set of categories to allow."""
        self.selected = set(cats)

    def accepts(self, source_index: QtCore.QModelIndex, source_model) -> bool:
        """Return True if the row should be visible."""
        # If no selection: either allow all, or block all depending on policy
        if not self.selected and self.empty_means_all:
            return True

        row = source_index.row()
        parent = source_index.parent()

        # Resolve category
        if self.category_role is not None:
            cat = source_model.index(row, 0, parent).data(self.category_role)
        else:
            col = self.category_column if self.category_column is not None else 0
            cat = source_model.index(row, col, parent).data(QtCore.Qt.ItemDataRole.DisplayRole)

        # pass logs without category
        if not cat or not str(cat).strip():
            return True

        return str(cat) in self.selected
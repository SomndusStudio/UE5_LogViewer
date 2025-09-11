from PySide6 import QtCore, QtWidgets, QtGui


def common_log_viewer_setup(table: QtWidgets.QTableView):
    table.setShowGrid(False)
    table.verticalHeader().setVisible(False)

    # Enable horizontal scrolling and avoid text elision/wrapping
    table.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
    table.setHorizontalScrollMode(QtWidgets.QAbstractItemView.ScrollPerPixel)
    table.setWordWrap(False)
    table.setTextElideMode(QtCore.Qt.ElideNone)

    header = table.horizontalHeader()
    header.setStretchLastSection(False)

def log_viewer_update_header(table: QtWidgets.QTableView):
    header = table.horizontalHeader()

    header.setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)

    header.setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)

    # Column 1 ("Category"): size to contents
    header.setSectionResizeMode(2, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)

    # Column 2 ("Message"): stretch to fill remaining space
    header.setSectionResizeMode(3, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)

def copy_selected_cells(table: QtWidgets.QTableView, include_headers: bool = False):
    """
    Copy only the actually selected cells to the clipboard as TSV.
    Works with proxy models (copies what is visible in the view).
    """
    model = table.model()
    sel = table.selectionModel()
    if model is None or sel is None or not sel.hasSelection():
        return

    # Collect selected indexes, sorted by (row, col)
    idxs = sorted(sel.selectedIndexes(), key=lambda i: (i.row(), i.column()))
    if not idxs:
        return

    # Group selection by row, keep a per-row mapping col->index
    by_row: dict[int, dict[int, QtCore.QModelIndex]] = {}
    for idx in idxs:
        by_row.setdefault(idx.row(), {})[idx.column()] = idx

    # Ordered list of selected columns across the selection (model-space)
    ordered_cols = sorted({i.column() for i in idxs})
    ordered_rows = sorted(by_row.keys())

    lines: list[str] = []

    # Optional headers: include only selected columns
    if include_headers:
        headers = [
            model.headerData(c, QtCore.Qt.Orientation.Horizontal, QtCore.Qt.ItemDataRole.DisplayRole) or ""
            for c in ordered_cols
        ]
        lines.append("\t".join(str(h) for h in headers))

    # Build TSV: only selected cells (no unselected columns)
    for r in ordered_rows:
        row_cells = by_row[r]
        fields = []
        for c in ordered_cols:
            idx = row_cells.get(c)  # only if that cell is selected
            if idx is None:
                continue  # skip unselected column for this row
            val = idx.data(QtCore.Qt.ItemDataRole.DisplayRole)
            fields.append("" if val is None else str(val))
        # If you prefer to keep column alignment with blanks, replace the 'continue'
        # with a placeholder like fields.append("")
        lines.append("\t".join(fields))

    QtWidgets.QApplication.clipboard().setText("\n".join(lines))

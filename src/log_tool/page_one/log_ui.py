# log_ui.py
# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.

import logging
from pathlib import Path

from PySide6 import QtCore, QtWidgets, QtGui
from PySide6.QtCore import QObject, Slot, Qt

from src.log_tool.core.category_filter_proxy import CategoryFilterProxy
from src.log_tool.core.log_catalog import LogCatalog
from src.log_tool.core.log_filter_proxy import LogFilterProxy
from src.log_tool.core.log_model import LogTableModel, Severity, COL_CAT
from src.log_tool.features.log_text_search import LogTextSearchController
from src.log_tool.filters.category_selection_filter import CategorySelectionFilter
from src.log_tool.filters.critical import CriticalErrorFilter
from src.log_tool.filters.severity_any import SeverityAnyFilter
from src.log_tool.gui.ui_delegate import SeverityDelegate, DEFAULT_CAT_COLOR, CategoryColorDelegate
from src.log_tool.gui.widgets.filter_cards_panel import FilterCardsPanel
from src.log_tool.page_one.actions import LogPageContext
from src.log_tool.page_one.log_category import CategorySearchController, on_cat_view_context_menu
from src.log_tool.page_one.log_viewer import copy_selected_cells, common_log_viewer_setup, log_viewer_update_header
from src.main_gui.widgets.widgets_helpers import apply_btn_svg_icon

logger = logging.getLogger(__name__)


class LogUi(QObject):
    """
    Orchestrates the UI/UX for the log viewer on page one.

    Responsibilities
    ----------------
    - Own the log table model and its filtering proxy, and install the item delegate
      responsible for severity-based styling.
    - Manage the category sidebar (model + filtering proxy + debounced search).
    - Host the “filter cards” panel (currently a ListView) and wire its toggles
      to dynamic filters (e.g., Critical Error) applied on the log table.
    - Load log files, feed the model, refresh category data, and keep the table in sync.

    Notes
    -----
    - Colors/theming are driven by QSS; `SeverityDelegate` only reads qproperties.
    - Category search uses a 120 ms debounce to avoid re-filtering on every keystroke.
    - This class does not own the main window; it receives a lightweight `LogPageContext`.
    """

    def __init__(self, ctx: LogPageContext, parent: QtCore.QObject | None = None):
        """
        Parameters
        ----------
        ctx : LogPageContext
         Context providing access to the main window and UI elements.
        parent : QObject | None
         Optional Qt parent (keeps this controller alive for signal/slot lifetime).
        """
        super().__init__(parent)
        self.ctx = ctx

        # --- Log table: model + proxy + delegate ---
        self._log_model = LogTableModel()

        # Proxy that composes pluggable filters (e.g., CriticalErrorFilter)
        self._log_proxy = LogFilterProxy(self)
        self._log_proxy.setSourceModel(self._log_model)

        tv = self.ctx.ui_page_one().logTableView
        common_log_viewer_setup(tv)

        self._install_copy_shortcut_for_log_table(tv)

        tv.setItemDelegate(SeverityDelegate(color_map=self.ctx.ui.log_color_cfg,
                                            category_column=COL_CAT,
                                            parent=tv))
        tv.setModel(self._log_proxy)

        # --- Category sidebar: catalog + model + filtering proxy + debounced search ---
        self.log_catalog = LogCatalog()  # emits categories as they change

        self._cat_model = QtGui.QStandardItemModel(self)  # raw categories (unique, sorted)
        self._cat_proxy = CategoryFilterProxy(self)  # AND-style multi-token text filter
        self._cat_proxy.setSourceModel(self._cat_model)

        lv = self.ctx.ui_page_one().listViewLogCategory
        lv.setModel(self._cat_proxy)

        delegate = CategoryColorDelegate(self.ctx.ui.log_color_cfg, lv)
        lv.setItemDelegate(delegate)

        lv.setUniformItemSizes(True)  # performance with many rows
        lv.setSelectionMode(QtWidgets.QAbstractItemView.SelectionMode.ExtendedSelection)

        # - item context menu
        lv = self.ctx.ui_page_one().listViewLogCategory
        lv.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        lv.customContextMenuRequested.connect(self._on_cat_view_context_menu)

        # Listen to direct item mutations on the source model
        self._cat_model.itemChanged.connect(self._on_category_item_changed_item)

        # Listen to proxy-side edits coming from the delegate (dataChanged on the proxy)
        self._cat_proxy.dataChanged.connect(self._on_category_data_changed)

        # après avoir créé self._cat_proxy et récupéré lineEditLogCatSearch :
        le = self.ctx.ui_page_one().lineEditLogCatSearch
        self._cat_search = CategorySearchController(
            line_edit=le,
            proxy=self._cat_proxy,
            interval_ms=120,
            parent=self
        )

        # Listen to category updates from the catalog
        self.log_catalog.log_categories_changed.connect(self._on_log_categories_changed)

        le_search = self.ctx.ui_page_one().lineEditLogViewSearch
        self._log_text_search = LogTextSearchController(
            line_edit=le_search,
            proxy=self._log_proxy,
            interval_ms=120,
            parent=self
        )

        # Filter instances (created later in setup)
        self.filter_cards_panel: FilterCardsPanel | None = None
        self._critical_filter: CriticalErrorFilter | None = None

    def setup(self):
        """
        Build and attach the filter-cards panel (ListView-based) and wire its toggles.

        This is separated from __init__ to let outside code finish any UI loading
        before widgets are created and inserted.
        """

        # Icons
        apply_btn_svg_icon(self.ctx.ui_page_one().btnBrowseLogFile, "icon_folder.svg")

        # Parent layout (provided by the .ui)
        container_layout = self.ctx.ui_page_one().vLayoutLogFilter

        # Create the panel and add it to the layout
        self.filter_cards_panel = FilterCardsPanel(parent=self)
        container_layout.addWidget(self.filter_cards_panel)

        # Route card toggles to our handler
        self.filter_cards_panel.cardToggled.connect(self._on_card_toggled)

        # --- Multi-select severity (OR) ---
        self._severity_any = SeverityAnyFilter()
        # map card ids to enum (use whatever labels you want)
        self._severity_card_map = {
            "sev_veryverbose": Severity.VERY_VERBOSE,
            "sev_verbose": Severity.VERBOSE,
            "sev_message": Severity.MESSAGE,
            "sev_warning": Severity.WARNING,
            "sev_error": Severity.ERROR,
        }
        # add cards (unchecked by default)
        self.filter_cards_panel.add_card("Very Verbose", "sev_veryverbose", checked=False)
        self.filter_cards_panel.add_card("Verbose", "sev_verbose", checked=False)
        self.filter_cards_panel.add_card("Message", "sev_message", checked=False)
        self.filter_cards_panel.add_card("Warning", "sev_warning", checked=False)
        self.filter_cards_panel.add_card("Error", "sev_error", checked=False)

        # Critical Error
        self._critical_filter = CriticalErrorFilter()
        self.filter_cards_panel.add_card("Critical Error", "critical", checked=False)

        # Log category filter
        self._cat_log_filter = CategorySelectionFilter(
            selected_categories=set(),
            category_column=COL_CAT,  # "Log Category" est la 2e colonne
            empty_means_all=True  # si rien n'est coché, on affiche tout
        )

        self._log_proxy.addFilter(self._cat_log_filter)

    def _on_cat_view_context_menu(self, pos: QtCore.QPoint):
        on_cat_view_context_menu(self, pos)

    def _install_copy_shortcut_for_log_table(self, table):
        QtGui.QShortcut(QtGui.QKeySequence.Copy, table, activated=lambda: self._copy_selected_cells(table))

    def _copy_selected_cells(self, table: QtWidgets.QTableView, include_headers: bool = False):
        copy_selected_cells(table)

    def _current_checked_categories(self) -> set[str]:
        """Return the set of categories currently checked in the sidebar list."""
        out: set[str] = set()
        m = self._cat_model  # QStandardItemModel
        for r in range(m.rowCount()):
            it = m.item(r, 0)
            if it and it.checkState() == QtCore.Qt.CheckState.Checked:
                out.add(it.text())
        return out

    def _apply_category_filter_from_model(self) -> None:
        """Push the currently checked set into the log filter and refresh."""
        selected = self._current_checked_categories()
        self._cat_log_filter.setSelected(selected)
        self._log_proxy.invalidateFilter()

    def _on_category_item_changed_item(self, item: QtGui.QStandardItem):
        """Triggered when a source item changes (check/uncheck)."""
        # Ignore non-check state updates
        # (QStandardItemModel doesn't pass role here reliably, so just recompute once)
        self._apply_category_filter_from_model()

    def _on_category_data_changed(self, top_left: QtCore.QModelIndex,
                                  bottom_right: QtCore.QModelIndex,
                                  roles: list[int] | None = None):
        """Triggered when the proxy reports data changes (e.g., delegate toggles)."""
        # If roles are provided, react only to CheckStateRole; else recompute anyway.
        if roles and QtCore.Qt.ItemDataRole.CheckStateRole not in roles:
            return
        self._apply_category_filter_from_model()

    @Slot(str, bool)
    def _on_card_toggled(self, fid: str, checked: bool):
        """
        React to filter-card toggles by adding/removing the corresponding filter.

        Parameters
        ----------
        fid : str
            The filter identifier (e.g., "critical").
        checked : bool
            Whether the filter has been enabled by the user.
        """
        if fid == "critical" and self._critical_filter is not None:
            if checked:
                self._log_proxy.addFilter(self._critical_filter)
            else:
                self._log_proxy.removeFilterById(self._critical_filter.id)

        # Severity (OR) — keep a single filter instance updated
        if fid in self._severity_card_map:
            level = self._severity_card_map[fid]
            if checked:
                self._severity_any.add_level(level)
            else:
                self._severity_any.remove_level(level)

            # Attach or detach from proxy depending on activity
            if self._severity_any.is_active():
                # ensure it's present exactly once
                self._log_proxy.removeFilterById(self._severity_any.id)
                self._log_proxy.addFilter(self._severity_any)
            else:
                self._log_proxy.removeFilterById(self._severity_any.id)

    # --- Category refresh pipeline ---------------------------------------------------
    def _refresh_categories(self, categories: list[str]):
        """
        Replace the category list in the sidebar and re-apply the search filter.

        Parameters
        ----------
        categories : list[str]
            A de-duplicated, sorted list of categories to display.
        """
        src: QtGui.QStandardItemModel = self._cat_model
        proxy: QtCore.QSortFilterProxyModel = self._cat_proxy
        lv = self.ctx.ui_page_one().listViewLogCategory

        # Remember current selection (on proxy index)
        prev_text = None
        if lv.currentIndex().isValid():
            prev_text = proxy.data(lv.currentIndex(), QtCore.Qt.ItemDataRole.DisplayRole)

        # Remember previous check states (so future refreshes keep user choices)
        prev_checked = {}
        for r in range(src.rowCount()):
            it = src.item(r, 0)
            if it:
                prev_checked[it.text()] = (it.checkState() == QtCore.Qt.CheckState.Checked)

        # Build a color map (prefer ctx.ui, fallback to self)
        color_map = getattr(self.ctx.ui, "log_color_cfg", None) or getattr(self, "log_color_cfg", {}) or {}

        # Repopulate the SOURCE model
        src.clear()

        for cat in categories:
            item = QtGui.QStandardItem(str(cat))
            item.setEditable(False)
            item.setCheckable(True)

            # Default: checked; keep previous state if we had one
            default_checked = prev_checked.get(cat, True)
            item.setCheckState(QtCore.Qt.CheckState.Checked if default_checked else QtCore.Qt.CheckState.Unchecked)
            # Checked by default (use ItemDataRole.CheckStateRole for PySide6)
            item.setData(QtCore.Qt.CheckState.Checked, QtCore.Qt.ItemDataRole.CheckStateRole)

            # Color the text and add a tiny color icon
            hex_color = color_map.get(cat, DEFAULT_CAT_COLOR)
            qcolor = QtGui.QColor(hex_color)
            # Text color
            item.setForeground(QtGui.QBrush(qcolor))
            # Small color icon
            pix = QtGui.QPixmap(12, 12)
            pix.fill(qcolor)
            item.setIcon(QtGui.QIcon(pix))

            src.appendRow(item)

        # Re-apply filter/sort
        proxy.invalidateFilter()

        # Restore previous selection if possible
        if prev_text:
            matches = src.findItems(prev_text, QtCore.Qt.MatchFlag.MatchExactly)
            if matches:
                sidx = matches[0].index()
                pidx = proxy.mapFromSource(sidx)
                if pidx.isValid():
                    lv.setCurrentIndex(pidx)

    def _on_log_categories_changed(self, categories: list[str]):
        """Slot connected to LogCatalog: update the list view when categories change."""
        self._refresh_categories(categories)

    # --- Log loading ----------------------------------------------------------------

    def load_fom_log_file_path(self, log_file_path: Path):
        """
        Load a log file into the model and refresh categories.

        Parameters
        ----------
        log_file_path : Path
            Absolute or relative path to the .log file.

        Notes
        -----
        - Uses UTF-8 decoding with replacement to avoid crashes on bad bytes.
        - On invalid path, the table is cleared.
        - After loading, the proxy auto-re-evaluates active filters.
        """
        if not log_file_path.exists() or not log_file_path.is_file():
            # Clear the table if the path is invalid
            self._log_model.load_lines([])
            return

        try:
            with log_file_path.open("r", encoding="utf-8", errors="replace", newline="") as f:
                lines = [line.rstrip("\r\n") for line in f]
        except Exception as e:
            # Show an error line in the table (keeps UX in one place)
            self._log_model.load_lines([f"Impossible de lire le fichier: {e}"])
            return

        # Update the catalog (emits categories → list view refresh)
        self.log_catalog.load(lines)

        # Feed the table model (severity + critical block tagging happen here)
        self._log_model.load_lines(lines)

        # Optional: reset the viewport to the top
        tv = self.ctx.ui_page_one().logTableView
        tv.scrollToTop()

        # Force resize col header
        log_viewer_update_header(tv)


    def _setup_log_table_view(view: QtWidgets.QTableView):
        """
        One-shot convenience configuration for the log table view.

        Notes
        -----
        - Keep word wrap off for performance; show full text in a details panel instead.
        - Use a fixed row height and stretch the message column by default.
        """
        view.setWordWrap(False)
        view.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectionBehavior.SelectRows)
        view.setSelectionMode(QtWidgets.QAbstractItemView.SelectionMode.ExtendedSelection)
        view.setSortingEnabled(False)
        view.verticalHeader().setVisible(False)

        header = view.horizontalHeader()
        header.setStretchLastSection(True)
        header.setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeMode.Stretch)

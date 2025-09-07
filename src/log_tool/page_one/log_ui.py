# log_ui.py
# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.

import logging
from pathlib import Path

from PySide6 import QtCore, QtWidgets
from PySide6.QtCore import QObject, Slot, Qt

from src.log_tool.core.category_filter_proxy import CategoryFilterProxy
from src.log_tool.core.log_catalog import LogCatalog
from src.log_tool.core.log_filter_proxy import LogFilterProxy
from src.log_tool.core.log_model import LogTableModel, Severity
from src.log_tool.features.log_text_search import LogTextSearchController
from src.log_tool.filters.critical import CriticalErrorFilter
from src.log_tool.filters.severity_any import SeverityAnyFilter
from src.log_tool.filters.severity_filter import SeverityFilter
from src.log_tool.gui.ui_delegate import SeverityDelegate
from src.log_tool.gui.widgets.filter_cards_panel import FilterCardsPanel
from src.log_tool.page_one.actions import LogPageContext
from src.log_tool.page_one.log_category import CategorySearchController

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
        tv.setShowGrid(False)
        tv.setItemDelegate(SeverityDelegate(tv))  # colorization via QSS qproperties
        tv.horizontalHeader().setStretchLastSection(True)  # message column expands
        tv.setModel(self._log_proxy)

        # --- Category sidebar: catalog + model + filtering proxy + debounced search ---
        self.log_catalog = LogCatalog()  # emits categories as they change

        self._cat_model = QtCore.QStringListModel(self)  # raw categories (unique, sorted)
        self._cat_proxy = CategoryFilterProxy(self)  # AND-style multi-token text filter
        self._cat_proxy.setSourceModel(self._cat_model)

        lv = self.ctx.ui_page_one().listViewLogCategory
        lv.setModel(self._cat_proxy)
        lv.setUniformItemSizes(True)  # performance with many rows
        lv.setSelectionMode(QtWidgets.QAbstractItemView.SelectionMode.ExtendedSelection)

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
        self._cat_model.setStringList(categories)
        self._cat_search.force_apply()
        logger.info("Refresh displayed category section")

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
        header.setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeToContents)
        header.setSectionResizeMode(1, QtWidgets.QHeaderView.Stretch)

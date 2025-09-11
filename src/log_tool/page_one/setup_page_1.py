# setup_page_1.py
# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from src.log_tool.page_one.actions import LogPageContext, Actions
from src.log_tool.page_one.log_ui import LogUi
from src.main_gui.ui_main import *

# Typage checking for IDE
if TYPE_CHECKING:
    from src.main_gui.windows.main_windows import MainWindow  # imported only for type hints


class SetupPageOne(QObject):
    """
    Setup controller for the first page of the log tool UI.

    This class wires together the main window, the UI elements of page one,
    and the logic controllers (`Actions`, `LogUi`).

    Responsibilities
    ----------------
    - Provide access to page-one UI widgets.
    - Instantiate and hold the page-one controllers (`Actions`, `LogUi`).
    - Connect Qt signals from the UI to the appropriate controller methods.
    - Handle updates to the log file path and trigger log loading.
    """

    def __init__(self, w: MainWindow):
        """
        Parameters
        ----------
        w : MainWindow
            The application's main window instance.
        """
        super().__init__()
        self.w = w
        self.ui = self.w.ui

        # Build actions controller with a lightweight context
        self.ctx = LogPageContext(
            main_window=self.w,
            ui=self.ui
        )
        self.actions = Actions(self.ctx)

        # Log UI controller: manages log table, filters, categories, etc.
        self.log_ui = LogUi(parent=self, ctx=self.ctx)

    def ui_page_one(self):
        """
        Return the UI object for page one.

        Returns
        -------
        QWidget
            The widget containing all UI elements of page one.
        """
        return self.w.ui_page_one()

    def setup_gui(self):
        """
        Wire up the signals and slots for page one.
        """
        # Connect browse button
        self.ui_page_one().btnBrowseLogFile.clicked.connect(
            self.actions.on_browse_log_file
        )

        # Listen to changes in the log file path input
        self.ui_page_one().logFileLineEdit.textChanged.connect(
            self._on_log_file_path_changed
        )

        # TODO: Development mock → sets a sample log file path automatically
        self.ui_page_one().logFileLineEdit.setText(
            "D:/Projects/ue_tools/UE5_LogViewer/DU_Online.log"
        )

        # Initialize log-related UI (table view, filters, categories, etc.)
        self.log_ui.setup()

    def _on_log_file_path_changed(self):
        """
        Triggered when the log file path text changes.

        Reads the path from the line edit, normalizes it,
        and forwards it to `LogUi` for loading and parsing.
        """
        log_file_path = Path(self.ui_page_one().logFileLineEdit.text().strip())
        self.log_ui.load_fom_log_file_path(log_file_path)
        print("Todo")  # TODO: Add error handling / feedback in the UI

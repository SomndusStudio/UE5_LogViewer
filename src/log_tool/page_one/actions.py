# actions.py
# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.
from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import TYPE_CHECKING

from PySide6.QtCore import QObject
from PySide6.QtWidgets import (
    QFileDialog
)

from src.main_gui.ui_main import UI_MainWindow

logger = logging.getLogger(__name__)

# Typage checking for IDE
if TYPE_CHECKING:
    from src.main_gui.windows.main_windows import MainWindow  # imported only for type hints


@dataclass
class LogPageContext:
    """Light-weight container passed to Actions to avoid circular imports."""
    main_window: MainWindow
    ui: UI_MainWindow

    def ui_page_one(self):
        """
        Accessor of loaded page on ui elements
        """
        return self.main_window.ui_page_one()


class Actions(QObject):
    """All UI event handlers live here (button clicks, menu actions, etc.)."""

    def __init__(self, ctx: LogPageContext):
        self.build_ctrl = None
        self.ctx = ctx
        super().__init__(ctx.main_window)

    def on_browse_log_file(self):
        d = QFileDialog.getOpenFileName(self.ctx.main_window, "Select UE5 log file")
        if d:
            self.ctx.ui_page_one().logFileLineEdit.setText(d[0])

# main_windows.py
# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.
# Based in part on "PyOneDark_Qt_Widgets_Modern_GUI"
# by Wanderson M. Pimenta.
import logging

from PySide6.QtCore import QThreadPool, QSettings
from PySide6.QtWidgets import QMainWindow

from src.log_tool.page_one.setup_page_1 import SetupPageOne
from src.main_gui.core.json_settings import Settings
from src.main_gui.ui_main import UI_MainWindow
from src.main_gui.windows.functions_main_window import MainFunctions
from src.main_gui.windows.setup_main_window import SetupMainWindow

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    """
    Main application window.
    Wires UI, settings, pages, and common event handlers.
    """

    def __init__(self):
        """
        Initialize the main window, load UI/components, and configure settings.
        """
        super().__init__()

        # Build UI from the generated UI_MainWindow
        self.ui = UI_MainWindow()
        self.ui.setup_ui(self)

        # Load settings
        settings = Settings()
        self.settings = settings.items
        self.app_settings = QSettings("somndus_studio", "UETemplatePackager")

        # Window setup
        self.hide_grips = True  # Show/Hide resize grips
        SetupMainWindow.setup_gui(self)

        # The important part depend of the project, setup custom own pages
        # Pages
        self.page_one = SetupPageOne(self)
        self.page_one.setup_gui()

        # Threading
        self.thread_pool = QThreadPool.globalInstance()

    def ui_page_one(self):
        """
        Get access to the loaded main pages object.

        Returns:
            Ui_MainPages: The pages container loaded into the UI.
        """
        return self.ui.load_pages

    def btn_clicked(self):
        """
        Handle left menu button clicks and route to the corresponding page.
        """
        btn = SetupMainWindow.setup_btns(self)

        if btn.objectName() == "btn_home":
            self.ui.left_menu.select_only_one(btn.objectName())
            MainFunctions.set_page(self, self.ui.load_pages.page_1)

        if btn.objectName() == "btn_widgets":
            self.ui.left_menu.select_only_one(btn.objectName())
            MainFunctions.set_page(self, self.ui.load_pages.page_2)

    def resizeEvent(self, event):
        """
        Keep resize grips aligned on window resize.
        """
        SetupMainWindow.resize_grips(self)

    def mousePressEvent(self, event):
        """
        Store the global mouse position for window dragging.

        Args:
            event (QMouseEvent): Mouse press event.
        """
        self.dragPos = event.globalPos()

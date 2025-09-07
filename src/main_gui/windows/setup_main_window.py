# setup_main_windows.py
# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.
# Based in part on "PyOneDark_Qt_Widgets_Modern_GUI"
# by Wanderson M. Pimenta.
from src.main_gui.ui_main import *
from src.main_gui.windows.functions_main_window import MainFunctions

class SetupMainWindow:
    """
    Configure and manage the main window UI.
    Handles title bar, side menus, window grips,
    and initial page loading.
    """

    def __init__(self):
        """
        Initialize the main window and load the UI.
        """
        super().__init__()
        self.ui = UI_MainWindow()
        self.ui.setup_ui(self)

    # Predefined left menu configuration
    add_left_menus = [
        {
            "btn_icon": "icon_file.svg",
            "btn_id": "btn_home",
            "btn_text": "Log Viewer",
            "btn_tooltip": "Log Viewer",
            "show_top": True,
            "is_active": True
        }
    ]

    # Predefined title bar menu configuration
    add_title_bar_menus = []

    def setup_btns(self):
        """
        Return the sender widget of the last clicked button.

        Returns:
            QWidget | None: The button that triggered the event.
        """
        if self.ui.title_bar.sender() is not None:
            return self.ui.title_bar.sender()
        elif self.ui.left_menu.sender() is not None:
            return self.ui.left_menu.sender()
        elif self.ui.left_column.sender() is not None:
            return self.ui.left_column.sender()
        return None

    def setup_gui(self):
        """
        Apply settings and configure the main window.
        Sets up menus, signals, grips, and initial page.
        """
        # App title
        self.setWindowTitle(self.settings["app_name"])

        # Custom title bar
        if self.settings["custom_title_bar"]:
            self.setWindowFlag(Qt.WindowType.FramelessWindowHint)
            self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # Window grips
        if self.settings["custom_title_bar"]:
            self.left_grip = PyGrips(self, "left", self.hide_grips)
            self.right_grip = PyGrips(self, "right", self.hide_grips)
            self.top_grip = PyGrips(self, "top", self.hide_grips)
            self.bottom_grip = PyGrips(self, "bottom", self.hide_grips)
            self.top_left_grip = PyGrips(self, "top_left", self.hide_grips)
            self.top_right_grip = PyGrips(self, "top_right", self.hide_grips)
            self.bottom_left_grip = PyGrips(self, "bottom_left", self.hide_grips)
            self.bottom_right_grip = PyGrips(self, "bottom_right", self.hide_grips)

        # Left menu
        self.ui.left_menu.add_menus(SetupMainWindow.add_left_menus)
        self.ui.left_menu.clicked.connect(self.btn_clicked)

        # Title bar
        self.ui.title_bar.add_menus(SetupMainWindow.add_title_bar_menus)
        self.ui.title_bar.clicked.connect(self.btn_clicked)

        # Title text
        if self.settings["custom_title_bar"]:
            self.ui.title_bar.set_title(self.settings["app_name"])
        else:
            self.ui.title_bar.set_title("Welcome to PyOneDark")

        # Initial page
        MainFunctions.set_page(self, self.ui.load_pages.page_1)

    def resize_grips(self):
        """
        Reposition grips when the window is resized.
        """
        if self.settings["custom_title_bar"]:
            self.left_grip.setGeometry(5, 10, 10, self.height())
            self.right_grip.setGeometry(self.width() - 15, 10, 10, self.height())
            self.top_grip.setGeometry(5, 5, self.width() - 10, 10)
            self.bottom_grip.setGeometry(5, self.height() - 15, self.width() - 10, 10)
            self.top_right_grip.setGeometry(self.width() - 20, 5, 15, 15)
            self.bottom_left_grip.setGeometry(5, self.height() - 20, 15, 15)
            self.bottom_right_grip.setGeometry(self.width() - 20, self.height() - 20, 15, 15)
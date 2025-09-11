# ui_main.py
# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.
# Based in part on "PyOneDark_Qt_Widgets_Modern_GUI"
# by Wanderson M. Pimenta.

from src.log_tool.gui.windows.ui_main_pages import Ui_MainPages
from src.main_gui.config import load_app_config, load_color_config
from src.main_gui.core.json_settings import Settings
from src.main_gui.core.qt_core import *
from src.main_gui.core.theme import Theme
from src.main_gui.widgets import *
from src.main_gui.widgets.py_credits_bar.py_credits import PyCredits


class UI_MainWindow(object):
    """
    Main window user interface setup.
    Builds the central layout, side menus, title bar,
    content area, and footer credits.
    """

    def setup_ui(self, parent):
        """
        Configure the main window UI components.

        Args:
            parent (QMainWindow): The main application window.
        """
        if not parent.objectName():
            parent.setObjectName("MainWindow")

        # Load settings and app configuration
        settings = Settings()
        self.settings = settings.items
        self.cfg = load_app_config()
        self.log_color_cfg = load_color_config()

        # Load theme
        self.theme = Theme(base_dir=Settings.resource_path("assets"))
        self.theme.load(self.cfg.get("theme", "dark"))

        # Window initial size and constraints
        parent.resize(self.settings["startup_size"][0], self.settings["startup_size"][1])
        parent.setMinimumSize(self.settings["minimum_size"][0], self.settings["minimum_size"][1])

        # Central widget and layout
        self.central_widget = QWidget()
        self.central_widget.setObjectName("central_widget")
        self.central_widget_layout = QVBoxLayout(self.central_widget)
        if self.settings["custom_title_bar"]:
            self.central_widget_layout.setContentsMargins(10, 10, 10, 10)
        else:
            self.central_widget_layout.setContentsMargins(0, 0, 0, 0)

        # Main PyWindow container
        self.window = PyWindow(parent)
        if not self.settings["custom_title_bar"]:
            self.window.set_stylesheet(border_radius=0, border_size=0)
        self.central_widget_layout.addWidget(self.window)

        # Left menu frame
        left_menu_margin = self.settings["left_menu_content_margins"]
        left_menu_minimum = self.settings["lef_menu_size"]["minimum"]
        self.left_menu_frame = QFrame()
        self.left_menu_frame.setMaximumSize(left_menu_minimum + (left_menu_margin * 2), 17280)
        self.left_menu_frame.setMinimumSize(left_menu_minimum + (left_menu_margin * 2), 0)

        # Left menu layout and widget
        self.left_menu_layout = QHBoxLayout(self.left_menu_frame)
        self.left_menu_layout.setContentsMargins(
            left_menu_margin,
            left_menu_margin,
            left_menu_margin,
            left_menu_margin
        )
        self.left_menu = PyLeftMenu(
            parent=self.left_menu_frame,
            theme=self.theme,
            app_parent=self.central_widget,  # Tooltip parent
        )
        self.left_menu_layout.addWidget(self.left_menu)

        # Right app frame and layout
        self.right_app_frame = QFrame()
        self.right_app_layout = QVBoxLayout(self.right_app_frame)
        self.right_app_layout.setContentsMargins(3, 3, 3, 3)
        self.right_app_layout.setSpacing(6)

        # Title bar frame and widget
        self.title_bar_frame = QFrame()
        self.title_bar_frame.setMinimumHeight(40)
        self.title_bar_frame.setMaximumHeight(40)
        self.title_bar_layout = QVBoxLayout(self.title_bar_frame)
        self.title_bar_layout.setContentsMargins(0, 0, 0, 0)
        self.title_bar = PyTitleBar(
            parent,
            app_parent=self.central_widget,
            theme=self.theme,
            logo_image="app_ico_top.png",
            is_custom_title_bar=self.settings["custom_title_bar"]
        )
        self.title_bar_layout.addWidget(self.title_bar)

        # Content area (main pages + right column)
        self.content_area_frame = QFrame()
        self.content_area_layout = QHBoxLayout(self.content_area_frame)
        self.content_area_layout.setContentsMargins(0, 0, 0, 0)
        self.content_area_layout.setSpacing(0)

        self.content_area_left_frame = QFrame()
        self.load_pages = Ui_MainPages()
        self.load_pages.setupUi(self.content_area_left_frame)

        self.right_column_frame = QFrame()
        self.right_column_frame.setMinimumWidth(self.settings["right_column_size"]["minimum"])
        self.right_column_frame.setMaximumWidth(self.settings["right_column_size"]["minimum"])

        self.content_area_layout.addWidget(self.content_area_left_frame)
        self.content_area_layout.addWidget(self.right_column_frame)

        # Credits (footer)
        self.credits_frame = QFrame()
        self.credits_frame.setMinimumHeight(26)
        self.credits_frame.setMaximumHeight(26)
        self.credits_layout = QVBoxLayout(self.credits_frame)
        self.credits_layout.setContentsMargins(0, 0, 0, 0)
        self.credits = PyCredits(
            copyright=self.settings["copyright"],
            version=self.settings["version"]
        )
        self.credits_layout.addWidget(self.credits)

        # Assemble right layout
        self.right_app_layout.addWidget(self.title_bar_frame)
        self.right_app_layout.addWidget(self.content_area_frame)
        self.right_app_layout.addWidget(self.credits_frame)

        # Add widgets to PyWindow
        self.window.layout.addWidget(self.left_menu_frame)
        self.window.layout.addWidget(self.right_app_frame)

        # Set central widget
        parent.setCentralWidget(self.central_widget)

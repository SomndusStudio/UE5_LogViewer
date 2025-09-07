# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.
# Based in part on "PyOneDark_Qt_Widgets_Modern_GUI"
# by Wanderson M. Pimenta.
from src.main_gui.ui_main import *


class MainFunctions():
    """
    Main application functions for handling the UI, page switching,
    and left/right column animations in the main window.
    """

    def __init__(self):
        """
        Initialize the main window and load widgets from
        'src/main_gui/ui_main.py'.
        """
        super().__init__()
        self.ui = UI_MainWindow()
        self.ui.setup_ui(self)

    def set_page(self, page):
        """
        Set the main window's current page.

        Args:
            page: The QWidget page to display.
        """
        self.ui.load_pages.pages.setCurrentWidget(page)

    def set_left_column_menu(self, menu, title, icon_path):
        """
        Set the left column menu, title, and icon.

        Args:
            menu: The QWidget menu to display.
            title (str): Title text for the left column.
            icon_path (str): Path to the icon to display.
        """
        self.ui.left_column.menus.menus.setCurrentWidget(menu)
        self.ui.left_column.title_label.setText(title)
        self.ui.left_column.icon.set_icon(icon_path)

    def left_column_is_visible(self):
        """
        Check if the left column is currently visible.

        Returns:
            bool: True if visible, False otherwise.
        """
        width = self.ui.left_column_frame.width()
        return width != 0

    def right_column_is_visible(self):
        """
        Check if the right column is currently visible.

        Returns:
            bool: True if visible, False otherwise.
        """
        width = self.ui.right_column_frame.width()
        return width != 0

    def set_right_column_menu(self, menu):
        """
        Set the right column's current menu.

        Args:
            menu: The QWidget menu to display.
        """
        self.ui.right_column.menus.setCurrentWidget(menu)

    # GET TITLE BUTTON BY OBJECT NAME
    # ///////////////////////////////////////////////////////////////
    def get_title_bar_btn(self, object_name):
        return self.ui.title_bar_frame.findChild(QPushButton, object_name)

    def get_title_bar_btn(self, object_name):
        """
        Retrieve a button from the title bar by its object name.

        Args:
            object_name (str): The name of the button.

        Returns:
            QPushButton: The matching button widget.
        """
        return self.ui.title_bar_frame.findChild(QPushButton, object_name)

    def get_left_menu_btn(self, object_name):
        """
        Retrieve a button from the left menu by its object name.

        Args:
            object_name (str): The name of the button.

        Returns:
            QPushButton: The matching button widget.
        """
        return self.ui.left_menu.findChild(QPushButton, object_name)

    def toggle_right_column(self):
        """
        Toggle visibility of the right column with animation.
        """
        left_column_width = self.ui.left_column_frame.width()
        width = self.ui.right_column_frame.width()
        MainFunctions.start_box_animation(self, left_column_width, width, "right")

    def start_box_animation(self, left_box_width, right_box_width, direction):
        """
        Start the animation for toggling left and right columns.

        Args:
            left_box_width (int): Current width of the left column.
            right_box_width (int): Current width of the right column.
            direction (str): The column to animate ('left' or 'right').
        """
        time_animation = self.ui.settings["time_animation"]
        minimum_left = self.ui.settings["left_column_size"]["minimum"]
        maximum_left = self.ui.settings["left_column_size"]["maximum"]
        minimum_right = self.ui.settings["right_column_size"]["minimum"]
        maximum_right = self.ui.settings["right_column_size"]["maximum"]

        # Determine target width for left column
        if left_box_width == minimum_left and direction == "left":
            left_width = maximum_left
        else:
            left_width = minimum_left

        # Determine target width for right column
        if right_box_width == minimum_right and direction == "right":
            right_width = maximum_right
        else:
            right_width = minimum_right

            # Animation for left column
        self.left_box = QPropertyAnimation(self.ui.left_column_frame, b"minimumWidth")
        self.left_box.setDuration(time_animation)
        self.left_box.setStartValue(left_box_width)
        self.left_box.setEndValue(left_width)
        self.left_box.setEasingCurve(QEasingCurve.Type.InOutQuart)

        # Animation for right column
        self.right_box = QPropertyAnimation(self.ui.right_column_frame, b"minimumWidth")
        self.right_box.setDuration(time_animation)
        self.right_box.setStartValue(right_box_width)
        self.right_box.setEndValue(right_width)
        self.right_box.setEasingCurve(QEasingCurve.Type.InOutQuart)

        # Group both animations
        self.group = QParallelAnimationGroup()
        self.group.stop()
        self.group.addAnimation(self.left_box)
        self.group.addAnimation(self.right_box)
        self.group.start()

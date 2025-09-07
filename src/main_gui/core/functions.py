# functions.py
# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.
# Based in part on "PyOneDark_Qt_Widgets_Modern_GUI"
# by Wanderson M. Pimenta.

import os
from src.main_gui.core.json_settings import Settings

# APP FUNCTIONS
# ///////////////////////////////////////////////////////////////
class Functions:

    @staticmethod
    def set_svg_icon(icon_name):
        """
        Return absolute path to an SVG icon that works in dev and in PyInstaller onefile.
        """
        # Build relative path inside the project/bundle
        rel = os.path.join("assets", "images", "svg_icons", icon_name)
        # Resolve using PyInstaller-aware helper
        icon_abs = Settings.resource_path(rel)
        return icon_abs

    @staticmethod
    def set_svg_image(icon_name):
        # Build relative path inside the project/bundle
        rel = os.path.join("assets", "images", "svg_images", icon_name)
        # Resolve using PyInstaller-aware helper
        icon_abs = Settings.resource_path(rel)
        return icon_abs

    @staticmethod
    def set_image(image_name: str) -> str:
        """
        Return absolute path to an image that works in dev and in PyInstaller onefile.
        """
        # Build relative path inside the project/bundle
        rel = os.path.join("assets", image_name)
        # Resolve using PyInstaller-aware helper
        image_abs = Settings.resource_path(rel)
        return image_abs
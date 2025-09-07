# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.
# Based in part on "PyOneDark_Qt_Widgets_Modern_GUI"
# by Wanderson M. Pimenta.

import json
import os
import sys


# APP SETTINGS
# ///////////////////////////////////////////////////////////////
class Settings(object):
    JSON_NAME = "settings.json"

    # APP PATH
    # ///////////////////////////////////////////////////////////////
    @staticmethod
    def resource_path(relative: str) -> str:
        """ Get absolute path to resource, works for dev and for PyInstaller onefile """
        if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
            # Running in a PyInstaller bundle
            return os.path.join(sys._MEIPASS, relative)
        # Running in normal Python
        return os.path.join(os.path.abspath(""), relative)


    json_file = JSON_NAME
    settings_path = resource_path.__func__(JSON_NAME)  # staticmethod call

    if not os.path.isfile(settings_path):
        print(f"WARNING: \"{JSON_NAME}\" not found! check in the folder {settings_path}")

    # INIT SETTINGS
    # ///////////////////////////////////////////////////////////////
    def __init__(self):
        super(Settings, self).__init__()

        # DICTIONARY WITH SETTINGS
        # Just to have objects references
        self.items = {}

        # DESERIALIZE
        self.deserialize()

    # SERIALIZE JSON
    # ///////////////////////////////////////////////////////////////
    def serialize(self):
        # WRITE JSON FILE
        with open(self.settings_path, "w", encoding='utf-8') as write:
            json.dump(self.items, write, indent=4)

    # DESERIALIZE JSON
    # ///////////////////////////////////////////////////////////////
    def deserialize(self):
        # READ JSON FILE
        with open(self.settings_path, "r", encoding='utf-8') as reader:
            settings = json.loads(reader.read())
            self.items = settings
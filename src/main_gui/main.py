# main.py
# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.
# Based in part on "PyOneDark_Qt_Widgets_Modern_GUI"
# by Wanderson M. Pimenta.

import logging
import os
import sys

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from src.main_gui.windows.main_windows import MainWindow

os.environ["QT_FONT_DPI"] = "96"

logging.basicConfig(
    level=logging.INFO,  # or DEBUG for more verbosity
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

logger = logging.getLogger(__name__)


def main():
    app = QApplication(sys.argv)

    # App icon
    icon = QIcon(":/app.ico")
    app.setWindowIcon(icon)

    w = MainWindow()
    w.setWindowIcon(icon)

    w.show()

    w.ui.theme.apply(app)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()

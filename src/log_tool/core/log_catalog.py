# Copyright (c) 2025 SCHARTIER Isaac
#
# This file is licensed under the MIT License.

import logging

from PySide6.QtCore import Signal, QObject

from src.log_tool.core.helpers import extract_categories

logger = logging.getLogger(__name__)

class LogCatalog(QObject):

    log_categories_changed = Signal(list)

    def __init__(self):
        super().__init__()

        self.log_categories = []

    def set_log_categories(self, categories : list[str]):
        self.log_categories = categories

        logger.info("Loaded log catgeories %d", len(self.log_categories))

        self.log_categories_changed.emit(categories)

    def load(self, lines):
        # Fill log catalog

        # - les catégories
        categories = extract_categories(lines)
        self.set_log_categories(categories)
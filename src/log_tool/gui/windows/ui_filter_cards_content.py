# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'filter_cards_content.ui'
##
## Created by: Qt User Interface Compiler version 6.7.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QLineEdit, QListView, QSizePolicy,
    QVBoxLayout, QWidget)

class Ui_FilterCardsContent(object):
    def setupUi(self, FilterCardsContent):
        if not FilterCardsContent.objectName():
            FilterCardsContent.setObjectName(u"FilterCardsContent")
        FilterCardsContent.resize(400, 300)
        FilterCardsContent.setAutoFillBackground(False)
        self.verticalLayout_root = QVBoxLayout(FilterCardsContent)
        self.verticalLayout_root.setObjectName(u"verticalLayout_root")
        self.verticalLayout_root.setContentsMargins(0, 0, 0, 0)
        self.lineEdit = QLineEdit(FilterCardsContent)
        self.lineEdit.setObjectName(u"lineEdit")

        self.verticalLayout_root.addWidget(self.lineEdit)

        self.listViewFilterCard = QListView(FilterCardsContent)
        self.listViewFilterCard.setObjectName(u"listViewFilterCard")

        self.verticalLayout_root.addWidget(self.listViewFilterCard)


        self.retranslateUi(FilterCardsContent)

        QMetaObject.connectSlotsByName(FilterCardsContent)
    # setupUi

    def retranslateUi(self, FilterCardsContent):
        FilterCardsContent.setWindowTitle(QCoreApplication.translate("FilterCardsContent", u"Form", None))
        self.lineEdit.setPlaceholderText(QCoreApplication.translate("FilterCardsContent", u"Search...", None))
    # retranslateUi


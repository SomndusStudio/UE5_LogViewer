# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'main_pages.ui'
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
from PySide6.QtWidgets import (QApplication, QHBoxLayout, QHeaderView, QLabel,
    QLayout, QLineEdit, QListView, QPushButton,
    QSizePolicy, QStackedWidget, QVBoxLayout, QWidget)

from src.log_tool.gui.widgets.log_table_view import LogTableView

class Ui_MainPages(object):
    def setupUi(self, MainPages):
        if not MainPages.objectName():
            MainPages.setObjectName(u"MainPages")
        MainPages.resize(1030, 792)
        MainPages.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))
        self.main_pages_layout = QVBoxLayout(MainPages)
        self.main_pages_layout.setSpacing(0)
        self.main_pages_layout.setObjectName(u"main_pages_layout")
        self.main_pages_layout.setContentsMargins(5, 5, 5, 5)
        self.pages = QStackedWidget(MainPages)
        self.pages.setObjectName(u"pages")
        self.page_1 = QWidget()
        self.page_1.setObjectName(u"page_1")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.page_1.sizePolicy().hasHeightForWidth())
        self.page_1.setSizePolicy(sizePolicy)
        self.verticalLayout_root = QVBoxLayout(self.page_1)
        self.verticalLayout_root.setSpacing(10)
        self.verticalLayout_root.setObjectName(u"verticalLayout_root")
        self.horizontalLayout_3 = QHBoxLayout()
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.logFileLineEdit = QLineEdit(self.page_1)
        self.logFileLineEdit.setObjectName(u"logFileLineEdit")

        self.horizontalLayout_3.addWidget(self.logFileLineEdit)

        self.btnBrowseLogFile = QPushButton(self.page_1)
        self.btnBrowseLogFile.setObjectName(u"btnBrowseLogFile")

        self.horizontalLayout_3.addWidget(self.btnBrowseLogFile)


        self.verticalLayout_root.addLayout(self.horizontalLayout_3)

        self.horizontalLayout_2 = QHBoxLayout()
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.verticalLayout_3 = QVBoxLayout()
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")
        self.label_2 = QLabel(self.page_1)
        self.label_2.setObjectName(u"label_2")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.label_2.sizePolicy().hasHeightForWidth())
        self.label_2.setSizePolicy(sizePolicy1)

        self.verticalLayout_3.addWidget(self.label_2)

        self.lineEditLogViewSearch = QLineEdit(self.page_1)
        self.lineEditLogViewSearch.setObjectName(u"lineEditLogViewSearch")

        self.verticalLayout_3.addWidget(self.lineEditLogViewSearch)

        self.logTableView = LogTableView(self.page_1)
        self.logTableView.setObjectName(u"logTableView")

        self.verticalLayout_3.addWidget(self.logTableView)


        self.horizontalLayout_2.addLayout(self.verticalLayout_3)

        self.widget = QWidget(self.page_1)
        self.widget.setObjectName(u"widget")

        self.horizontalLayout_2.addWidget(self.widget)

        self.vLayoutLogFilter = QVBoxLayout()
        self.vLayoutLogFilter.setObjectName(u"vLayoutLogFilter")
        self.vLayoutLogFilter.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.lblExcludeFolders = QLabel(self.page_1)
        self.lblExcludeFolders.setObjectName(u"lblExcludeFolders")
        sizePolicy1.setHeightForWidth(self.lblExcludeFolders.sizePolicy().hasHeightForWidth())
        self.lblExcludeFolders.setSizePolicy(sizePolicy1)

        self.vLayoutLogFilter.addWidget(self.lblExcludeFolders)

        self.lineEditLogCatSearch = QLineEdit(self.page_1)
        self.lineEditLogCatSearch.setObjectName(u"lineEditLogCatSearch")
        sizePolicy2 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        sizePolicy2.setHorizontalStretch(0)
        sizePolicy2.setVerticalStretch(0)
        sizePolicy2.setHeightForWidth(self.lineEditLogCatSearch.sizePolicy().hasHeightForWidth())
        self.lineEditLogCatSearch.setSizePolicy(sizePolicy2)

        self.vLayoutLogFilter.addWidget(self.lineEditLogCatSearch)

        self.listViewLogCategory = QListView(self.page_1)
        self.listViewLogCategory.setObjectName(u"listViewLogCategory")
        sizePolicy3 = QSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)
        sizePolicy3.setHorizontalStretch(0)
        sizePolicy3.setVerticalStretch(0)
        sizePolicy3.setHeightForWidth(self.listViewLogCategory.sizePolicy().hasHeightForWidth())
        self.listViewLogCategory.setSizePolicy(sizePolicy3)
        self.listViewLogCategory.setMinimumSize(QSize(250, 0))
        self.listViewLogCategory.setMaximumSize(QSize(16777215, 16777215))

        self.vLayoutLogFilter.addWidget(self.listViewLogCategory)


        self.horizontalLayout_2.addLayout(self.vLayoutLogFilter)


        self.verticalLayout_root.addLayout(self.horizontalLayout_2)

        self.pages.addWidget(self.page_1)
        self.page_2 = QWidget()
        self.page_2.setObjectName(u"page_2")
        self.page_2_layout = QVBoxLayout(self.page_2)
        self.page_2_layout.setSpacing(5)
        self.page_2_layout.setObjectName(u"page_2_layout")
        self.page_2_layout.setContentsMargins(5, 5, 5, 5)
        self.verticalLayout_5 = QVBoxLayout()
        self.verticalLayout_5.setObjectName(u"verticalLayout_5")
        self.verticalLayout_5.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.label = QLabel(self.page_2)
        self.label.setObjectName(u"label")
        sizePolicy1.setHeightForWidth(self.label.sizePolicy().hasHeightForWidth())
        self.label.setSizePolicy(sizePolicy1)
        font = QFont()
        font.setPointSize(22)
        font.setBold(True)
        self.label.setFont(font)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.verticalLayout_5.addWidget(self.label)


        self.page_2_layout.addLayout(self.verticalLayout_5)

        self.pages.addWidget(self.page_2)

        self.main_pages_layout.addWidget(self.pages)


        self.retranslateUi(MainPages)

        self.pages.setCurrentIndex(0)


        QMetaObject.connectSlotsByName(MainPages)
    # setupUi

    def retranslateUi(self, MainPages):
        MainPages.setWindowTitle(QCoreApplication.translate("MainPages", u"UE5 Fab Zip Tools", None))
        self.logFileLineEdit.setPlaceholderText(QCoreApplication.translate("MainPages", u"/path/to/log_file.log", None))
        self.btnBrowseLogFile.setText(QCoreApplication.translate("MainPages", u"Browse Log File", None))
        self.label_2.setText(QCoreApplication.translate("MainPages", u"Viewer", None))
        self.lineEditLogViewSearch.setPlaceholderText(QCoreApplication.translate("MainPages", u"Filter log by text", None))
        self.lblExcludeFolders.setText(QCoreApplication.translate("MainPages", u"Log Category", None))
        self.lineEditLogCatSearch.setPlaceholderText(QCoreApplication.translate("MainPages", u"Search category ...", None))
        self.label.setText(QCoreApplication.translate("MainPages", u"<html><head/><body><p><span style=\"\n"
"                                                    font-size:20pt;\">A good Plugins Builder already exist by\n"
"                                                    @Naotsun<br/><br/>https://github.com/Naotsun19B/PluginBuilder-Document</span></p></body></html>\n"
"                                                ", None))
    # retranslateUi


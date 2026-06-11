from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QPlainTextEdit,
    QTreeWidget,
    QTreeWidgetItem,
    QSplitter
)

from PySide6.QtCore import Qt

from core.grep_result import GrepResult


class LogTab(QWidget):

    def __init__(self, original_lines):
        super().__init__()

        self.original_lines = original_lines

        self.tree = QTreeWidget()
        self.tree.setHeaderLabel("Operations history")

        self.viewer = QPlainTextEdit()
        self.viewer.setReadOnly(True)

        self.splitter = QSplitter(Qt.Horizontal)
        self.splitter.addWidget(self.tree)
        self.splitter.addWidget(self.viewer)
        self.splitter.setSizes([350, 1050])

        self.layout = QHBoxLayout()
        self.layout.addWidget(self.splitter)

        self.setLayout(self.layout)

        self.root_item = QTreeWidgetItem(
            [f"Original ({len(self.original_lines)})"]
        )

        self.tree.addTopLevelItem(self.root_item)
        self.tree.setCurrentItem(self.root_item)

        self.root_result = GrepResult(
            name="Original",
            pattern="",
            line_indexes=list(range(len(self.original_lines))),
            operation="original"
        )

        self.current_result = None
        self.current_page = 0
        self.page_size = 5000
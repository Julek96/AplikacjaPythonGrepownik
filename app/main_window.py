from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QFileDialog,
    QLineEdit,
    QMessageBox,
    QTreeWidgetItem,
    QTabWidget,
    QCheckBox,
    QLabel
)

from core.log_loader import LogLoader
from core.grep_engine import GrepEngine
from core.grep_result import GrepResult

from app.log_tab import LogTab

from core.raw_log_converter import RawLogConverter

class MainWindow(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Grepownik")
        self.resize(1400, 900)

        self.loader = LogLoader()
        self.engine = GrepEngine()
        self.raw_converter = RawLogConverter()

        self.results_by_item = {}

        self.main_layout = QVBoxLayout()
        self.top_bar = QHBoxLayout()

        self.open_button = QPushButton("Open Log File")
        self.open_button.clicked.connect(self.open_file)

        self.convert_button = QPushButton("Convert raw.log")
        self.convert_button.clicked.connect(self.convert_raw_file)

        self.grep_input = QLineEdit()
        self.grep_input.setPlaceholderText("Enter pattern...")

        self.regex_checkbox = QCheckBox("Regex")
        self.case_checkbox = QCheckBox("Case sensitive")

        self.grep_button = QPushButton("Grep")
        self.grep_button.clicked.connect(lambda: self.run_operation("grep"))

        self.exclude_button = QPushButton("Exclude")
        self.exclude_button.clicked.connect(lambda: self.run_operation("exclude"))

        self.result_counter = QLabel("Lines: 0")

        self.top_bar.addWidget(self.open_button)
        self.top_bar.addWidget(self.convert_button)
        self.top_bar.addWidget(self.grep_input)
        self.top_bar.addWidget(self.regex_checkbox)
        self.top_bar.addWidget(self.case_checkbox)
        self.top_bar.addWidget(self.grep_button)
        self.top_bar.addWidget(self.exclude_button)
        self.top_bar.addWidget(self.result_counter)

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)

        self.main_layout.addLayout(self.top_bar)
        self.main_layout.addWidget(self.tabs)

        self.setLayout(self.main_layout)

    def open_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Open Log File",
            "",
            "Log Files (*.log *.txt);;All Files (*)"
        )

        if not file_path:
            return
        
    def open_file_by_path(self, file_path):

        lines = self.loader.load_file(file_path)

        tab_widget = LogTab(lines)

        self.results_by_item[id(tab_widget.root_item)] = tab_widget.root_result

        self.display_result(tab_widget, tab_widget.root_result)

        self.result_counter.setText(
            f"Lines: {tab_widget.root_result.line_count()}"
        )

        tab_widget.tree.itemClicked.connect(
            lambda item: self.show_result(item)
        )

        file_name = file_path.split("/")[-1]

        self.tabs.addTab(tab_widget, file_name)
        self.tabs.setCurrentWidget(tab_widget)

    def convert_raw_file(self):
        input_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select raw.log file",
            "",
            "Raw Log Files (*.log *.txt);;All Files (*)"
        )

        if not input_path:
            return

        output_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save converted trace file",
            "",
            "Log Files (*.log *.txt);;All Files (*)"
        )

        if not output_path:
            return

        try:
            self.raw_converter.convert_file(input_path, output_path)
            self.open_file_by_path(output_path)

        except Exception as error:
            QMessageBox.warning(
                self,
                "Conversion error",
                str(error)
            )

    def close_tab(self, index):
        widget = self.tabs.widget(index)

        if widget:
            self.remove_tree_results(widget.tree.invisibleRootItem())

        self.tabs.removeTab(index)

    def remove_tree_results(self, item):
        for i in range(item.childCount()):
            child = item.child(i)
            self.results_by_item.pop(id(child), None)
            self.remove_tree_results(child)

    def show_result(self, item):
        current_tab = self.tabs.currentWidget()

        if not current_tab:
            return

        result = self.results_by_item.get(id(item))

        if not result:
            return

        self.display_result(current_tab, result)

        self.result_counter.setText(
            f"Lines: {result.line_count()}"
        )

    def run_operation(self, operation_type):
        pattern = self.grep_input.text().strip()

        if not pattern:
            QMessageBox.warning(self, "Error", "Enter pattern")
            return

        current_tab = self.tabs.currentWidget()

        if not current_tab:
            QMessageBox.warning(self, "Error", "No log opened")
            return

        tree = current_tab.tree
        selected_items = tree.selectedItems()

        if not selected_items:
            QMessageBox.warning(self, "Error", "Select operation in tree")
            return

        selected_item = selected_items[0]
        source_result = self.results_by_item.get(id(selected_item))

        if not source_result:
            return

        use_regex = self.regex_checkbox.isChecked()
        case_sensitive = self.case_checkbox.isChecked()

        try:
            filtered_indexes = self.filter_indexes(
                current_tab=current_tab,
                source_indexes=source_result.line_indexes,
                pattern=pattern,
                operation_type=operation_type,
                use_regex=use_regex,
                case_sensitive=case_sensitive
            )

            if operation_type == "grep":
                operation_name = f"GREP {pattern}"
            elif operation_type == "exclude":
                operation_name = f"EXCLUDE {pattern}"
            else:
                return

        except Exception as error:
            QMessageBox.warning(self, "Regex error", str(error))
            return

        new_result = GrepResult(
            name=operation_name,
            pattern=pattern,
            line_indexes=filtered_indexes,
            source_name=source_result.name,
            operation=operation_type
        )

        child_item = QTreeWidgetItem(
            [f"{operation_name} ({new_result.line_count()})"]
        )

        selected_item.addChild(child_item)
        selected_item.setExpanded(True)

        self.results_by_item[id(child_item)] = new_result

        tree.setCurrentItem(child_item)

        self.display_result(current_tab, new_result)

        self.result_counter.setText(
            f"Lines: {new_result.line_count()}"
        )

    def filter_indexes(
        self,
        current_tab,
        source_indexes,
        pattern,
        operation_type,
        use_regex,
        case_sensitive
):
        filtered_indexes = []

        matcher = self.engine.create_matcher(
            pattern,
            use_regex=use_regex,
            case_sensitive=case_sensitive
        )

        for index in source_indexes:

            line = current_tab.original_lines[index]

            matched = matcher(line)

            if operation_type == "grep" and matched:
                filtered_indexes.append(index)

            elif operation_type == "exclude" and not matched:
                filtered_indexes.append(index)

        return filtered_indexes

    def display_result(self, tab_widget, result):
        lines = self.get_lines_by_indexes(
            tab_widget,
            result.line_indexes
        )

        self.display_lines(tab_widget.viewer, lines)

    def get_lines_by_indexes(self, tab_widget, line_indexes):
        return [
            tab_widget.original_lines[index]
            for index in line_indexes
            if index < len(tab_widget.original_lines)
        ]

    def display_lines(self, viewer, lines, limit=50000):
        total_lines = len(lines)

        if total_lines > limit:
            visible_lines = lines[:limit]
            text = "\n".join(visible_lines)
            text += f"\n\n--- Showing first {limit} of {total_lines} ---"
        else:
            text = "\n".join(lines)

        viewer.setPlainText(text)
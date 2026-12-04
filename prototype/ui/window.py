from pydantic import ValidationError
from PySide6.QtCore import QSignalBlocker, Qt
from PySide6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QStackedWidget,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from scenario.loader import load_scenario_file
from scenario.sample import SAMPLE_SCENARIO
from sim.controller import SimulationController
from sim.engine import FileDetails


def format_file_details(file: FileDetails) -> str:
    """Metadata lines, a blank line, then the file's text contents."""
    unit = "byte" if file.size_bytes == 1 else "bytes"
    lines = [
        f"Name: {file.name}",
        f"Virtual path: {file.path}",
        f"Size: {file.size_bytes} {unit}",
        f"SHA-256: {file.sha256}",
        f"Created: {file.created_at:%Y-%m-%d %H:%M:%S} UTC",
        f"Modified: {file.modified_at:%Y-%m-%d %H:%M:%S} UTC",
    ]
    return "\n".join(lines) + "\n\n" + file.contents


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.controller = SimulationController()
        self.setWindowTitle("Cyber Sandbox")
        self.resize(800, 500)

        self.pages = QStackedWidget()
        self.setCentralWidget(self.pages)
        self._build_start_page()
        self._build_scenario_page()

    def _build_start_page(self) -> None:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel("Cyber Sandbox — offline prototype"))
        layout.addWidget(QLabel("Start the sample or load a scenario JSON file."))
        self.start_button = QPushButton("Start scenario")
        self.start_button.clicked.connect(self._start_scenario)
        layout.addWidget(self.start_button)
        self.load_button = QPushButton("Load scenario JSON")
        self.load_button.clicked.connect(self._load_scenario)
        layout.addWidget(self.load_button)
        layout.addStretch()
        self.pages.addWidget(page)

    def _build_scenario_page(self) -> None:
        page = QWidget()
        layout = QVBoxLayout(page)
        self.title = QLabel()
        self.description = QLabel()
        self.title.setTextFormat(Qt.TextFormat.PlainText)
        self.description.setTextFormat(Qt.TextFormat.PlainText)
        self.description.setWordWrap(True)
        layout.addWidget(self.title)
        layout.addWidget(self.description)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)
        file_page = QWidget()
        file_layout = QVBoxLayout(file_page)
        file_layout.addWidget(QLabel("Simulated files"))

        self.directory_label = QLabel()
        file_layout.addWidget(self.directory_label)
        files_layout = QHBoxLayout()
        self.file_list = QListWidget()
        self.file_list.currentItemChanged.connect(self._selection_changed)
        self.details = QPlainTextEdit()
        self.details.setReadOnly(True)
        self.details.setPlaceholderText("Select a simulated file to inspect it.")
        files_layout.addWidget(self.file_list)
        files_layout.addWidget(self.details)
        file_layout.addLayout(files_layout)

        actions = QHBoxLayout()
        self.up_button = QPushButton("Up")
        self.up_button.clicked.connect(self._go_up)
        actions.addWidget(self.up_button)
        self.create_button = QPushButton("New simulated file")
        self.create_button.clicked.connect(self._create_file)
        actions.addWidget(self.create_button)
        self.delete_button = QPushButton("Delete simulated file")
        self.delete_button.setEnabled(False)
        self.delete_button.clicked.connect(self._delete_selected)
        actions.addWidget(self.delete_button)
        file_layout.addLayout(actions)
        self.tabs.addTab(file_page, "Files")
        self._build_managers()

        footer = QHBoxLayout()
        self.demo_button = QPushButton("Run scripted malware event")
        self.demo_button.clicked.connect(self._run_malware_event)
        footer.addWidget(self.demo_button)
        footer.addWidget(QLabel("All activity is simulated."))
        self.back_button = QPushButton("Back to start")
        self.back_button.clicked.connect(lambda: self.pages.setCurrentIndex(0))
        footer.addWidget(self.back_button)
        layout.addLayout(footer)
        self.pages.addWidget(page)

    def _build_managers(self) -> None:
        def make_view(title: str) -> tuple[QVBoxLayout, QListWidget, QPlainTextEdit]:
            page = QWidget()
            layout = QVBoxLayout(page)
            content = QHBoxLayout()
            listing = QListWidget()
            details = QPlainTextEdit()
            details.setReadOnly(True)
            details.setPlaceholderText("Select an item for details.")
            content.addWidget(listing)
            content.addWidget(details)
            layout.addLayout(content)
            self.tabs.addTab(page, title)
            return layout, listing, details

        layout, self.process_list, self.process_details = make_view("Processes")
        self.process_list.currentItemChanged.connect(self._process_selected)
        self.terminate_button = QPushButton("Terminate simulated process")
        self.terminate_button.clicked.connect(self._terminate_process)
        layout.addWidget(self.terminate_button)

        layout, self.network_list, self.network_details = make_view("Network")
        self.network_list.currentItemChanged.connect(self._connection_selected)
        self.close_connection_button = QPushButton("Close simulated connection")
        self.close_connection_button.clicked.connect(self._close_connection)
        layout.addWidget(self.close_connection_button)

        _, self.log_list, self.log_details = make_view("System log")
        self.log_list.currentItemChanged.connect(self._event_selected)

    def _refresh_managers(self) -> None:
        def populate(widget: QListWidget, entries: list[tuple[str, object]]) -> None:
            current = widget.currentItem()
            selected = current.data(Qt.ItemDataRole.UserRole) if current else None
            with QSignalBlocker(widget):
                widget.clear()
                for label, key in entries:
                    item = QListWidgetItem(label)
                    item.setData(Qt.ItemDataRole.UserRole, key)
                    widget.addItem(item)
                    if key == selected:
                        widget.setCurrentItem(item)

        populate(self.process_list, [
            (f"{state.process.name}  |  PID {state.process.pid}  |  {state.status}",
             state.process.pid)
            for state in self.controller.processes() if state.status == "RUNNING"
        ])
        populate(self.network_list, [
            (f"{c.source_ip}:{c.source_port} → {c.destination_ip}:{c.destination_port}  |  {c.status}", c.id)
            for c in self.controller.connections()
        ])
        populate(self.log_list, [
            (f"{event.recorded_at.isoformat()}  |  {event.event_type}  |  {event.description}", event)
            for event in self.controller.events()
        ])
        self._process_selected(self.process_list.currentItem())
        self._connection_selected(self.network_list.currentItem())
        self._event_selected(self.log_list.currentItem())
        self.demo_button.setEnabled(self.controller.engine.malware_event_available)

    def _process_selected(self, item: QListWidgetItem | None) -> None:
        self.terminate_button.setEnabled(item is not None)
        self.process_details.clear()
        if item is not None:
            pid = item.data(Qt.ItemDataRole.UserRole)
            state = next(state for state in self.controller.processes() if state.process.pid == pid)
            process = state.process
            self.process_details.setPlainText(
                f"Name: {process.name}\nPID: {pid}\nStatus: {state.status}\n"
                f"Suspicious: {'Yes' if process.suspicious else 'No'}\n\n{process.description}"
            )

    def _connection_selected(self, item: QListWidgetItem | None) -> None:
        self.network_details.clear()
        self.close_connection_button.setEnabled(False)
        if item is not None:
            connection = next(c for c in self.controller.connections()
                              if c.id == item.data(Qt.ItemDataRole.UserRole))
            self.close_connection_button.setEnabled(connection.status != "CLOSED")
            self.network_details.setPlainText(
                f"Connection: {connection.id}\nProtocol: {connection.protocol}\n"
                f"Source: {connection.source_ip}:{connection.source_port}\n"
                f"Destination: {connection.destination_ip}:{connection.destination_port}\n"
                f"Status: {connection.status}\nOwning PID: {connection.pid if connection.pid is not None else 'Unknown'}\n\n"
                f"{connection.description}"
            )

    def _event_selected(self, item: QListWidgetItem | None) -> None:
        self.log_details.clear()
        if item is not None:
            event = item.data(Qt.ItemDataRole.UserRole)
            self.log_details.setPlainText(
                f"Timestamp: {event.recorded_at.isoformat()}\nType: {event.event_type}\n"
                f"Suspicious: {'Yes' if event.suspicious else 'No'}\n\n{event.description}"
            )

    def _terminate_process(self) -> None:
        item = self.process_list.currentItem()
        if item is None:
            return
        pid = item.data(Qt.ItemDataRole.UserRole)
        if QMessageBox.question(self, "Terminate simulated process",
                f"Terminate simulated PID {pid}? Host processes are unaffected.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No) != QMessageBox.StandardButton.Yes:
            return
        try:
            self.controller.terminate_process(pid)
        except ValueError as error:
            QMessageBox.warning(self, "Cannot terminate process", str(error))
            self._refresh_managers()

    def _close_connection(self) -> None:
        item = self.network_list.currentItem()
        if item is None:
            return
        connection_id = item.data(Qt.ItemDataRole.UserRole)
        if QMessageBox.question(self, "Close simulated connection",
                f"Close {connection_id}? Host connections are unaffected.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No) != QMessageBox.StandardButton.Yes:
            return
        try:
            self.controller.close_connection(connection_id)
        except ValueError as error:
            QMessageBox.warning(self, "Cannot close connection", str(error))
            self._refresh_managers()

    def _run_malware_event(self) -> None:
        try:
            self.controller.run_malware_event()
        except ValueError as error:
            QMessageBox.warning(self, "Cannot run scripted event", str(error))

    def _start_scenario(self) -> None:
        self._show_scenario(SAMPLE_SCENARIO)

    def _load_scenario(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Load scenario JSON", "", "JSON files (*.json);;All files (*)"
        )
        if not path:
            return
        try:
            scenario = load_scenario_file(path)
        except (OSError, UnicodeError) as error:
            QMessageBox.critical(self, "Cannot read scenario", str(error))
            return
        except ValidationError as error:
            QMessageBox.critical(self, "Scenario validation failed", str(error))
            return
        self._show_scenario(scenario)

    def _show_scenario(self, data: object) -> None:
        try:
            scenario = self.controller.start_scenario(data)
        except ValidationError as error:
            QMessageBox.critical(self, "Scenario validation failed", str(error))
            return

        self.title.setText(scenario.title)
        self.description.setText(scenario.description)
        self.controller.engine.subscribe(self._refresh_managers)
        self.tabs.setCurrentIndex(0)
        self._refresh_managers()
        initial_directory = (
            "/home/student"
            if any(file.path.startswith("/home/student/") for file in scenario.files)
            else "/"
        )
        self._show_directory(initial_directory)
        self.pages.setCurrentIndex(1)

    def _show_directory(self, path: str) -> None:
        self.current_directory = path
        self.directory_label.setText(f"Virtual path: {path}")
        self.up_button.setEnabled(path != "/")
        self.file_list.clear()
        for entry in self.controller.list_directory(path):
            label = f"{entry.name}/" if entry.is_directory else entry.name
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, entry.path)
            item.setData(Qt.ItemDataRole.UserRole + 1, entry.is_directory)
            self.file_list.addItem(item)
        self.details.clear()
        self.delete_button.setEnabled(False)

    def _go_up(self) -> None:
        if self.current_directory == "/":
            return
        parent = self.current_directory.rsplit("/", 1)[0] or "/"
        self._show_directory(parent)

    def _create_file(self) -> None:
        name, accepted = QInputDialog.getText(
            self, "New simulated file", "File name:"
        )
        if not accepted:
            return
        contents, accepted = QInputDialog.getMultiLineText(
            self, "New simulated file", "Text contents:"
        )
        if not accepted:
            return
        try:
            path = self.controller.create_file(self.current_directory, name, contents)
        except ValueError as error:
            QMessageBox.warning(self, "Cannot create file", str(error))
            return
        self._show_directory(self.current_directory)
        for row in range(self.file_list.count()):
            item = self.file_list.item(row)
            if item.data(Qt.ItemDataRole.UserRole) == path:
                self.file_list.setCurrentItem(item)
                break

    def _selection_changed(self, current: QListWidgetItem | None) -> None:
        self.details.clear()
        self.delete_button.setEnabled(current is not None)
        if current is None:
            return
        path = current.data(Qt.ItemDataRole.UserRole)
        if current.data(Qt.ItemDataRole.UserRole + 1):
            self._show_directory(path)
            return
        try:
            file = self.controller.inspect_file(path)
        except ValueError as error:
            self.delete_button.setEnabled(False)
            QMessageBox.warning(self, "Cannot inspect file", str(error))
            return
        self.details.setPlainText(format_file_details(file))

    def _delete_selected(self) -> None:
        item = self.file_list.currentItem()
        if item is None:
            return
        path = item.data(Qt.ItemDataRole.UserRole)
        answer = QMessageBox.question(
            self,
            "Delete simulated file",
            f"Delete {path} from this scenario? No host file will be deleted.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            self.controller.delete_file(path)
        except ValueError as error:
            QMessageBox.warning(self, "Cannot delete file", str(error))
            return
        with QSignalBlocker(self.file_list):
            self.file_list.takeItem(self.file_list.row(item))
            self.file_list.setCurrentRow(-1)
        self.details.clear()
        self.delete_button.setEnabled(False)

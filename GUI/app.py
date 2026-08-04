import sys
from pathlib import Path
from PyQt6.QtCore import QTimer

from Importation.data_importer import DataImporter
from Importation.validation import ImporterValidator
from Importation.database_builder import DatabaseBuilder
from Importation.communication_models import CommunicationDatabase
from Decoding.decoder_engine import DecoderEngine
from Traces.traces_import import TraceImporter
from GUI.ui.loading_page import LoadingPage

from PyQt6.QtWidgets import QMessageBox
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QSplitter, QVBoxLayout, QWidget,
    QToolBar, QFileDialog, QStackedWidget, QLabel, QPushButton, QHBoxLayout,
    QFrame, QProgressBar
)

from GUI.ui import BottomPanel, LeftPanel, RightPanel, WorkspacePanel


class SignalAnalyzerWindow(QMainWindow):

    def __init__(self, database):
        super().__init__()
        self.database = database
        self.trace_database = None
        self.decoded_database = None
        self.setWindowTitle("Automotive Signal Analyzer")
        self.resize(1600, 1000)

        self.central_stack = QStackedWidget()
        self.setCentralWidget(self.central_stack)

        # Loading page
        self._build_loading_page()

        # Application pages
        self._setup_menu_bar()
        self._setup_top_ingestion_ribbon()
        self._build_welcome_page()
        self._build_main_workspace()

        # Show Loading Page initially
        self.central_stack.setCurrentIndex(0)
        self.can_toolbar.setVisible(False)
        self.lin_toolbar.setVisible(False)

    def _build_loading_page(self):

        self.loading_page = LoadingPage()

        self.central_stack.addWidget(
            self.loading_page
        )

    def _setup_menu_bar(self):
        """Creates the native system main window menu bar."""
        menu_bar = self.menuBar()

        # File Menu
        file_menu = menu_bar.addMenu("&File")

        open_welcome_act = QAction("🏠 Go to Welcome Page", self)
        open_welcome_act.triggered.connect(self._show_welcome_page)
        file_menu.addAction(open_welcome_act)

        file_menu.addSeparator()

        exit_act = QAction("❌ Exit Application", self)
        exit_act.triggered.connect(self.close)
        file_menu.addAction(exit_act)

        # View Menu
        view_menu = menu_bar.addMenu("&View")

        toggle_workspace_act = QAction("📊 Switch to Analytics Workspace", self)
        toggle_workspace_act.triggered.connect(self._show_main_workspace)
        view_menu.addAction(toggle_workspace_act)

        # Help Menu
        help_menu = menu_bar.addMenu("&Help")
        about_act = QAction("ℹ About", self)
        help_menu.addAction(about_act)

    def _build_welcome_page(self):
        """Clean minimal welcome page with loading actions."""
        welcome_widget = QWidget()
        welcome_widget.setObjectName("appSurface")
        welcome_layout = QVBoxLayout(welcome_widget)
        welcome_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        welcome_layout.setSpacing(24)

        # Welcome Text Header
        title_lbl = QLabel("🔧 Automotive Signal Analyzer")
        title_lbl.setStyleSheet("font-size: 26px; font-weight: 700; color: #f3f6fb;")

        subtitle_lbl = QLabel("Professional CAN / LIN Bus Analysis Platform")
        subtitle_lbl.setStyleSheet("font-size: 13px; color: #8e9bad;")

        # Quick Start Action Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(16)
        btn_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        btn_load_can = QPushButton("🔌 Load CAN Database")
        btn_load_can.setObjectName("actionButton")
        btn_load_can.setFixedSize(220, 48)
        btn_load_can.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_load_can.clicked.connect(
            lambda: self._exec_file_import_dialog(
                "CAN",
                "CAN Databases (*.dbc *.xlsx *.csv)"
            )
        )

        btn_load_lin = QPushButton("⚡ Load LIN Database")
        btn_load_lin.setObjectName("secondaryButton")
        btn_load_lin.setFixedSize(220, 48)
        btn_load_lin.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_load_lin.clicked.connect(
            lambda: self._exec_file_import_dialog(
                "LIN",
                "LIN Description Files (*.ldf *.xlsx)"
            )
        )

        btn_skip = QPushButton("📊 Open Workspace →")
        btn_skip.setObjectName("ghostButton")
        btn_skip.setFixedSize(200, 48)
        btn_skip.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_skip.clicked.connect(self._show_main_workspace)

        btn_layout.addWidget(btn_load_can)
        btn_layout.addWidget(btn_load_lin)
        btn_layout.addWidget(btn_skip)

        # Status / Loading indicator
        self.welcome_status = QLabel("")
        self.welcome_status.setStyleSheet("color: #8e9bad; font-size: 10pt;")
        self.welcome_status.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Compile Layout
        welcome_layout.addStretch(2)
        welcome_layout.addWidget(title_lbl, alignment=Qt.AlignmentFlag.AlignCenter)
        welcome_layout.addWidget(subtitle_lbl, alignment=Qt.AlignmentFlag.AlignCenter)
        welcome_layout.addSpacing(30)
        welcome_layout.addLayout(btn_layout)
        welcome_layout.addSpacing(16)
        welcome_layout.addWidget(self.welcome_status, alignment=Qt.AlignmentFlag.AlignCenter)
        welcome_layout.addStretch(3)

        self.central_stack.addWidget(welcome_widget)  # Index 0

    def _build_main_workspace(self):
        """
        Build the main analysis workspace.
        """

        workspace_page_widget = QWidget()

        page_layout = QVBoxLayout(
            workspace_page_widget
        )

        page_layout.setContentsMargins(
            0, 0, 0, 0
        )

        # Panels

        self.left_panel = LeftPanel(
            can_frames=list(
                self.database.can_frames.values()
            ),
            lin_frames=list(
                self.database.lin_frames.values()
            )
        )

        self.workspace = WorkspacePanel()

        self.right_panel = RightPanel()

        self.bottom_panel = BottomPanel()

        # Splitter

        main_splitter = QSplitter(
            Qt.Orientation.Horizontal
        )

        main_splitter.setObjectName(
            "mainSplitter"
        )

        main_splitter.addWidget(
            self.left_panel
        )

        main_splitter.addWidget(
            self.workspace
        )

        main_splitter.addWidget(
            self.right_panel
        )

        main_splitter.setStretchFactor(
            0, 1
        )

        main_splitter.setStretchFactor(
            1, 4
        )

        main_splitter.setStretchFactor(
            2, 1
        )

        main_splitter.setSizes(
            [
                300,
                900,
                350
            ]
        )

        page_layout.addWidget(
            main_splitter,
            1
        )

        page_layout.addWidget(
            self.bottom_panel
        )

        # =============================
        # Signal connections
        # =============================

        self.left_panel.signal_selected.connect(
            self.show_signal
        )

        self.workspace.cursor_delta_changed.connect(
            self.bottom_panel.set_measured_deltas
        )

        # Plot point -> Right Inspector

        self.workspace.point_selected.connect(
            self.right_panel.update_point
        )

        total_frames = (
                len(self.database.can_frames)
                +
                len(self.database.lin_frames)
        )

        self.bottom_panel.set_message(
            f"Loaded {total_frames} frames."
        )

        self.central_stack.addWidget(
            workspace_page_widget
        )

    def _setup_top_ingestion_ribbon(self):
        """Creates top panel toolbars divided specifically for high-speed file loading."""
        # --- CAN FILE INGESTION CONTROLS ---
        self.can_toolbar = QToolBar("CAN Ingestion Segment")
        self.can_toolbar.setObjectName("commandBar")
        self.can_toolbar.setMovable(False)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, self.can_toolbar)

        load_can_log = QAction("🔌 Load CAN Log (.blf/.asc)", self)
        load_can_database = QAction("📊 Load CAN Database (.dbc/.xlsx/.csv)", self)

        self.can_toolbar.addAction(load_can_log)
        self.can_toolbar.addAction(load_can_database)

        self.addToolBarBreak(Qt.ToolBarArea.TopToolBarArea)

        # --- LIN FILE INGESTION CONTROLS ---
        self.lin_toolbar = QToolBar("LIN Ingestion Segment")
        self.lin_toolbar.setObjectName("commandBar")
        self.lin_toolbar.setMovable(False)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, self.lin_toolbar)

        load_lin_log = QAction("⚡ Load LIN Log (.asc)", self)
        load_lin_excel = QAction("📋 Load LIN Specification (.xlsx/.ldf)", self)

        self.lin_toolbar.addAction(load_lin_log)
        self.lin_toolbar.addAction(load_lin_excel)

        # Connect dialog triggers
        load_can_log.triggered.connect(
            lambda: self._exec_file_import_dialog("CAN", "Log Trace Files (*.blf *.asc)")
        )
        load_can_database.triggered.connect(
            lambda: self._exec_file_import_dialog("CAN", "CAN Databases (*.dbc *.xlsx *.csv)")
        )
        load_lin_log.triggered.connect(
            lambda: self._exec_file_import_dialog("LIN", "LIN Records (*.asc)")
        )
        load_lin_excel.triggered.connect(
            lambda: self._exec_file_import_dialog("LIN", "LIN Description Files (*.ldf *.xlsx)")
        )

    # --- Page Flipping View Control Operations ---
    def _show_welcome_page(self):
        # Show Loading Page initially
        self.central_stack.setCurrentIndex(1)
        self.can_toolbar.setVisible(False)
        self.lin_toolbar.setVisible(False)

    def _show_main_workspace(self):
        self.central_stack.setCurrentIndex(2)
        self.can_toolbar.setVisible(True)
        self.lin_toolbar.setVisible(True)

    def finish_loading(self):

        self.central_stack.setCurrentIndex(1)

        self.can_toolbar.setVisible(False)
        self.lin_toolbar.setVisible(False)
    def _exec_file_import_dialog(self, protocol_type, file_filter):
        path, _ = QFileDialog.getOpenFileName(
            self,
            f"Select {protocol_type} Resource Target",
            "",
            file_filter
        )

        if not path:
            return

        extension = Path(path).suffix.lower()

        # =====================================================
        # TRACE IMPORT
        # =====================================================
        if extension in [".blf", ".asc", ".ttl"]:
            self.welcome_status.setText("⏳ Importing trace file...")
            QApplication.processEvents()

            trace_importer = TraceImporter()
            trace_database = trace_importer.import_trace(path)
            self.trace_database = trace_database

            self._decode_if_ready()

            self.bottom_panel.set_message(
                f"Trace imported successfully. "
                f"{trace_database.get_frame_count()} frames loaded."
            )
            self._show_main_workspace()
            return

        # =====================================================
        # DATABASE IMPORT
        # =====================================================
        self.welcome_status.setText(f"⏳ Loading {protocol_type} database...")
        QApplication.processEvents()

        importer = DataImporter()

        if protocol_type == "CAN":
            imported_data = importer.import_database(can_file=path)
            raw_data = imported_data["CAN"]
        else:
            imported_data = importer.import_database(lin_file=path)
            raw_data = imported_data["LIN"]

        # =====================================================
        # VALIDATION
        # =====================================================
        validator = ImporterValidator()
        validated = validator.validate(raw_data)

        if validated.get("type") == "error":
            self.welcome_status.setText("❌ Import failed — see dialog")
            QMessageBox.critical(
                self,
                "Database Validation",
                "\n".join(validated.get("errors", []))
            )
            return

        # =====================================================
        # BUILD COMMUNICATION DATABASE
        # =====================================================
        builder = DatabaseBuilder()
        self.database = builder.build_database(validated)
        self._decode_if_ready()

        # Update GUI
        self.left_panel.load_database(
            self.database,
            self.decoded_database
        )
        total_frames = (
            len(self.database.can_frames) +
            len(self.database.lin_frames)
        )

        self.bottom_panel.set_message(
            f"{protocol_type} database imported successfully. "
            f"{total_frames} frames loaded."
        )

        self._show_main_workspace()

    def _decode_if_ready(self):
        """
        Decode the trace once both the communication
        database and trace database are available.
        """

        if self.trace_database is None:
            return

        if (
                len(self.database.can_frames) == 0 and
                len(self.database.lin_frames) == 0
        ):
            return

        decoder = DecoderEngine()

        self.decoded_database = decoder.decode(
            self.trace_database,
            self.database
        )

        self.bottom_panel.set_message(
            "Trace decoded successfully."
        )

    def show_signal(
            self,
            frame,
            signal,
            bus_type="CAN"
    ):

        if self.decoded_database is None:
            self.bottom_panel.set_message(
                "No decoded trace available."
            )

            return

        decoded_signal = (
            self.decoded_database.get_signal(
                frame,
                signal
            )
        )

        if decoded_signal is None:
            QMessageBox.warning(
                self,
                "Signal unavailable",
                "No decoded samples found for this signal."
            )

            return

        # Update inspector

        self.right_panel.update_signal(
            frame,
            signal,
            decoded_signal,
            bus_type
        )

        # Plot signal

        self.workspace.plot_signal(
            decoded_signal
        )

        self.bottom_panel.set_message(
            f"{frame.frame_name} / "
            f"{signal.signal_name} selected"
        )
def _load_stylesheet(app):
    stylesheet_path = Path(__file__).resolve().parent / "ui" / "styles" / "dark_theme.qss"
    if stylesheet_path.exists():
        app.setStyleSheet(stylesheet_path.read_text(encoding="utf-8"))


def run_app():
    qt_app = QApplication(sys.argv)
    qt_app.setStyle("Fusion")

    _load_stylesheet(qt_app)

    database = CommunicationDatabase()
    window = SignalAnalyzerWindow(database)
    window.show()
    window.loading_page.set_status(
        "Initializing application..."
    )

    QTimer.singleShot(
        1000,
        lambda: window.loading_page.set_status(
            "Loading user interface..."
        )
    )

    QTimer.singleShot(
        2000,
        lambda: window.loading_page.set_status(
            "Loading communication modules..."
        )
    )

    QTimer.singleShot(
        3000,
        lambda: window.loading_page.set_status(
            "Preparing workspace..."
        )
    )

    QTimer.singleShot(
        4500,
        lambda: window.loading_page.set_status(
            "Ready!"
        )
    )

    QTimer.singleShot(
        5000,
        window.finish_loading
    )
    sys.exit(qt_app.exec())


if __name__ == "__main__":
    sys.exit(run_app())
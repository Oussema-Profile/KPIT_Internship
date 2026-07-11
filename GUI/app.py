import math
import os
import sys
from pathlib import Path

from Importation.data_importer import DataImporter
from Importation.validation import ImporterValidator
from Importation.database_builder import DatabaseBuilder
from Importation.communication_models import CommunicationDatabase

from PyQt6.QtWidgets import QMessageBox
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QSplitter, QVBoxLayout, QWidget,
    QToolBar, QFileDialog, QStackedWidget, QLabel, QPushButton, QHBoxLayout
)

from GUI.ui import BottomPanel, LeftPanel, RightPanel, WorkspacePanel

class SignalAnalyzerWindow(QMainWindow):

    def __init__(self, database):
        super().__init__()
        self.database = database
        self.setWindowTitle("Automotive Signal Analyzer")
        self.resize(1400, 900)

        # 1. Initialize the Central Multi-Page Stack Manager
        self.central_stack = QStackedWidget()
        self.setCentralWidget(self.central_stack)

        # 2. Build out the Pages
        self._setup_menu_bar()              # Top Windows System Menu Bar
        self._setup_top_ingestion_ribbon()   # Protocol Toolbars (Hidden on Welcome Page)
        self._build_welcome_page()          # Page index 0
        self._build_main_workspace()        # Page index 1

        # 3. Show Welcome Page initially and configure toolbar states
        self.central_stack.setCurrentIndex(0)
        self.can_toolbar.setVisible(False)
        self.lin_toolbar.setVisible(False)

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
        """Constructs a clean landing interface with loading shortcuts."""
        welcome_widget = QWidget()
        welcome_layout = QVBoxLayout(welcome_widget)
        welcome_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        welcome_layout.setSpacing(20)

        # Welcome Text Header
        title_lbl = QLabel("Welcome to Automotive Signal Analyzer")
        title_lbl.setStyleSheet("font-size: 24px; font-weight: bold; color: #3498db;")
        subtitle_lbl = QLabel("Select an onboarding action to initialize telemetry processing pipelines.")
        subtitle_lbl.setStyleSheet("font-size: 14px; color: #7f8c8d;")

        # Quick Start Action Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)

        btn_load_can = QPushButton("🔌 Load CAN Database")
        btn_load_can.setFixedSize(200, 50)
        btn_load_can.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_load_can.clicked.connect(
            lambda: self._exec_file_import_dialog("CAN", "Spreadsheet Matrix (*.xlsx *.csv)"))

        btn_skip = QPushButton("📊 Go straight to Workspace →")
        btn_skip.setFixedSize(220, 50)
        btn_skip.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_skip.setStyleSheet("background-color: #2ecc71; color: white; font-weight: bold; border-radius: 4px;")
        btn_skip.clicked.connect(self._show_main_workspace)

        btn_layout.addWidget(btn_load_can)
        btn_layout.addWidget(btn_skip)

        # Compile Layout
        welcome_layout.addStretch()
        welcome_layout.addWidget(title_lbl, alignment=Qt.AlignmentFlag.AlignCenter)
        welcome_layout.addWidget(subtitle_lbl, alignment=Qt.AlignmentFlag.AlignCenter)
        welcome_layout.addSpacing(10)
        welcome_layout.addLayout(btn_layout)
        welcome_layout.addStretch()

        self.central_stack.addWidget(welcome_widget)  # Added at Index 0

    def _build_main_workspace(self):
        """Assembles your primary multi-panel splitting layout engine."""
        workspace_page_widget = QWidget()
        page_layout = QVBoxLayout(workspace_page_widget)
        page_layout.setContentsMargins(0, 0, 0, 0)
        page_layout.setSpacing(8)

        # Initialize presentation panels
        self.left_panel = LeftPanel(

            can_frames=list(self.database.can_frames.values()),

            lin_frames=list(self.database.lin_frames.values())
        )
        self.workspace = WorkspacePanel()
        self.right_panel = RightPanel()
        self.bottom_panel = BottomPanel()

        # Layout Splitter Assembly
        main_splitter = QSplitter(Qt.Orientation.Horizontal)
        main_splitter.addWidget(self.left_panel)
        main_splitter.addWidget(self.workspace)
        main_splitter.addWidget(self.right_panel)
        main_splitter.setStretchFactor(0, 1)
        main_splitter.setStretchFactor(1, 4)
        main_splitter.setStretchFactor(2, 1)
        main_splitter.setSizes([280, 720, 280])

        # Pack splitter components and structural bottom status bar
        page_layout.addWidget(main_splitter, 1)
        page_layout.addWidget(self.bottom_panel, 0)

        # Bind interactive signals across core layout models
        self.left_panel.signal_selected.connect(self.show_signal)
        self.workspace.cursor_delta_changed.connect(self.bottom_panel.set_measured_deltas)

        total_frames = (

                len(self.database.can_frames)

                +
                len(self.database.lin_frames)

        )
        self.bottom_panel.set_message(

            f"Loaded {total_frames} frames."
        )
        self.central_stack.addWidget(workspace_page_widget)  # Added at Index 1

    def _setup_top_ingestion_ribbon(self):
        """Creates top panel toolbars divided specifically for high-speed file loading."""
        # --- CAN FILE INGESTION CONTROLS ---
        self.can_toolbar = QToolBar("CAN Ingestion Segment")
        self.can_toolbar.setMovable(False)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, self.can_toolbar)

        load_can_log = QAction("🔌 Load CAN Log (.blf/.asc)", self)
        load_can_excel = QAction("📊 Load CAN Database (.xlsx/.csv)", self)
        self.can_toolbar.addAction(load_can_log)
        self.can_toolbar.addAction(load_can_excel)

        # Generates clean structural row split for the next protocol toolbar group
        self.addToolBarBreak(Qt.ToolBarArea.TopToolBarArea)

        # --- LIN FILE INGESTION CONTROLS ---
        self.lin_toolbar = QToolBar("LIN Ingestion Segment")
        self.lin_toolbar.setMovable(False)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, self.lin_toolbar)

        load_lin_log = QAction("⚡ Load LIN Log (.asc)", self)
        load_lin_excel = QAction("📋 Load LIN Specification (.xlsx)", self)
        self.lin_toolbar.addAction(load_lin_log)
        self.lin_toolbar.addAction(load_lin_excel)

        # Connect dialog triggers
        load_can_log.triggered.connect(lambda: self._exec_file_import_dialog("CAN", "Log Trace Files (*.blf *.asc)"))
        load_can_excel.triggered.connect(
            lambda: self._exec_file_import_dialog("CAN", "Spreadsheet Matrix (*.xlsx *.csv)"))
        load_lin_log.triggered.connect(lambda: self._exec_file_import_dialog("LIN", "LIN Records (*.asc)"))
        load_lin_excel.triggered.connect(
            lambda: self._exec_file_import_dialog("LIN", "LIN Description Files (*.ldf *.xlsx)"))

    # --- Page Flipping View Control Operations ---
    def _show_welcome_page(self):
        self.central_stack.setCurrentIndex(0)
        self.can_toolbar.setVisible(False)
        self.lin_toolbar.setVisible(False)

    def _show_main_workspace(self):
        self.central_stack.setCurrentIndex(1)
        self.can_toolbar.setVisible(True)
        self.lin_toolbar.setVisible(True)

    def _exec_file_import_dialog(self, protocol_type, file_filter):

        path, _ = QFileDialog.getOpenFileName(
            self,
            f"Select {protocol_type} Resource Target",
            "",
            file_filter
        )

        if not path:
            return

        # ==============================
        # 1. IMPORT
        # ==============================
        importer = DataImporter()

        if protocol_type == "CAN":
            imported_data = importer.import_database(can_file=path)
            raw_data = imported_data[protocol_type]
        else:
            imported_data = importer.import_database(lin_file=path)
            raw_data = imported_data[1]

        # ==============================
        # 2. VALIDATION
        # ==============================
        validator = ImporterValidator()

        validated = validator.validate(raw_data)

        if validated.get("type") == "error":
            QMessageBox.critical(
                self,
                "Database Validation",
                "\n".join(validated.get("errors", []))
            )
            return

        # ==============================
        # 3. BUILD DATABASE
        # ==============================
        builder = DatabaseBuilder()

        self.database = builder.build_database(validated)

        # ==============================
        # 4. UPDATE GUI
        # ==============================
        self.left_panel.load_database(self.database)

        total_frames = (
                len(self.database.can_frames)
                + len(self.database.lin_frames)
        )

        self.bottom_panel.set_message(
            f"{protocol_type} database imported successfully. "
            f"{total_frames} frames loaded."
        )

        self._show_main_workspace()

    def show_signal(self, frame, signal):
        self.right_panel.update_visualization_displays(signal.signal_name, getattr(signal, 'offset', 0.0),
                                                       getattr(signal, 'unit', '-'))
        self.bottom_panel.set_message(f"{frame.frame_name} / {signal.signal_name} selected")

        x_values = [index * 0.05 for index in range(240)]
        base = signal.offset
        amplitude = max(signal.scaling_factor * 50.0, 1.0)
        y_values = [
            base + amplitude * math.sin((index / 18.0) + (signal.start_bit / 8.0))
            for index in range(240)
        ]

        target_chart = "VehicleSpeed" if "speed" in signal.signal_name.lower() else "EngineSpeed"
        self.workspace.update_plot_stream(target_chart, x_values, y_values)


def _load_stylesheet(app):
    stylesheet_path = Path(__file__).resolve().parent / "ui" / "styles" / "dark_theme.qss"
    if stylesheet_path.exists():
        app.setStyleSheet(stylesheet_path.read_text(encoding="utf-8"))


def run_app():

    qt_app = QApplication(sys.argv)

    _load_stylesheet(qt_app)

    database = CommunicationDatabase()

    window = SignalAnalyzerWindow(database)

    window.show()

    return qt_app.exec()
import sys
from pathlib import Path
from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QPixmap
from resource_utils import resource_path

from Importation.data_importer import DataImporter
from Importation.validation import ImporterValidator
from Importation.database_builder import DatabaseBuilder
from Importation.communication_models import CommunicationDatabase
from Decoding.decoder_engine import DecoderEngine
from Traces.traces_import import TraceImporter
from GUI.ui.loading_page import LoadingPage
from Projects.project_manager import ProjectManager

from PyQt6.QtCore import Qt, QSettings
from PyQt6.QtGui import QAction, QKeySequence
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QSplitter, QVBoxLayout, QWidget,
    QToolBar, QFileDialog, QStackedWidget, QLabel, QPushButton, QHBoxLayout,
    QFrame, QProgressBar, QMessageBox, QScrollArea)
from GUI.ui import BottomPanel, LeftPanel, RightPanel, WorkspacePanel, WorkspaceRibbon


class SignalAnalyzerWindow(QMainWindow):

    def __init__(self, database):
        super().__init__()
        self.database = database
        self.trace_database = None
        self.decoded_database = None
        self.project_manager = ProjectManager()
        self.settings = QSettings("KPIT", "AutomotiveSignalAnalyzer")
        self.current_theme = str(self.settings.value("theme", "dark"))
        self.grid_enabled = self.settings.value("grid_enabled", True, type=bool)

        self.setWindowTitle("Automotive Signal Analyzer")
        icon_path = resource_path("GUI/assets/app_icon.ico")
        if icon_path.exists():
            from PyQt6.QtGui import QIcon
            self.setWindowIcon(QIcon(str(icon_path)))
        self.resize(1600, 1000)

        self.central_stack = QStackedWidget()
        self.setCentralWidget(self.central_stack)

        # Loading page
        self._build_loading_page()

        # Application pages
        self._build_welcome_page()
        self._build_main_workspace()

        # Menu bar & Actions
        self._setup_menu_bar()
        self._wire_ribbon_actions()

        # Apply saved theme & grid preference
        self.apply_theme(self.current_theme)

        # Show Loading Page initially
        self.central_stack.setCurrentIndex(0)

    def _build_loading_page(self):

        self.loading_page = LoadingPage()

        self.central_stack.addWidget(
            self.loading_page
        )

    def _setup_menu_bar(self):
        """Creates the native system main window menu bar with comprehensive options."""
        menu_bar = self.menuBar()
        menu_bar.clear()

        # ---------------- File Menu ----------------
        file_menu = menu_bar.addMenu("&File")

        welcome_act = QAction("🏠 Go to Welcome Page", self)
        welcome_act.setShortcut(QKeySequence("Ctrl+W"))
        welcome_act.triggered.connect(self._show_welcome_page)
        file_menu.addAction(welcome_act)

        workspace_act = QAction("📊 Analytics Workspace", self)
        workspace_act.setShortcut(QKeySequence("Ctrl+M"))
        workspace_act.triggered.connect(self._show_main_workspace)
        file_menu.addAction(workspace_act)

        file_menu.addSeparator()

        load_can_act = QAction("📥 Load CAN Database...", self)
        load_can_act.setShortcut(QKeySequence("Ctrl+Shift+C"))
        load_can_act.triggered.connect(
            lambda: self._exec_file_import_dialog("CAN", "CAN Databases (*.dbc *.xlsx *.xls *.csv)")
        )
        file_menu.addAction(load_can_act)

        load_lin_act = QAction("📥 Load LIN Database...", self)
        load_lin_act.setShortcut(QKeySequence("Ctrl+Shift+L"))
        load_lin_act.triggered.connect(
            lambda: self._exec_file_import_dialog("LIN", "LIN Description Files (*.ldf *.xlsx)")
        )
        file_menu.addAction(load_lin_act)

        load_trace_act = QAction("📡 Load Trace File...", self)
        load_trace_act.setShortcut(QKeySequence("Ctrl+Shift+T"))
        load_trace_act.triggered.connect(
            lambda: self._exec_file_import_dialog("CAN/LIN", "Trace Files (*.blf *.asc *.ttl)")
        )
        file_menu.addAction(load_trace_act)

        file_menu.addSeparator()

        clear_recent_act = QAction("🗑️ Clear Recent Projects", self)
        clear_recent_act.triggered.connect(self.clear_recent_projects)
        file_menu.addAction(clear_recent_act)

        file_menu.addSeparator()

        exit_act = QAction("❌ Exit Application", self)
        exit_act.setShortcut(QKeySequence("Alt+F4"))
        exit_act.triggered.connect(self.close)
        file_menu.addAction(exit_act)

        # ---------------- View Menu ----------------
        view_menu = menu_bar.addMenu("&View")

        theme_menu = view_menu.addMenu("🎨 Theme Mode")

        self.dark_mode_act = QAction("🌙 Dark Mode", self)
        self.dark_mode_act.setCheckable(True)
        self.dark_mode_act.triggered.connect(lambda: self.apply_theme("dark"))
        theme_menu.addAction(self.dark_mode_act)

        self.light_mode_act = QAction("☀️ Light Mode", self)
        self.light_mode_act.setCheckable(True)
        self.light_mode_act.triggered.connect(lambda: self.apply_theme("light"))
        theme_menu.addAction(self.light_mode_act)

        view_menu.addSeparator()

        self.grid_act = QAction("🌐 Show Grid Lines", self)
        self.grid_act.setCheckable(True)
        self.grid_act.setChecked(self.grid_enabled)
        self.grid_act.setShortcut(QKeySequence("Ctrl+G"))
        self.grid_act.triggered.connect(self.toggle_grid)
        view_menu.addAction(self.grid_act)

        fit_view_act = QAction("🔍 Fit All Signals / Reset Zoom", self)
        fit_view_act.setShortcut(QKeySequence("Ctrl+R"))
        fit_view_act.triggered.connect(lambda: self.workspace.reset_zoom())
        view_menu.addAction(fit_view_act)

        export_act = QAction("📷 Export Plot View as Image...", self)
        export_act.setShortcut(QKeySequence("Ctrl+E"))
        export_act.triggered.connect(lambda: self.workspace.export_plot_image(self))
        view_menu.addAction(export_act)

        view_menu.addSeparator()

        self.fullscreen_act = QAction("⛶ Fullscreen Mode", self)
        self.fullscreen_act.setCheckable(True)
        self.fullscreen_act.setShortcut(QKeySequence("F11"))
        self.fullscreen_act.triggered.connect(self.toggle_fullscreen)
        view_menu.addAction(self.fullscreen_act)

        # ---------------- Help Menu ----------------
        help_menu = menu_bar.addMenu("&Help")
        about_act = QAction("ℹ️ About Automotive Signal Analyzer", self)
        about_act.setShortcut(QKeySequence("F1"))
        about_act.triggered.connect(self._show_about_dialog)
        help_menu.addAction(about_act)

    def _wire_ribbon_actions(self):
        if hasattr(self, "ribbon"):
            self.ribbon.toggle_theme_requested.connect(self.toggle_theme)
            self.ribbon.toggle_grid_requested.connect(self.toggle_grid)
            self.ribbon.reset_zoom_requested.connect(lambda: self.workspace.reset_zoom())
            self.ribbon.export_plot_requested.connect(lambda: self.workspace.export_plot_image(self))

    def apply_theme(self, theme_name: str):
        self.current_theme = theme_name
        self.settings.setValue("theme", theme_name)

        stylesheet_path = resource_path(f"GUI/ui/styles/{theme_name}_theme.qss")
        if stylesheet_path.exists():
            qss_content = stylesheet_path.read_text(encoding="utf-8")
            app_inst = QApplication.instance()
            if app_inst:
                app_inst.setStyleSheet(qss_content)

        if hasattr(self, "dark_mode_act"):
            self.dark_mode_act.setChecked(theme_name == "dark")
        if hasattr(self, "light_mode_act"):
            self.light_mode_act.setChecked(theme_name == "light")

        if hasattr(self, "workspace"):
            self.workspace.apply_theme(theme_name)

    def toggle_theme(self):
        new_theme = "light" if self.current_theme == "dark" else "dark"
        self.apply_theme(new_theme)
        mode_str = "Light Mode" if new_theme == "light" else "Dark Mode"
        if hasattr(self, "bottom_panel"):
            self.bottom_panel.set_message(f"Switched theme to {mode_str}")

    def toggle_grid(self):
        self.grid_enabled = not self.grid_enabled
        self.settings.setValue("grid_enabled", self.grid_enabled)
        if hasattr(self, "grid_act"):
            self.grid_act.setChecked(self.grid_enabled)
        if hasattr(self, "workspace"):
            self.workspace.set_grid_visible(self.grid_enabled)
        grid_status = "enabled" if self.grid_enabled else "disabled"
        if hasattr(self, "bottom_panel"):
            self.bottom_panel.set_message(f"Grid lines {grid_status}")

    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.showMaximized()
            if hasattr(self, "fullscreen_act"):
                self.fullscreen_act.setChecked(False)
        else:
            self.showFullScreen()
            if hasattr(self, "fullscreen_act"):
                self.fullscreen_act.setChecked(True)

    def clear_recent_projects(self):
        reply = QMessageBox.question(
            self,
            "Clear Recent Projects",
            "Are you sure you want to clear all recent projects history?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.project_manager.cache.clear_all_projects()
            self.refresh_recent_projects()
            if hasattr(self, "bottom_panel"):
                self.bottom_panel.set_message("Recent projects history cleared.")

    def _show_about_dialog(self):
        about_box = QMessageBox(self)
        about_box.setWindowTitle("About Automotive Signal Analyzer")
        about_box.setIcon(QMessageBox.Icon.Information)
        about_box.setText(
            "<h3>Automotive Signal Analyzer & Trace Decoder</h3>"
            "<p><b>Version:</b> 1.0.0 (KPIT Internship Project)</p>"
            "<p><b>Description:</b> Professional CAN & LIN signal visualization and diagnostic trace analysis tool.</p>"
            "<p><b>Supported Protocols & Formats:</b></p>"
            "<ul>"
            "  <li>Communication DBs: <code>.dbc</code>, <code>.ldf</code>, <code>.xlsx</code>, <code>.csv</code></li>"
            "  <li>Bus Traces: <code>.blf</code>, <code>.asc</code>, <code>.ttl</code></li>"
            "</ul>"
            "<p><b>Features & Capabilities:</b></p>"
            "<ul>"
            "  <li>Light & Dark Mode themes (Persists user settings)</li>"
            "  <li>Synchronized multi-signal waveform plots</li>"
            "  <li>Dual Cursor time-delta & point value inspectors</li>"
            "  <li>Plot grid toggling & high-resolution PNG snapshot export</li>"
            "  <li>Automatic project caching & recent projects management</li>"
            "</ul>"
            "<hr>"
            "<p style='color: #16A34A; font-weight: 600;'>Built with Python 3, PyQt6, and PyQtGraph for KPIT Technologies.</p>"
        )
        about_box.exec()

    def _build_welcome_page(self):
        """Clean minimal welcome page with loading actions and recent projects."""
        welcome_widget = QWidget()
        welcome_widget.setObjectName("appSurface")
        welcome_layout = QVBoxLayout(welcome_widget)
        welcome_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        welcome_layout.setSpacing(16)

        # KPIT Logo
        logo_lbl = QLabel()
        logo_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_path = resource_path("GUI/assets/kpit_logo.jpg")
        if logo_path.exists():
            logo_lbl.setPixmap(
                QPixmap(str(logo_path)).scaledToWidth(
                    120, Qt.TransformationMode.SmoothTransformation
                )
            )

        # Welcome Text Header
        title_lbl = QLabel("AUTOMOTIVE SIGNAL ANALYZER\nAND TRACE DECODING SOFTWARE")
        title_lbl.setObjectName("welcomeTitleLabel")
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Separator line with gradient fade
        separator = QFrame()
        separator.setFixedSize(320, 1)
        separator.setStyleSheet(
            "background: qlineargradient(x1:0, y1:0, x2:1, y2:0,"
            "stop:0 transparent, stop:0.3 #1E2A38,"
            "stop:0.5 #76D435, stop:0.7 #1E2A38,"
            "stop:1 transparent);"
        )

        # Quick Actions Header
        quick_actions_title = QLabel("QUICK ACTIONS")
        quick_actions_title.setObjectName("sectionTitle")
        quick_actions_title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Quick Start Action Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(14)
        btn_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        btn_load_can = QPushButton("  Load CAN Database")
        btn_load_can.setObjectName("actionButton")
        btn_load_can.setFixedSize(220, 48)
        btn_load_can.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_load_can.clicked.connect(
            lambda: self._exec_file_import_dialog(
                "CAN",
                "CAN Databases (*.dbc *.xlsx *.xls *.csv)"
            )
        )

        btn_load_lin = QPushButton("  Load LIN Database")
        btn_load_lin.setObjectName("secondaryButton")
        btn_load_lin.setFixedSize(220, 48)
        btn_load_lin.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_load_lin.clicked.connect(
            lambda: self._exec_file_import_dialog(
                "LIN",
                "LIN Description Files (*.ldf *.xlsx)"
            )
        )

        btn_skip = QPushButton("Open Workspace  →")
        btn_skip.setObjectName("ghostButton")
        btn_skip.setFixedSize(200, 48)
        btn_skip.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_skip.clicked.connect(self._show_main_workspace)

        btn_layout.addWidget(btn_load_can)
        btn_layout.addWidget(btn_load_lin)
        btn_layout.addWidget(btn_skip)

        # Status / Loading indicator
        self.welcome_status = QLabel("")
        self.welcome_status.setObjectName("welcomeStatusLabel")
        self.welcome_status.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # =============================================
        # Recent Projects Section
        # =============================================

        # Section separator
        projects_separator = QFrame()
        projects_separator.setFixedSize(500, 1)
        projects_separator.setStyleSheet(
            "background: qlineargradient(x1:0, y1:0, x2:1, y2:0,"
            "stop:0 transparent, stop:0.2 #1E2A38,"
            "stop:0.5 #1E2A38, stop:0.8 #1E2A38,"
            "stop:1 transparent);"
        )

        # Section header
        recent_title = QLabel("RECENT PROJECTS")
        recent_title.setObjectName("sectionTitle")
        recent_title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Scrollable container for recent project cards
        projects_scroll = QScrollArea()
        projects_scroll.setWidgetResizable(True)
        projects_scroll.setFrameShape(QFrame.Shape.NoFrame)
        projects_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        projects_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        projects_scroll.setStyleSheet("background: transparent;")
        projects_scroll.setFixedHeight(190)

        projects_container = QWidget()
        projects_container.setStyleSheet("background: transparent;")

        self.projects_layout = QHBoxLayout(projects_container)
        self.projects_layout.setContentsMargins(10, 5, 10, 5)
        self.projects_layout.setSpacing(14)
        self.projects_layout.setAlignment(Qt.AlignmentFlag.AlignLeft)

        projects_scroll.setWidget(projects_container)

        self.refresh_recent_projects()

        # Compile Layout
        welcome_layout.addStretch(2)
        welcome_layout.addWidget(logo_lbl, alignment=Qt.AlignmentFlag.AlignCenter)
        welcome_layout.addSpacing(16)
        welcome_layout.addWidget(title_lbl, alignment=Qt.AlignmentFlag.AlignCenter)
        welcome_layout.addSpacing(12)
        welcome_layout.addWidget(separator, alignment=Qt.AlignmentFlag.AlignCenter)
        welcome_layout.addSpacing(18)
        welcome_layout.addWidget(quick_actions_title, alignment=Qt.AlignmentFlag.AlignCenter)
        welcome_layout.addSpacing(10)
        welcome_layout.addLayout(btn_layout)
        welcome_layout.addSpacing(14)
        welcome_layout.addWidget(self.welcome_status, alignment=Qt.AlignmentFlag.AlignCenter)
        welcome_layout.addSpacing(24)
        welcome_layout.addWidget(projects_separator, alignment=Qt.AlignmentFlag.AlignCenter)
        welcome_layout.addSpacing(12)
        welcome_layout.addWidget(recent_title, alignment=Qt.AlignmentFlag.AlignCenter)
        welcome_layout.addSpacing(10)
        welcome_layout.addWidget(projects_scroll)
        welcome_layout.addStretch(3)

        self.central_stack.addWidget(welcome_widget)  # Index 1

    def refresh_recent_projects(self):
        # Clear existing layout
        while self.projects_layout.count():
            item = self.projects_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        recent_projects = self.project_manager.get_recent_projects()

        if not recent_projects:
            # Empty state
            empty_lbl = QLabel("No projects yet\nImport a database or trace file to start a new analysis project.")
            empty_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_lbl.setStyleSheet("color: #748399; font-size: 14px; margin: 20px;")
            self.projects_layout.addWidget(empty_lbl)
            return

        for project in recent_projects:
            card = QFrame()
            card.setObjectName("recentProjectCard")
            card.setFixedSize(240, 160)
            card.setCursor(Qt.CursorShape.PointingHandCursor)
            
            # Make clickable
            card.mousePressEvent = lambda e, pid=project["project_id"]: self.load_project(pid)

            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(14, 12, 14, 12)
            card_layout.setSpacing(4)

            icon_lbl = QLabel("📁")
            icon_lbl.setStyleSheet("font-size: 18pt; background: transparent;")

            name_lbl = QLabel(project.get("project_name", "Untitled"))
            name_lbl.setObjectName("recentProjectName")
            name_lbl.setWordWrap(True)

            # Date
            import time
            dt_str = time.strftime('%b %d, %Y', time.localtime(project.get("last_opened_date", 0)))
            date_lbl = QLabel(f"Last opened: {dt_str}")
            date_lbl.setObjectName("recentProjectMeta")
            
            db_info = project.get("database_info", {})
            trace_info = project.get("trace_info", {})
            
            db_name = db_info.get("original_name", "No database imported")
            db_lbl = QLabel(f"🗄 {db_name}")
            db_lbl.setObjectName("recentProjectMeta")
            
            trace_name = trace_info.get("original_name", "No trace imported")
            trace_lbl = QLabel(f"📡 {trace_name}")
            trace_lbl.setObjectName("recentProjectMeta")

            card_layout.addWidget(icon_lbl)
            card_layout.addWidget(name_lbl)
            card_layout.addWidget(date_lbl)
            card_layout.addWidget(db_lbl)
            card_layout.addWidget(trace_lbl)
            card_layout.addStretch()

            self.projects_layout.addWidget(card)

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
        page_layout.setSpacing(0)

        # Ribbon
        self.ribbon = WorkspaceRibbon()
        self.ribbon.load_dbc_requested.connect(
            lambda: self._exec_file_import_dialog("CAN", "DBC Database (*.dbc)")
        )
        self.ribbon.load_excel_requested.connect(
            lambda: self._exec_file_import_dialog("Auto", "Excel Files (*.xlsx *.xls)")
        )
        self.ribbon.load_blf_requested.connect(
            lambda: self._exec_file_import_dialog("CAN/LIN", "BLF Trace (*.blf)")
        )
        self.ribbon.load_ttl_requested.connect(
            lambda: self._exec_file_import_dialog("CAN/LIN", "TTL Trace (*.ttl)")
        )
        
        page_layout.addWidget(self.ribbon)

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

        # Wire the Active Signals section in LeftPanel to the WorkspacePanel
        self.left_panel.connect_workspace(self.workspace)

        self.right_panel = RightPanel()

        self.bottom_panel = BottomPanel()

        # Splitter
        self.left_panel.setMinimumWidth(260)
        self.right_panel.setMinimumWidth(280)
        self.workspace.setMinimumWidth(400)

        main_splitter = QSplitter(
            Qt.Orientation.Horizontal
        )

        main_splitter.setObjectName(
            "mainSplitter"
        )
        main_splitter.setChildrenCollapsible(False)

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
                280,
                950,
                320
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


    # --- Page Flipping View Control Operations ---
    def _show_welcome_page(self):
        # Show Loading Page initially
        self.central_stack.setCurrentIndex(1)

    def _show_main_workspace(self):
        self.central_stack.setCurrentIndex(2)

    def finish_loading(self):
        self.loading_page.complete_progress()
        self.central_stack.setCurrentIndex(1)
    def _exec_file_import_dialog(self, protocol_type, file_filter):
        if protocol_type == "Auto":
            msg = QMessageBox(self)
            msg.setWindowTitle("Select Protocol")
            msg.setText("Please select the database protocol for this import:")
            can_btn = msg.addButton("CAN Database", QMessageBox.ButtonRole.AcceptRole)
            lin_btn = msg.addButton("LIN Database", QMessageBox.ButtonRole.AcceptRole)
            msg.exec()
            if msg.clickedButton() == lin_btn:
                protocol_type = "LIN"
            else:
                protocol_type = "CAN"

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

            # Cache it
            try:
                self.project_manager.import_resource(path, "trace", extension)
                self.refresh_recent_projects()
            except Exception as e:
                print(f"Project Manager error (trace): {e}")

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
        self.welcome_status.setText(f"⏳ Loading database...")
        QApplication.processEvents()

        importer = DataImporter()

        try:
            if protocol_type == "CAN":
                imported_data = importer.import_database(can_file=path, protocol="CAN")
            elif protocol_type == "LIN":
                imported_data = importer.import_database(lin_file=path, protocol="LIN")
            else:
                imported_data = importer.import_database(file_path=path, protocol=protocol_type)
        except Exception as e:
            self.welcome_status.setText("❌ Import failed — see dialog")
            QMessageBox.critical(
                self,
                "Database Import Error",
                str(e)
            )
            return

        raw_data = imported_data["CAN"] or imported_data["LIN"]
        if not raw_data:
            return

        actual_protocol = raw_data.get("protocol", "CAN")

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
        
        # Cache it
        try:
            self.project_manager.import_resource(path, "database", actual_protocol)
            self.refresh_recent_projects()
        except Exception as e:
            print(f"Project Manager error (db): {e}")
            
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
            f"{actual_protocol} database imported successfully. "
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

    def load_project(self, project_id):
        project = self.project_manager.open_project(project_id)
        if not project:
            return
            
        self.welcome_status.setText(f"⏳ Loading project '{project.get('project_name', '')}'...")
        QApplication.processEvents()
        
        self.database = CommunicationDatabase()
        self.trace_database = None
        self.decoded_database = None
        
        db_info = project.get("database_info", {})
        trace_info = project.get("trace_info", {})
        
        # 1. Load Database if exists
        db_path = db_info.get("cached_path")
        if db_path and Path(db_path).exists():
            importer = DataImporter()
            try:
                proto = db_info.get("protocol", "CAN")
                if proto == "CAN":
                    imported_data = importer.import_database(can_file=db_path, protocol="CAN")
                elif proto == "LIN":
                    imported_data = importer.import_database(lin_file=db_path, protocol="LIN")
                else:
                    imported_data = importer.import_database(file_path=db_path, protocol=proto)
                    
                raw_data = imported_data["CAN"] or imported_data["LIN"]
                validator = ImporterValidator()
                validated = validator.validate(raw_data)
                if validated.get("type") != "error":
                    builder = DatabaseBuilder()
                    self.database = builder.build_database(validated)
            except Exception as e:
                print(f"Failed to load cached DB: {e}")
                
        # 2. Load Trace if exists
        trace_path = trace_info.get("cached_path")
        if trace_path and Path(trace_path).exists():
            trace_importer = TraceImporter()
            try:
                self.trace_database = trace_importer.import_trace(trace_path)
            except Exception as e:
                print(f"Failed to load cached trace: {e}")
                
        self._decode_if_ready()
        
        self.left_panel.load_database(self.database, self.decoded_database)
        
        total_frames = (
            len(self.database.can_frames) +
            len(self.database.lin_frames)
        )
        self.bottom_panel.set_message(f"Project '{project.get('project_name')}' loaded successfully. {total_frames} frames loaded.")
        self.refresh_recent_projects()
        self.welcome_status.setText("")
        self._show_main_workspace()
def _load_stylesheet(app):
    stylesheet_path = resource_path("GUI/ui/styles/dark_theme.qss")
    if stylesheet_path.exists():
        app.setStyleSheet(stylesheet_path.read_text(encoding="utf-8"))


def run_app():
    qt_app = QApplication(sys.argv)
    qt_app.setStyle("Fusion")

    _load_stylesheet(qt_app)

    database = CommunicationDatabase()
    window = SignalAnalyzerWindow(database)
    window.showMaximized()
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
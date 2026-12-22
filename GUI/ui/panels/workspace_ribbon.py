from pathlib import Path
from resource_utils import resource_path

from PyQt6.QtCore import (
    Qt,
    QPropertyAnimation,
    QEasingCurve,
    pyqtSignal
)

from PyQt6.QtGui import QPixmap

from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QTabWidget,
    QWidget,
    QPushButton
)


class WorkspaceRibbon(QFrame):

    # =========================
    # Signals
    # =========================

    load_dbc_requested = pyqtSignal()
    load_excel_requested = pyqtSignal()
    load_blf_requested = pyqtSignal()
    load_ttl_requested = pyqtSignal()
    toggle_theme_requested = pyqtSignal()
    toggle_grid_requested = pyqtSignal()
    reset_zoom_requested = pyqtSignal()
    export_plot_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setObjectName("workspaceRibbon")

        # =========================
        # Heights
        # =========================

        self.collapsed_height = 40
        self.expanded_height = 130

        self.is_expanded = False
        self.active_tab = -1

        # Start collapsed
        self.setMinimumHeight(self.collapsed_height)
        self.setMaximumHeight(self.collapsed_height)

        self._setup_ui()

        # =========================
        # Height Animation
        # =========================

        self.height_animation = QPropertyAnimation(
            self,
            b"maximumHeight",
            self
        )

        self.height_animation.setDuration(180)

        self.height_animation.setEasingCurve(
            QEasingCurve.Type.InOutQuad
        )

        self.height_animation.finished.connect(
            self._on_animation_finished
        )

    # =========================
    # Setup UI
    # =========================

    def _setup_ui(self):

        main_layout = QHBoxLayout(self)

        main_layout.setContentsMargins(
            10,
            0,
            10,
            0
        )

        main_layout.setSpacing(15)

        # =========================
        # Logo
        # =========================

        self.logo_label = QLabel()

        logo_path = resource_path("GUI/assets/kpit_logo.jpg")

        if logo_path.exists():

            pixmap = QPixmap(
                str(logo_path)
            ).scaled(
                90,
                45,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )

            self.logo_label.setPixmap(
                pixmap
            )

        self.logo_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        main_layout.addWidget(
            self.logo_label
        )

        # =========================
        # Tabs
        # =========================

        self.tab_widget = QTabWidget()

        self.tab_widget.setObjectName(
            "ribbonTabs"
        )

        self.tab_widget.setTabPosition(
            QTabWidget.TabPosition.North
        )

        # Create pages
        self.db_tab = self._create_databases_tab()
        self.traces_tab = self._create_traces_tab()
        self.view_tab = self._create_view_tab()

        self.tab_widget.addTab(
            self.db_tab,
            "Databases"
        )

        self.tab_widget.addTab(
            self.traces_tab,
            "Traces"
        )

        self.tab_widget.addTab(
            self.view_tab,
            "View & Options"
        )

        # Connect tab click
        self.tab_widget.tabBarClicked.connect(
            self._handle_tab_click
        )

        main_layout.addWidget(
            self.tab_widget,
            1
        )

    # =========================
    # Database Tab
    # =========================

    def _create_databases_tab(self):

        widget = QWidget()

        layout = QHBoxLayout(widget)

        layout.setContentsMargins(
            20,
            10,
            20,
            10
        )

        layout.setSpacing(15)

        layout.setAlignment(
            Qt.AlignmentFlag.AlignLeft
        )

        dbc_btn = QPushButton(
            "Import DBC File"
        )

        dbc_btn.setObjectName(
            "ribbonButton"
        )

        dbc_btn.setMinimumSize(
            150,
            45
        )

        dbc_btn.clicked.connect(
            self.load_dbc_requested.emit
        )

        excel_btn = QPushButton(
            "Import Excel File"
        )

        excel_btn.setObjectName(
            "ribbonButton"
        )

        excel_btn.setMinimumSize(
            150,
            45
        )

        excel_btn.clicked.connect(
            self.load_excel_requested.emit
        )

        layout.addWidget(
            dbc_btn
        )

        layout.addWidget(
            excel_btn
        )

        return widget

    # =========================
    # Traces Tab
    # =========================

    def _create_traces_tab(self):

        widget = QWidget()

        layout = QHBoxLayout(widget)

        layout.setContentsMargins(
            20,
            10,
            20,
            10
        )

        layout.setSpacing(15)

        layout.setAlignment(
            Qt.AlignmentFlag.AlignLeft
        )

        blf_btn = QPushButton(
            "Import BLF File"
        )

        blf_btn.setObjectName(
            "ribbonButton"
        )

        blf_btn.setMinimumSize(
            150,
            45
        )

        blf_btn.clicked.connect(
            self.load_blf_requested.emit
        )

        ttl_btn = QPushButton(
            "Import TTL File"
        )

        ttl_btn.setObjectName(
            "ribbonButton"
        )

        ttl_btn.setMinimumSize(
            150,
            45
        )

        ttl_btn.clicked.connect(
            self.load_ttl_requested.emit
        )

        layout.addWidget(
            blf_btn
        )

        layout.addWidget(
            ttl_btn
        )

        return widget

    # =========================
    # View & Options Tab
    # =========================

    def _create_view_tab(self):

        widget = QWidget()

        layout = QHBoxLayout(widget)

        layout.setContentsMargins(
            20,
            10,
            20,
            10
        )

        layout.setSpacing(15)

        layout.setAlignment(
            Qt.AlignmentFlag.AlignLeft
        )

        theme_btn = QPushButton("🌙 / ☀️ Toggle Theme")
        theme_btn.setObjectName("ribbonButton")
        theme_btn.setMinimumSize(150, 45)
        theme_btn.setToolTip("Switch between Light Mode and Dark Mode (Ctrl+T)")
        theme_btn.clicked.connect(self.toggle_theme_requested.emit)

        grid_btn = QPushButton("🌐 Toggle Grid")
        grid_btn.setObjectName("ribbonButton")
        grid_btn.setMinimumSize(140, 45)
        grid_btn.setToolTip("Show/Hide plot grid lines (Ctrl+G)")
        grid_btn.clicked.connect(self.toggle_grid_requested.emit)

        zoom_btn = QPushButton("🔍 Fit All Signals")
        zoom_btn.setObjectName("ribbonButton")
        zoom_btn.setMinimumSize(140, 45)
        zoom_btn.setToolTip("Fit zoom to all plotted signal data (Ctrl+R)")
        zoom_btn.clicked.connect(self.reset_zoom_requested.emit)

        export_btn = QPushButton("📷 Export Plot Image")
        export_btn.setObjectName("ribbonButton")
        export_btn.setMinimumSize(150, 45)
        export_btn.setToolTip("Export current plot view as PNG image (Ctrl+E)")
        export_btn.clicked.connect(self.export_plot_requested.emit)

        layout.addWidget(theme_btn)
        layout.addWidget(grid_btn)
        layout.addWidget(zoom_btn)
        layout.addWidget(export_btn)

        return widget

    # =========================
    # Handle Tab Click
    # =========================

    def _handle_tab_click(self, index):

        # -------------------------
        # Ribbon is collapsed
        # -------------------------

        if not self.is_expanded:

            self.is_expanded = True

            self.active_tab = index

            self.tab_widget.setCurrentIndex(
                index
            )

            self._animate_height(
                self.expanded_height
            )

        # -------------------------
        # Switch tab while expanded
        # -------------------------

        elif index != self.active_tab:

            self.active_tab = index

            self.tab_widget.setCurrentIndex(
                index
            )

        # -------------------------
        # Click same tab -> collapse
        # -------------------------

        else:

            self.is_expanded = False

            self.active_tab = -1

            self._animate_height(
                self.collapsed_height
            )

    # =========================
    # Animate Height
    # =========================

    def _animate_height(self, target_height):

        self.height_animation.stop()

        current_height = self.maximumHeight()

        # Allow the widget to animate
        self.setMinimumHeight(
            self.collapsed_height
        )

        self.height_animation.setStartValue(
            current_height
        )

        self.height_animation.setEndValue(
            target_height
        )

        self.height_animation.start()

    # =========================
    # Animation Finished
    # =========================

    def _on_animation_finished(self):

        if self.is_expanded:

            self.setMinimumHeight(
                self.expanded_height
            )

            self.setMaximumHeight(
                self.expanded_height
            )

        else:

            self.setMinimumHeight(
                self.collapsed_height
            )

            self.setMaximumHeight(
                self.collapsed_height
            )
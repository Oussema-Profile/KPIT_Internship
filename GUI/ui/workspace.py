import numpy as np
import pyqtgraph as pg
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget


class WorkspacePanel(QWidget):
    cursor_delta_changed = pyqtSignal(float, float, float)

    def __init__(self):
        super().__init__()
        self.setObjectName("workspacePanel")

        title = QLabel("Synchronized Signal Workspace")
        title.setObjectName("panelTitle")
        subtitle = QLabel("Linked time-axis views with draggable cursor measurements")
        subtitle.setObjectName("panelSubtitle")

        header = QFrame()
        header.setObjectName("workspaceHeader")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(12, 10, 12, 10)
        header_layout.addWidget(title)
        header_layout.addStretch(1)
        header_layout.addWidget(subtitle)

        # Global config options set before layout instantiations to satisfy PyQt6/Python 3.14 rules
        pg.setConfigOptions(antialias=True, background="#121821", foreground="#d8dee9")
        self.plot_widget = pg.GraphicsLayoutWidget()
        self.plot_widget.setObjectName("plotWidget")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)
        layout.addWidget(header)
        layout.addWidget(self.plot_widget, 1)

        self.charts = {}
        self.curves = {}
        self._setup_multi_channel_slots()

    def _setup_multi_channel_slots(self):
        channels = [
            ("VehicleSpeed", "Vehicle Speed"),
            ("EngineSpeed", "Engine Speed"),
            ("BrakePressure", "Brake Pressure"),
        ]

        for idx, (key, label) in enumerate(channels):
            plot = self.plot_widget.addPlot(title=label)
            plot.showGrid(x=True, y=True, alpha=0.25)
            plot.setMenuEnabled(True)
            plot.setLabel("bottom", "Time", units="s")
            plot.setLabel("left", label)
            plot.getAxis("left").setPen(pg.mkPen("#536072"))
            plot.getAxis("bottom").setPen(pg.mkPen("#536072"))
            plot.getAxis("left").setTextPen(pg.mkPen("#b9c2d0"))
            plot.getAxis("bottom").setTextPen(pg.mkPen("#b9c2d0"))

            self.curves[key] = plot.plot(pen=pg.mkPen(color="#4cc9f0", width=2.0))
            self.charts[key] = plot
            if idx < len(channels) - 1:
                self.plot_widget.nextRow()

        # Hard link timeline axes together so scrolling zooms/pans all telemetry simultaneously
        self.charts["EngineSpeed"].setXLink(self.charts["VehicleSpeed"])
        self.charts["BrakePressure"].setXLink(self.charts["VehicleSpeed"])

        # Migrated line style to PyQt6 Qt.PenStyle.DashLine structure
        self.cursor1 = pg.InfiniteLine(angle=90, movable=True, pen=pg.mkPen("#ff5c7a", width=1.5, style=Qt.PenStyle.DashLine))
        self.cursor2 = pg.InfiniteLine(angle=90, movable=True, pen=pg.mkPen("#8bd450", width=1.5, style=Qt.PenStyle.DashLine))

        self.charts["VehicleSpeed"].addItem(self.cursor1)
        self.charts["VehicleSpeed"].addItem(self.cursor2)
        self.cursor1.setPos(2.0)
        self.cursor2.setPos(6.0)

        self.cursor1.sigDragged.connect(self._recalculate_time_deltas)
        self.cursor2.sigDragged.connect(self._recalculate_time_deltas)

    def update_plot_stream(self, name: str, time_data: list, val_data: list, signal_label=None, auto_scale=True):
        """Streams multi-channel lists or arrays out directly to target sub-plots."""
        if name in self.curves:
            self.curves[name].setData(time_data, val_data)
            if signal_label:
                self.charts[name].setTitle(f"{name} - {signal_label}")
            if auto_scale:
                self.charts[name].enableAutoRange(axis="y", enable=True)

    def center_signal_view(self, name: str, time_target: float, window_range=10.0):
        """Forces the viewing scope window container box to jump to an explicit stamp context."""
        if name in self.charts:
            self.charts[name].setXRange(time_target - (window_range / 2), time_target + (window_range / 2))

    def _recalculate_time_deltas(self):
        """Calculates cursor bounds and broadcasts coordinates to the main layout pipeline."""
        p1 = self.cursor1.getXPos()
        p2 = self.cursor2.getXPos()
        self.cursor_delta_changed.emit(p1, p2, abs(p2 - p1))
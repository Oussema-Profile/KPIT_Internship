"""
WorkspacePanel — Professional Automotive Signal Analysis Workspace
KPIT Internship Project

Layout:
    Toolbar
      ↓
    Synchronized Signal Plots
      ↓
    Cursor Measurement Panel
      ↓
    Selected Point Inspector
"""

import pyqtgraph as pg

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
    QPushButton,
    QDoubleSpinBox,
    QComboBox,
    QSplitter,
    QSizePolicy,
)


# ==============================================================
# Color Palettes
# ==============================================================

_SIGNAL_COLORS = [
    "#3ECFCF",  # Cyan
    "#76D435",  # KPIT Green
    "#FFB800",  # Amber
    "#FF4D6A",  # Crimson
    "#A78BFA",  # Purple
    "#F472B6",  # Pink
    "#38BDF8",  # Sky Blue
    "#FACC15",  # Yellow
]

_EVENT_COLORS = {
    "CAN Frames":    "#3ECFCF",
    "LIN Frames":    "#A78BFA",
    "Errors":        "#FF4D6A",
    "Signal Changes": "#FFB800",
}

# Show scatter symbols only for small datasets to avoid rendering bottlenecks
_SYMBOL_THRESHOLD = 500


# ==============================================================
# WorkspacePanel
# ==============================================================

class WorkspacePanel(QWidget):
    """
    Synchronized multi-signal workspace panel for automotive CAN/LIN trace analysis.

    Signals (public API — unchanged from original):
        cursor_delta_changed(float, float, float):
            Emitted when Cursor A or B is moved.
            Args: (cursor_a_time, cursor_b_time, |delta|)

        point_selected(object):
            Emitted when the user clicks a data point on any signal plot.
            Arg: DecodedSignalPoint instance
    """

    cursor_delta_changed = pyqtSignal(float, float, float)
    point_selected = pyqtSignal(object)

    # Emitted when a new signal plot is created: (signal_name, hex_color)
    signal_plot_added = pyqtSignal(str, str)

    # Emitted when a signal plot is removed: (signal_name,)
    signal_plot_removed = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.setObjectName("workspacePanel")

        # --------------------------------------------------
        # Internal data storage
        # --------------------------------------------------

        # signal_name -> PlotItem
        self.charts: dict = {}

        # signal_name -> PlotDataItem (the curve)
        self.curves: dict = {}

        # signal_name -> list[DecodedSignalPoint]
        self.plot_data: dict = {}

        # signal_name -> hex color string
        self.signal_colors: dict = {}

        # Ordered list of added signal names
        self._signal_order: list = []

        # Color counter
        self._color_index: int = 0

        # --------------------------------------------------
        # Cursor state (keyed by signal_name)
        # --------------------------------------------------

        self._cursor1_lines: dict = {}   # signal_name -> Cursor A InfiniteLine
        self._cursor2_lines: dict = {}   # signal_name -> Cursor B InfiniteLine

        self._cursor_pos1: float = 2.0
        self._cursor_pos2: float = 6.0

        # Flag to prevent recursive updates during synchronization
        self._syncing_cursor: bool = False

        # --------------------------------------------------
        # Point highlight
        # --------------------------------------------------

        self._highlight_scatter = None   # pg.ScatterPlotItem
        self._highlight_plot = None      # PlotItem that owns it

        # --------------------------------------------------
        # Event markers
        # --------------------------------------------------

        # Raw event log: list of (timestamp, event_type)
        self.communication_events: list = []

        # Rendered markers: list of dicts
        #   { "timestamp": float, "event_type": str, "lines_by_signal": {signal_name: InfiniteLine} }
        self._event_marker_items: list = []

        # --------------------------------------------------
        # Theme & Grid state
        # --------------------------------------------------
        self._current_theme: str = "dark"
        self._grid_enabled: bool = True

        # --------------------------------------------------
        # pyqtgraph global config
        # --------------------------------------------------

        pg.setConfigOptions(
            antialias=True,
            background="#111820",
            foreground="#C8D1DC",
        )

        # --------------------------------------------------
        # Build UI
        # --------------------------------------------------

        self._build_ui()

    # ==========================================================
    # UI Construction
    # ==========================================================

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(6)

        # 1. Toolbar
        root.addWidget(self._build_toolbar())

        # 2. Main area: Signal Explorer | Plot Canvas
        root.addWidget(self._build_main_area(), stretch=1)

        # 3. Cursor measurement panel
        root.addWidget(self._build_cursor_panel())

        # 4. Selected point inspector
        root.addWidget(self._build_inspector_panel())

    # ----------------------------------------------------------
    # Toolbar
    # ----------------------------------------------------------

    def _build_toolbar(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("workspaceHeader")

        layout = QHBoxLayout(bar)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(8)

        # ---- Zoom label ----
        layout.addWidget(self._make_label("Zoom:"))

        self.zoom_start = QDoubleSpinBox()
        self.zoom_start.setRange(0, 999_999)
        self.zoom_start.setSuffix(" s")
        self.zoom_start.setFixedWidth(90)
        self.zoom_start.setToolTip("Zoom start time")

        self.zoom_end = QDoubleSpinBox()
        self.zoom_end.setRange(0, 999_999)
        self.zoom_end.setSuffix(" s")
        self.zoom_end.setFixedWidth(90)
        self.zoom_end.setToolTip("Zoom end time")

        self._make_btn = lambda text, tip, w=70: self._toolbar_btn(text, tip, w)

        apply_btn = self._make_btn("Apply",   "Apply custom zoom range",         60)
        fit_btn   = self._make_btn("Fit",     "Zoom to fit all data",            48)
        curs_btn  = self._make_btn("Cursors", "Zoom to Cursor A → Cursor B",     72)
        reset_btn = self._make_btn("Reset",   "Reset to full data range",        55)

        apply_btn.clicked.connect(self.zoom_interval)
        fit_btn.clicked.connect(self.zoom_to_fit)
        curs_btn.clicked.connect(self.zoom_to_cursors)
        reset_btn.clicked.connect(self.zoom_to_fit)

        for w in (self.zoom_start, self.zoom_end, apply_btn,
                  fit_btn, curs_btn, reset_btn):
            layout.addWidget(w)

        layout.addWidget(self._vline())

        # ---- Pan ----
        layout.addWidget(self._make_label("Pan:"))

        pan_l = self._toolbar_btn("◀", "Pan left",  34)
        pan_r = self._toolbar_btn("▶", "Pan right", 34)
        pan_l.clicked.connect(lambda: self.pan("left"))
        pan_r.clicked.connect(lambda: self.pan("right"))

        layout.addWidget(pan_l)
        layout.addWidget(pan_r)

        layout.addWidget(self._vline())

        # ---- Event filter ----
        layout.addWidget(self._make_label("Events:"))

        self.event_filter = QComboBox()
        self.event_filter.addItems([
            "All Events", "CAN Frames", "LIN Frames", "Errors", "Signal Changes",
        ])
        self.event_filter.setFixedWidth(130)
        self.event_filter.setToolTip("Filter communication event markers")
        self.event_filter.currentTextChanged.connect(self.filter_events)

        layout.addWidget(self.event_filter)

        layout.addWidget(self._vline())

        # ---- Quick Options ----
        self.grid_btn = self._toolbar_btn("🌐 Grid", "Toggle plot grid lines", 75)
        self.grid_btn.setCheckable(True)
        self.grid_btn.setChecked(True)
        self.grid_btn.clicked.connect(lambda checked: self.set_grid_visible(checked))

        self.export_btn = self._toolbar_btn("📷 Export", "Export plot view as image", 85)
        self.export_btn.clicked.connect(lambda: self.export_plot_image())

        layout.addWidget(self.grid_btn)
        layout.addWidget(self.export_btn)

        layout.addStretch(1)

        return bar

    # ----------------------------------------------------------
    # Main area: Explorer + Plots
    # ----------------------------------------------------------

    def _build_main_area(self) -> QSplitter:
        self._main_splitter = QSplitter(Qt.Orientation.Horizontal)
        self._main_splitter.setObjectName("mainSplitter")
        self._main_splitter.setChildrenCollapsible(True)
        self._main_splitter.setHandleWidth(4)

        # Plot canvas (full width — no internal explorer sidebar)
        self.plot_widget = pg.GraphicsLayoutWidget()
        self.plot_widget.setObjectName("plotWidget")
        self.plot_widget.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )
        self._main_splitter.addWidget(self.plot_widget)

        self._main_splitter.setStretchFactor(0, 1)

        return self._main_splitter

    # ----------------------------------------------------------
    # Cursor Measurement Panel
    # ----------------------------------------------------------

    def _build_cursor_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("metricCard")

        layout = QHBoxLayout(panel)
        layout.setContentsMargins(12, 6, 12, 6)
        layout.setSpacing(14)

        # Cursor A
        layout.addWidget(self._make_label("Cursor A:"))
        self._lbl_cursor_a = QLabel("—")
        self._lbl_cursor_a.setStyleSheet(
            "color:#FF4D6A; font-weight:700; font-size:10pt;"
        )
        layout.addWidget(self._lbl_cursor_a)

        layout.addWidget(self._vline())

        # Cursor B
        layout.addWidget(self._make_label("Cursor B:"))
        self._lbl_cursor_b = QLabel("—")
        self._lbl_cursor_b.setStyleSheet(
            "color:#76D435; font-weight:700; font-size:10pt;"
        )
        layout.addWidget(self._lbl_cursor_b)

        layout.addWidget(self._vline())

        # Delta
        layout.addWidget(self._make_label("Δt:"))
        self._lbl_delta = QLabel("—")
        self._lbl_delta.setStyleSheet(
            "color:#3ECFCF; font-weight:700; font-size:10pt;"
        )
        layout.addWidget(self._lbl_delta)

        layout.addStretch(1)

        # Signal values at cursor positions (first visible signal)
        self._lbl_val_a = QLabel("")
        self._lbl_val_a.setObjectName("panelSubtitle")

        self._lbl_val_b = QLabel("")
        self._lbl_val_b.setObjectName("panelSubtitle")

        layout.addWidget(self._lbl_val_a)
        layout.addWidget(self._vline())
        layout.addWidget(self._lbl_val_b)

        return panel

    # ----------------------------------------------------------
    # Selected Point Inspector
    # ----------------------------------------------------------

    def _build_inspector_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("metricCard")

        layout = QHBoxLayout(panel)
        layout.setContentsMargins(12, 6, 12, 6)
        layout.setSpacing(12)

        layout.addWidget(self._make_label("Selected Point:"))
        layout.addWidget(self._vline())

        # Field definitions: (display label, attribute name to store on self)
        _fields = [
            ("Signal",   "_insp_signal"),
            ("Time",     "_insp_time"),
            ("Value",    "_insp_value"),
            ("Raw",      "_insp_raw"),
            ("Frame ID", "_insp_frame_id"),
        ]

        for i, (field_label, attr) in enumerate(_fields):
            layout.addWidget(self._make_label(f"{field_label}:"))
            val_lbl = QLabel("—")
            val_lbl.setObjectName("inspectorValue")
            val_lbl.setStyleSheet("font-weight:600;")
            setattr(self, attr, val_lbl)
            layout.addWidget(val_lbl)
            if i < len(_fields) - 1:
                layout.addWidget(self._vline())

        layout.addStretch(1)

        return panel

    # ==========================================================
    # Plot Management
    # ==========================================================

    def add_signal_plot(self, signal_name: str, unit: str = ""):
        """
        Create a new synchronised signal plot for *signal_name*.
        No-ops if the plot already exists.
        """
        if signal_name in self.charts:
            return

        color = self._next_color()
        self.signal_colors[signal_name] = color

        # Each signal occupies a new row in the GraphicsLayoutWidget
        if self.charts:
            self.plot_widget.nextRow()

        plot: pg.PlotItem = self.plot_widget.addPlot()

        # ---- Visual styling ----
        is_dark = (self._current_theme == "dark")
        alpha = 0.18 if is_dark else 0.25
        plot.showGrid(x=self._grid_enabled, y=self._grid_enabled, alpha=alpha)

        text_pen_color = "#7B8CA2" if is_dark else "#475569"
        axis_pen_color = "#1E2A38" if is_dark else "#CBD5E1"

        for axis_name in ("bottom", "left"):
            ax = plot.getAxis(axis_name)
            ax.setTextPen(pg.mkPen(text_pen_color))
            ax.setPen(pg.mkPen(axis_pen_color))
            ax.setStyle(tickLength=-6)

        plot.setLabel("bottom", "Time", units="s")

        if unit:
            plot.setLabel("left", unit)
        else:
            plot.setLabel("left", "")

        # Title: signal name in signal color + unit badge
        sub_color = "#4E5D72" if is_dark else "#64748B"
        unit_badge = (
            f"<span style='color:{sub_color}; font-size:8pt;'>&nbsp;[{unit}]</span>"
            if unit else ""
        )
        plot.setTitle(
            f"<span style='color:{color}; font-weight:600;'>{signal_name}</span>{unit_badge}",
            size="9pt",
        )

        # ---- Curve ----
        curve: pg.PlotDataItem = plot.plot(
            pen=pg.mkPen(color, width=2),
        )
        curve.setDownsampling(auto=True, method="peak")
        curve.setClipToView(True)

        # ---- Register ----
        self.charts[signal_name]  = plot
        self.curves[signal_name]  = curve
        self._signal_order.append(signal_name)

        # ---- Synchronize X axis to master ----
        self._link_x_axes()

        # ---- Add cursors to this new plot ----
        self._attach_cursors_to_plot(signal_name, plot)

        # ---- Replay existing event markers onto this plot ----
        self._replay_events_on_plot(signal_name, plot)

        # ---- Notify LeftPanel that a signal has been added ----
        self.signal_plot_added.emit(signal_name, color)

    # ----------------------------------------------------------
    # Plot Signal
    # ----------------------------------------------------------

    def plot_signal(self, signal_series):
        """
        Plot a SignalSeries on its dedicated subplot.
        Creates the plot if it does not yet exist.

        Args:
            signal_series: SignalSeries with .signal_name, .unit, .samples
        """
        self.add_signal_plot(signal_series.signal_name, signal_series.unit)

        samples = signal_series.samples
        n = len(samples)

        x = [s.timestamp for s in samples]
        y = []
        for s in samples:
            pv = s.physical_value
            try:
                y.append(float(pv))
            except (TypeError, ValueError):
                y.append(0.0)

        curve = self.curves[signal_series.signal_name]
        color = self.signal_colors[signal_series.signal_name]

        # Only render scatter symbols for small datasets
        use_symbols = n <= _SYMBOL_THRESHOLD

        curve.setData(
            x, y,
            symbol       = "o"  if use_symbols else None,
            symbolSize   = 5    if use_symbols else 0,
            symbolBrush  = pg.mkBrush(color),
            symbolPen    = pg.mkPen(None),
        )

        # Store decoded samples for point retrieval
        self.plot_data[signal_series.signal_name] = samples
        self.plot_data[curve] = samples

        # Connect point-click callback (guard against duplicates)
        try:
            curve.sigPointsClicked.disconnect(self._point_clicked)
        except (TypeError, RuntimeError):
            pass
        curve.sigPointsClicked.connect(self._point_clicked)

        # Refresh graph view bounds to fit all signal data
        self.zoom_to_fit()

        # Refresh cursor delta display
        self._recalculate_time_deltas()

    # ----------------------------------------------------------
    # Theme & Display Customization Options
    # ----------------------------------------------------------

    def apply_theme(self, theme_name: str):
        """
        Dynamically update pyqtgraph plot styling to match application theme (light or dark).
        """
        self._current_theme = theme_name
        is_dark = (theme_name == "dark")

        bg_color = "#111820" if is_dark else "#FFFFFF"
        fg_color = "#C8D1DC" if is_dark else "#1E293B"
        text_pen_color = "#7B8CA2" if is_dark else "#475569"
        axis_pen_color = "#1E2A38" if is_dark else "#CBD5E1"
        alpha = 0.18 if is_dark else 0.25

        pg.setConfigOptions(
            background=bg_color,
            foreground=fg_color,
        )

        if hasattr(self, "plot_widget"):
            self.plot_widget.setBackground(bg_color)

        for plot in self.charts.values():
            plot.showGrid(x=self._grid_enabled, y=self._grid_enabled, alpha=alpha)
            for axis_name in ("bottom", "left"):
                ax = plot.getAxis(axis_name)
                ax.setTextPen(pg.mkPen(text_pen_color))
                ax.setPen(pg.mkPen(axis_pen_color))

    def set_grid_visible(self, visible: bool):
        """
        Toggle grid lines on/off across all signal charts.
        """
        self._grid_enabled = visible
        if hasattr(self, "grid_btn") and self.grid_btn.isChecked() != visible:
            self.grid_btn.setChecked(visible)

        alpha = 0.18 if self._current_theme == "dark" else 0.25
        for plot in self.charts.values():
            plot.showGrid(x=visible, y=visible, alpha=alpha)

    def reset_zoom(self):
        """
        Reset view zoom on all signal plots to fit entire dataset range.
        """
        self.zoom_to_fit()

    def export_plot_image(self, parent_window=None):
        """
        Export current signal plot canvas to an image file (PNG / JPEG).
        """
        from PyQt6.QtWidgets import QFileDialog, QMessageBox

        if not self.charts:
            QMessageBox.information(
                parent_window or self,
                "Export Plot Image",
                "No active signal plots to export. Load a database and trace first."
            )
            return

        file_path, _ = QFileDialog.getSaveFileName(
            parent_window or self,
            "Export Signal Plot View",
            "signal_plot_view.png",
            "PNG Image (*.png);;JPEG Image (*.jpg *.jpeg)"
        )
        if not file_path:
            return

        pixmap = self.plot_widget.grab()
        if pixmap.save(file_path):
            QMessageBox.information(
                parent_window or self,
                "Export Successful",
                f"Plot image saved successfully to:\n{file_path}"
            )
        else:
            QMessageBox.critical(
                parent_window or self,
                "Export Failed",
                "Failed to save the image file."
            )

    # ----------------------------------------------------------
    # Signal Visibility & Removal
    # ----------------------------------------------------------

    def set_signal_visible(self, signal_name: str, visible: bool):
        """Show or hide the plot for *signal_name*."""
        if signal_name in self.charts:
            self.charts[signal_name].setVisible(visible)

    def focus_signal(self, signal_name: str):
        """Auto-scale the Y axis of a specific signal plot."""
        if signal_name in self.charts:
            self.charts[signal_name].enableAutoRange(axis=pg.ViewBox.YAxis)

    def remove_signal(self, signal_name: str):
        """Remove a signal and its plot from the workspace safely."""
        if signal_name not in self.charts:
            return

        plot = self.charts.pop(signal_name)
        curve = self.curves.pop(signal_name, None)
        self.plot_data.pop(signal_name, None)
        if curve is not None and curve in self.plot_data:
            self.plot_data.pop(curve, None)

        # --- Unlink ALL plots' X-axes BEFORE removing anything ---
        # If the plot being removed is the current master, the surviving
        # plots would otherwise keep a stale reference to its ViewBox after
        # it's destroyed below, causing "RuntimeError: wrapped C/C++ object
        # of type ViewBox has been deleted" on every future zoom/resize.
        plot.setXLink(None)
        for p in self.charts.values():
            p.setXLink(None)

        # Remove Cursor A line
        c1 = self._cursor1_lines.pop(signal_name, None)
        if c1 is not None:
            try:
                c1.sigDragged.disconnect(self._on_cursor_a_dragged)
            except (TypeError, RuntimeError):
                pass
            try:
                plot.removeItem(c1)
            except Exception:
                pass

        # Remove Cursor B line
        c2 = self._cursor2_lines.pop(signal_name, None)
        if c2 is not None:
            try:
                c2.sigDragged.disconnect(self._on_cursor_b_dragged)
            except (TypeError, RuntimeError):
                pass
            try:
                plot.removeItem(c2)
            except Exception:
                pass

        # Disconnect curve callback
        if curve is not None:
            try:
                curve.sigPointsClicked.disconnect(self._point_clicked)
            except (TypeError, RuntimeError):
                pass

        self._signal_order = [s for s in self._signal_order if s != signal_name]
        self.signal_colors.pop(signal_name, None)

        # Clear highlight scatter if on this plot
        if self._highlight_plot is plot:
            if self._highlight_scatter is not None:
                try:
                    plot.removeItem(self._highlight_scatter)
                except Exception:
                    pass
            self._highlight_scatter = None
            self._highlight_plot = None

        # Clean event marker lines for this signal
        for marker in self._event_marker_items:
            lines_dict = marker.get("lines_by_signal", {})
            line = lines_dict.pop(signal_name, None)
            if line is not None:
                try:
                    plot.removeItem(line)
                except Exception:
                    pass

        # Remove plot from workspace GraphicsLayoutWidget
        self.plot_widget.removeItem(plot)

        self.signal_plot_removed.emit(signal_name)
        self._link_x_axes()  # rebuilds links fresh, only among surviving plots
        self._recalculate_time_deltas()

    # ==========================================================
    # Zoom Controls
    # ==========================================================

    def zoom_interval(self):
        """Apply the custom start/end zoom range from the spinboxes."""
        start = self.zoom_start.value()
        end   = self.zoom_end.value()
        if end <= start:
            return
        for plot in self.charts.values():
            plot.setXRange(start, end, padding=0)

    def zoom_to_fit(self):
        """Fit all plots to display the full data range of every loaded signal."""
        if not self.curves:
            return

        all_x = []
        for curve in self.curves.values():
            data = curve.getData()
            if data[0] is not None and len(data[0]) > 0:
                all_x.extend(data[0].tolist())

        if not all_x:
            return

        x_min = min(all_x)
        x_max = max(all_x)
        margin = (x_max - x_min) * 0.02 if x_max != x_min else 1.0

        for plot in self.charts.values():
            plot.setXRange(x_min - margin, x_max + margin, padding=0)
            plot.enableAutoRange(axis=pg.ViewBox.YAxis)

        self.zoom_start.setValue(x_min)
        self.zoom_end.setValue(x_max)

    def zoom_to_cursors(self):
        """Zoom the view to the interval between Cursor A and Cursor B."""
        lo = min(self._cursor_pos1, self._cursor_pos2)
        hi = max(self._cursor_pos1, self._cursor_pos2)
        if hi <= lo:
            return
        margin = (hi - lo) * 0.05
        for plot in self.charts.values():
            plot.setXRange(lo - margin, hi + margin, padding=0)

    # ==========================================================
    # Pan
    # ==========================================================

    def pan(self, direction: str):
        """Pan the view 20 % of the current visible width left or right."""
        if not self.charts:
            return
        master  = next(iter(self.charts.values()))
        x_range = master.viewRange()[0]
        shift   = (x_range[1] - x_range[0]) * 0.20

        if direction == "left":
            lo, hi = x_range[0] - shift, x_range[1] - shift
        else:
            lo, hi = x_range[0] + shift, x_range[1] + shift

        for plot in self.charts.values():
            plot.setXRange(lo, hi, padding=0)

    # ==========================================================
    # X-Axis Synchronization
    # ==========================================================

    def _link_x_axes(self):
        """Link all plot X axes to the master (first) plot."""
        plots = list(self.charts.values())
        if len(plots) <= 1:
            return
        master = plots[0]
        for plot in plots[1:]:
            plot.setXLink(master)

    # ==========================================================
    # Cursor Management
    # ==========================================================

    def _make_cursor_line(self, pos: float, color: str) -> pg.InfiniteLine:
        return pg.InfiniteLine(
            pos=pos,
            angle=90,
            movable=True,
            pen=pg.mkPen(
                color,
                width=1.5,
                style=Qt.PenStyle.DashLine,
            ),
            hoverPen=pg.mkPen(
                color,
                width=2.5,
                style=Qt.PenStyle.DashLine,
            ),
        )

    def _attach_cursors_to_plot(self, signal_name: str, plot: pg.PlotItem):
        """
        Add a pair of synchronized cursor lines (A and B) to *plot* for signal_name.
        Connects drag signals. This is called once per new plot.
        """
        c1 = self._make_cursor_line(self._cursor_pos1, "#FF4D6A")
        c2 = self._make_cursor_line(self._cursor_pos2, "#76D435")

        c1.sigDragged.connect(self._on_cursor_a_dragged)
        c2.sigDragged.connect(self._on_cursor_b_dragged)

        plot.addItem(c1)
        plot.addItem(c2)

        self._cursor1_lines[signal_name] = c1
        self._cursor2_lines[signal_name] = c2

    def _on_cursor_a_dragged(self, line: pg.InfiniteLine):
        if self._syncing_cursor:
            return
        self._syncing_cursor = True
        pos = line.getXPos()
        self._cursor_pos1 = pos
        for c in self._cursor1_lines.values():
            if c is not line:
                try:
                    c.setPos(pos)
                except RuntimeError:
                    pass
        self._syncing_cursor = False
        self._recalculate_time_deltas()

    def _on_cursor_b_dragged(self, line: pg.InfiniteLine):
        if self._syncing_cursor:
            return
        self._syncing_cursor = True
        pos = line.getXPos()
        self._cursor_pos2 = pos
        for c in self._cursor2_lines.values():
            if c is not line:
                try:
                    c.setPos(pos)
                except RuntimeError:
                    pass
        self._syncing_cursor = False
        self._recalculate_time_deltas()

    def _recalculate_time_deltas(self):
        """Update the cursor measurement panel and emit cursor_delta_changed."""
        p1 = self._cursor_pos1
        p2 = self._cursor_pos2

        self._lbl_cursor_a.setText(f"{p1:.4f} s")
        self._lbl_cursor_b.setText(f"{p2:.4f} s")
        self._lbl_delta.setText(f"{abs(p2 - p1):.4f} s")

        self._update_cursor_signal_values(p1, p2)

        self.cursor_delta_changed.emit(p1, p2, abs(p2 - p1))

    def _update_cursor_signal_values(self, p1: float, p2: float):
        """
        Display the signal value at Cursor A and Cursor B positions
        for the first active (visible) signal.
        """
        for signal_name, curve in self.curves.items():
            samples = self.plot_data.get(signal_name) or self.plot_data.get(curve, [])
            if not samples:
                continue

            timestamps = [s.timestamp for s in samples]
            unit = getattr(samples[0], "unit", "")

            val_a = self._nearest_value(timestamps, samples, p1)
            val_b = self._nearest_value(timestamps, samples, p2)

            def _fmt(v):
                if v is None:
                    return "—"
                try:
                    return f"{float(v):.4f}"
                except (TypeError, ValueError):
                    return str(v)

            self._lbl_val_a.setText(
                f"A: {signal_name} = {_fmt(val_a)} {unit}"
            )
            self._lbl_val_b.setText(
                f"B: {signal_name} = {_fmt(val_b)} {unit}"
            )
            return

        # No data available
        self._lbl_val_a.setText("")
        self._lbl_val_b.setText("")

    @staticmethod
    def _nearest_value(timestamps: list, samples: list, t: float):
        """
        Binary-search the sample list and return the physical_value
        of the nearest timestamp to *t*.
        """
        if not timestamps:
            return None
        lo, hi = 0, len(timestamps) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if timestamps[mid] < t:
                lo = mid + 1
            else:
                hi = mid
        return samples[lo].physical_value

    # ==========================================================
    # Communication Event Markers
    # ==========================================================

    def add_event_marker(self, timestamp: float, event_type: str):
        """
        Add a vertical event marker at *timestamp* to every current plot.
        Stores the marker so new plots (added later) can replay it.
        """
        color = _EVENT_COLORS.get(event_type, "#C8D1DC")
        self.communication_events.append((timestamp, event_type))

        lines_by_signal = {}
        current_filter = self.event_filter.currentText()
        visible = (
            current_filter == "All Events"
            or current_filter == event_type
        )

        for name, plot in self.charts.items():
            line = self._make_event_line(timestamp, color, event_type)
            line.setVisible(visible)
            plot.addItem(line)
            lines_by_signal[name] = line

        self._event_marker_items.append({
            "timestamp":        timestamp,
            "event_type":       event_type,
            "lines_by_signal":  lines_by_signal,
        })

    def _make_event_line(
        self,
        timestamp: float,
        color: str,
        event_type: str,
    ) -> pg.InfiniteLine:
        line = pg.InfiniteLine(
            pos=timestamp,
            angle=90,
            movable=False,
            pen=pg.mkPen(color, width=1, style=Qt.PenStyle.DotLine),
        )
        line.setToolTip(f"{event_type}  @  {timestamp:.4f} s")
        return line

    def _replay_events_on_plot(self, signal_name: str, plot: pg.PlotItem):
        """
        Re-add all existing event markers to a newly created plot, respecting
        the current filter state.
        """
        current_filter = self.event_filter.currentText()

        for marker in self._event_marker_items:
            color   = _EVENT_COLORS.get(marker["event_type"], "#C8D1DC")
            visible = (
                current_filter == "All Events"
                or current_filter == marker["event_type"]
            )
            line = self._make_event_line(
                marker["timestamp"],
                color,
                marker["event_type"],
            )
            line.setVisible(visible)
            plot.addItem(line)
            marker.setdefault("lines_by_signal", {})[signal_name] = line

    def filter_events(self, event_type: str):
        """
        Show or hide event markers by category.
        Does NOT recreate any graphics objects — only toggles visibility.
        """
        for marker in self._event_marker_items:
            visible = (
                event_type == "All Events"
                or marker["event_type"] == event_type
            )
            for line in marker.get("lines_by_signal", {}).values():
                try:
                    line.setVisible(visible)
                except RuntimeError:
                    pass

    # ==========================================================
    # Point Selection
    # ==========================================================

    def _point_clicked(
        self,
        curve_or_item,
        points=None,
        event=None,
    ):
        """
        Callback for curve.sigPointsClicked.
        Highlights the clicked point, updates the inspector, and emits
        point_selected(sample) for downstream consumers (RightPanel).
        """
        if points is None or len(points) == 0:
            return

        curve = curve_or_item if isinstance(curve_or_item, pg.PlotDataItem) else None
        if curve is None:
            for c in self.curves.values():
                if c is curve_or_item:
                    curve = c
                    break

        if curve is None:
            return

        point = points[0]
        index = point.index()

        signal_name = None
        for name, c in self.curves.items():
            if c is curve:
                signal_name = name
                break

        samples = self.plot_data.get(signal_name) or self.plot_data.get(curve, [])

        if index < 0 or index >= len(samples):
            return

        sample = samples[index]

        self._highlight_point(curve, point)
        self._update_inspector(sample)

        self.point_selected.emit(sample)

    def _highlight_point(
        self,
        curve: pg.PlotDataItem,
        point,
    ):
        """Render a white ring highlight around the selected data point."""
        # Remove previous highlight
        if self._highlight_scatter is not None and self._highlight_plot is not None:
            try:
                self._highlight_plot.removeItem(self._highlight_scatter)
            except Exception:
                pass
            self._highlight_scatter = None
            self._highlight_plot    = None

        # Find the PlotItem that owns this curve
        target_plot = None
        for name, c in self.curves.items():
            if c is curve:
                target_plot = self.charts.get(name)
                break

        if target_plot is None:
            return

        x, y = point.pos()
        scatter = pg.ScatterPlotItem(
            [x], [y],
            symbol="o",
            size=14,
            pen=pg.mkPen("#FFFFFF", width=2),
            brush=pg.mkBrush(None),
        )

        target_plot.addItem(scatter)
        self._highlight_scatter = scatter
        self._highlight_plot    = target_plot

    def _update_inspector(self, sample):
        """
        Populate the Selected Point Inspector with values from *sample*.
        Uses safe getattr access — no fields are assumed to exist.
        """
        # Safe attribute extraction
        signal_name    = getattr(sample, "signal_name",    None)
        timestamp      = getattr(sample, "timestamp",      None)
        physical_value = getattr(sample, "physical_value", None)
        unit           = getattr(sample, "unit",           "")
        raw_value      = getattr(sample, "raw_value",      None)
        frame_id       = getattr(sample, "frame_id",       None)

        # Signal name
        self._insp_signal.setText(
            str(signal_name) if signal_name is not None else "—"
        )

        # Timestamp
        if timestamp is not None:
            self._insp_time.setText(f"{timestamp:.4f} s")
        else:
            self._insp_time.setText("—")

        # Physical value + unit
        if physical_value is not None:
            from Decoding.value_converter import ValueConverter
            formatted_val = ValueConverter.format_signal_value(
                physical_value,
                signal_name=signal_name,
                unit=unit,
                raw_value=raw_value
            )
            unit_suffix = f" {unit}" if unit and formatted_val not in ("Open", "Closed", "On", "Off", "Active", "Inactive") and not formatted_val.endswith(f" {unit}") else ""
            self._insp_value.setText(f"{formatted_val}{unit_suffix}".strip())
        else:
            self._insp_value.setText("—")

        # Raw value (decimal and hex)
        if raw_value is not None:
            try:
                iv = int(raw_value)
                self._insp_raw.setText(f"{iv}  (0x{iv:X})")
            except (TypeError, ValueError):
                self._insp_raw.setText(str(raw_value))
        else:
            self._insp_raw.setText("—")

        # Frame ID (hex and decimal)
        if frame_id is not None:
            try:
                fid = int(frame_id)
                self._insp_frame_id.setText(f"0x{fid:X}  ({fid})")
            except (TypeError, ValueError):
                self._insp_frame_id.setText(str(frame_id))
        else:
            self._insp_frame_id.setText("—")

    # ==========================================================
    # Small Helpers
    # ==========================================================

    def _next_color(self) -> str:
        color = _SIGNAL_COLORS[self._color_index % len(_SIGNAL_COLORS)]
        self._color_index += 1
        return color

    @staticmethod
    def _make_label(text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setObjectName("metricTitle")
        return lbl

    @staticmethod
    def _toolbar_btn(text: str, tip: str, width: int = 70) -> QPushButton:
        btn = QPushButton(text)
        btn.setObjectName("toolbarButton")
        btn.setMinimumWidth(width)
        btn.setToolTip(tip)
        return btn

    @staticmethod
    def _vline() -> QFrame:
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setFrameShadow(QFrame.Shadow.Sunken)
        sep.setStyleSheet("color:#1E2A38;")
        sep.setFixedWidth(1)
        return sep


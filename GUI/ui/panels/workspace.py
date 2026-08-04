import pyqtgraph as pg
from PyQt6.QtWidgets import QTabWidget
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
    QPushButton,
    QDoubleSpinBox,
    QComboBox
)


class WorkspacePanel(QWidget):

    cursor_delta_changed = pyqtSignal(
        float,
        float,
        float
    )

    point_selected = pyqtSignal(
        object
    )


    def __init__(self):

        super().__init__()

        self.setObjectName(
            "workspacePanel"
        )


        self.plot_data = {}

        self.communication_events = []


        pg.setConfigOptions(
            antialias=True,
            background="#121821",
            foreground="#d8dee9"
        )


        # =================================================
        # Header
        # =================================================

        title = QLabel(
            "Synchronized Signal Workspace"
        )

        title.setObjectName(
            "panelTitle"
        )


        subtitle = QLabel(
            "Zoom, pan and communication event analysis"
        )

        subtitle.setObjectName(
            "panelSubtitle"
        )


        header = QFrame()

        header_layout = QHBoxLayout(
            header
        )

        header_layout.addWidget(
            title
        )

        header_layout.addStretch(1)

        header_layout.addWidget(
            subtitle
        )



        # =================================================
        # Toolbar
        # =================================================

        toolbar = QFrame()

        toolbar_layout = QHBoxLayout(
            toolbar
        )


        # ---- Zoom ----

        toolbar_layout.addWidget(
            QLabel("Zoom:")
        )


        self.zoom_start = QDoubleSpinBox()

        self.zoom_start.setRange(
            0,
            999999
        )

        self.zoom_start.setSuffix(
            " s"
        )


        self.zoom_end = QDoubleSpinBox()

        self.zoom_end.setRange(
            0,
            999999
        )

        self.zoom_end.setSuffix(
            " s"
        )


        self.zoom_button = QPushButton(
            "Apply"
        )


        self.zoom_button.clicked.connect(
            self.zoom_interval
        )


        toolbar_layout.addWidget(
            self.zoom_start
        )

        toolbar_layout.addWidget(
            self.zoom_end
        )

        toolbar_layout.addWidget(
            self.zoom_button
        )



        # ---- Pan ----

        toolbar_layout.addWidget(
            QLabel("Pan:")
        )


        self.pan_left = QPushButton(
            "◀"
        )

        self.pan_right = QPushButton(
            "▶"
        )


        self.pan_left.clicked.connect(
            lambda: self.pan("left")
        )

        self.pan_right.clicked.connect(
            lambda: self.pan("right")
        )


        toolbar_layout.addWidget(
            self.pan_left
        )

        toolbar_layout.addWidget(
            self.pan_right
        )



        # ---- Event filter ----

        toolbar_layout.addWidget(
            QLabel("Events:")
        )


        self.event_filter = QComboBox()


        self.event_filter.addItems(
            [
                "All Events",
                "CAN Frames",
                "LIN Frames",
                "Errors",
                "Signal Changes"
            ]
        )


        self.event_filter.currentTextChanged.connect(
            self.filter_events
        )


        toolbar_layout.addWidget(
            self.event_filter
        )



        # =================================================
        # Plot Widget
        # =================================================

        # =================================================
        # Visualization Tabs
        # =================================================

        self.visualization_tabs = QTabWidget()

        # Existing signal plots
        self.plot_widget = pg.GraphicsLayoutWidget()

        self.plot_widget.setObjectName(
            "plotWidget"
        )
        # Add tabs
        self.visualization_tabs.addTab(
            self.plot_widget,
            "Signal Analysis"
        )

        layout = QVBoxLayout(
            self
        )


        layout.setContentsMargins(
            12,
            12,
            12,
            12
        )


        layout.setSpacing(
            10
        )


        layout.addWidget(
            header
        )

        layout.addWidget(
            toolbar
        )

        layout.addWidget(
            self.visualization_tabs,
            1
        )



        # Storage

        self.charts = {}

        self.curves = {}


        self.cursor1 = None

        self.cursor2 = None



    # =================================================
    # Plot Creation
    # =================================================

    def add_signal_plot(
            self,
            signal_name,
            unit=""
    ):


        if signal_name in self.charts:
            return



        plot = self.plot_widget.addPlot(
            title=signal_name
        )


        plot.showGrid(
            x=True,
            y=True,
            alpha=0.25
        )


        plot.setLabel(
            "bottom",
            "Time",
            units="s"
        )


        plot.setLabel(
            "left",
            unit
        )



        curve = plot.plot(
            pen=pg.mkPen(
                width=2
            )
        )


        self.charts[signal_name] = plot

        self.curves[signal_name] = curve



        if len(self.charts) > 1:

            self.plot_widget.nextRow()



        self._link_x_axes()



    # =================================================
    # Plot Signal
    # =================================================

    def plot_signal(
            self,
            signal_series
    ):


        self.add_signal_plot(
            signal_series.signal_name,
            signal_series.unit
        )


        x = [
            sample.timestamp
            for sample in signal_series.samples
        ]


        y = [
            sample.physical_value
            for sample in signal_series.samples
        ]



        curve = self.curves[
            signal_series.signal_name
        ]



        curve.setData(
            x,
            y,
            symbol="o",
            symbolSize=6
        )



        self.plot_data[curve] = (
            signal_series.samples
        )



        # Prevent duplicate connection

        try:

            curve.sigPointsClicked.disconnect(
                self._point_clicked
            )

        except TypeError:

            pass



        curve.sigPointsClicked.connect(
            self._point_clicked
        )



        self._create_cursors()



    # =================================================
    # Zoom
    # =================================================

    def zoom_interval(self):

        start = self.zoom_start.value()

        end = self.zoom_end.value()


        if end <= start:
            return



        for plot in self.charts.values():

            plot.setXRange(
                start,
                end
            )



    # =================================================
    # Pan
    # =================================================

    def pan(
            self,
            direction
    ):


        if not self.charts:
            return



        master = list(
            self.charts.values()
        )[0]


        current = (
            master.viewRange()[0]
        )


        shift = (
            current[1] -
            current[0]
        ) * 0.2



        if direction == "left":

            minimum = current[0] - shift

            maximum = current[1] - shift


        else:

            minimum = current[0] + shift

            maximum = current[1] + shift



        for plot in self.charts.values():

            plot.setXRange(
                minimum,
                maximum
            )



    # =================================================
    # Communication Events
    # =================================================

    def add_event_marker(
            self,
            timestamp,
            event_type
    ):


        self.communication_events.append(
            (
                timestamp,
                event_type
            )
        )


        for plot in self.charts.values():

            marker = pg.InfiniteLine(
                pos=timestamp,
                angle=90,
                pen=pg.mkPen(
                    width=1
                )
            )

            plot.addItem(
                marker
            )



    def filter_events(
            self,
            event_type
    ):

        # Future:
        # hide/show CAN/LIN/error markers

        pass



    # =================================================
    # Link Plots
    # =================================================

    def _link_x_axes(self):

        plots = list(
            self.charts.values()
        )


        if len(plots) <= 1:
            return



        master = plots[0]


        for plot in plots[1:]:

            plot.setXLink(
                master
            )



    # =================================================
    # Cursor Measurement
    # =================================================

    def _create_cursors(self):

        if self.cursor1 is not None:
            return


        if not self.charts:
            return



        master = list(
            self.charts.values()
        )[0]



        self.cursor1 = pg.InfiniteLine(
            angle=90,
            movable=True,
            pen=pg.mkPen(
                "#ff5c7a",
                width=1.5,
                style=Qt.PenStyle.DashLine
            )
        )


        self.cursor2 = pg.InfiniteLine(
            angle=90,
            movable=True,
            pen=pg.mkPen(
                "#8bd450",
                width=1.5,
                style=Qt.PenStyle.DashLine
            )
        )



        master.addItem(
            self.cursor1
        )

        master.addItem(
            self.cursor2
        )


        self.cursor1.setPos(
            2
        )

        self.cursor2.setPos(
            6
        )



        self.cursor1.sigDragged.connect(
            self._recalculate_time_deltas
        )


        self.cursor2.sigDragged.connect(
            self._recalculate_time_deltas
        )



    def _recalculate_time_deltas(self):

        if (
            self.cursor1 is None
            or self.cursor2 is None
        ):
            return



        p1 = self.cursor1.getXPos()

        p2 = self.cursor2.getXPos()



        self.cursor_delta_changed.emit(
            p1,
            p2,
            abs(
                p2 - p1
            )
        )



    # =================================================
    # Point Selection
    # =================================================
    def _point_clicked(
            self,
            curve,
            points
    ):


        if not points:
            return



        point = points[0]


        index = point.index()



        sample = (
            self.plot_data[curve][index]
        )


        self.point_selected.emit(
            sample
        )
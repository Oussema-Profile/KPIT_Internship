from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QFormLayout,
    QGroupBox,
    QLabel,
    QLineEdit,
    QVBoxLayout,
    QWidget,
    QHBoxLayout,
    QProgressBar
)


class RightPanel(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName("panel")

        self.current_signal = None
        self.current_signal_series = None


        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            16, 16, 16, 16
        )

        layout.setSpacing(14)


        # ==================================================
        # Header
        # ==================================================

        header_layout = QVBoxLayout()
        header_layout.setSpacing(4)


        title = QLabel(
            "🔍 Signal Inspector"
        )

        title.setObjectName(
            "panelTitle"
        )


        subtitle = QLabel(
            "Signal properties, decoded values and measurement details"
        )

        subtitle.setObjectName(
            "panelSubtitle"
        )


        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)

        layout.addLayout(header_layout)



        # ==================================================
        # Active Signal
        # ==================================================

        self.active_signal = QLineEdit(
            "— No signal selected —"
        )

        self.active_signal.setObjectName(
            "readonlyField"
        )

        self.active_signal.setReadOnly(
            True
        )

        self.active_signal.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.active_signal.setStyleSheet(
            """
            font-weight:700;
            font-size:11pt;
            color:#f3f6fb;
            """
        )


        layout.addWidget(
            self.active_signal
        )



        # ==================================================
        # Signal Metadata
        # ==================================================

        self.bus_value = QLabel("—")
        self.frame_value = QLabel("—")
        self.id_value = QLabel("—")
        self.bit_value = QLabel("—")
        self.scale_value = QLabel("—")
        self.encoding_value = QLabel("—")


        metadata = QGroupBox(
            "Signal Metadata"
        )


        metadata_form = QFormLayout(
            metadata
        )

        metadata_form.setLabelAlignment(
            Qt.AlignmentFlag.AlignRight
        )


        metadata_form.setSpacing(
            10
        )


        metadata_form.addRow(
            "Bus",
            self.bus_value
        )

        metadata_form.addRow(
            "Frame",
            self.frame_value
        )

        metadata_form.addRow(
            "ID",
            self.id_value
        )

        metadata_form.addRow(
            "Bit Range",
            self.bit_value
        )

        metadata_form.addRow(
            "Scale",
            self.scale_value
        )

        metadata_form.addRow(
            "Encoding",
            self.encoding_value
        )


        layout.addWidget(
            metadata
        )



        # ==================================================
        # Decoded Value
        # ==================================================

        decoded = QGroupBox(
            "Decoded Value"
        )


        decoded_layout = QVBoxLayout(
            decoded
        )


        value_layout = QHBoxLayout()

        value_layout.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )


        self.decoded_value = QLabel(
            "—"
        )

        self.decoded_value.setObjectName(
            "heroValue"
        )

        self.decoded_value.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )


        self.unit_value = QLabel(
            "—"
        )

        self.unit_value.setObjectName(
            "panelSubtitle"
        )


        value_layout.addWidget(
            self.decoded_value
        )

        value_layout.addWidget(
            self.unit_value
        )


        decoded_layout.addLayout(
            value_layout
        )



        # Gauge

        self.value_gauge = QProgressBar()

        self.value_gauge.setTextVisible(
            False
        )

        self.value_gauge.setMaximumHeight(
            4
        )

        self.value_gauge.setMaximum(
            100
        )


        decoded_layout.addWidget(
            self.value_gauge
        )



        self.raw_hex = QLabel(
            "Raw: 0x00"
        )

        self.raw_hex.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        decoded_layout.addWidget(
            self.raw_hex
        )


        layout.addWidget(
            decoded
        )



        # ==================================================
        # Statistics
        # ==================================================

        stats = QGroupBox(
            "Signal Statistics"
        )


        stats_layout = QFormLayout(
            stats
        )


        self.min_val = QLabel(
            "—"
        )

        self.max_val = QLabel(
            "—"
        )

        self.avg_val = QLabel(
            "—"
        )


        stats_layout.addRow(
            "Minimum",
            self.min_val
        )

        stats_layout.addRow(
            "Maximum",
            self.max_val
        )

        stats_layout.addRow(
            "Average",
            self.avg_val
        )


        layout.addWidget(
            stats
        )



        # ==================================================
        # Selected Point Inspector
        # ==================================================

        point = QGroupBox(
            "Selected Measurement Point"
        )


        point_layout = QFormLayout(
            point
        )


        self.point_time = QLabel(
            "—"
        )

        self.point_raw = QLabel(
            "—"
        )

        self.point_physical = QLabel(
            "—"
        )


        point_layout.addRow(
            "Timestamp",
            self.point_time
        )

        point_layout.addRow(
            "Raw Value",
            self.point_raw
        )

        point_layout.addRow(
            "Physical Value",
            self.point_physical
        )


        layout.addWidget(
            point
        )



        # ==================================================
        # Communication Context
        # ==================================================

        communication = QGroupBox(
            "Communication Context"
        )


        communication_layout = QFormLayout(
            communication
        )


        self.event_type = QLabel(
            "—"
        )

        self.frame_timestamp = QLabel(
            "—"
        )


        communication_layout.addRow(
            "Event",
            self.event_type
        )


        communication_layout.addRow(
            "Frame Time",
            self.frame_timestamp
        )


        layout.addWidget(
            communication
        )


        layout.addStretch(1)



    # ==================================================
    # Update Selected Signal
    # ==================================================

    def update_signal(
        self,
        frame,
        signal,
        signal_series,
        bus_type
    ):

        self.current_signal = signal
        self.current_signal_series = signal_series


        self.active_signal.setText(
            signal.signal_name
        )


        self.bus_value.setText(
            bus_type
        )


        self.frame_value.setText(
            frame.frame_name
        )


        if bus_type == "LIN":

            self.id_value.setText(
                f"0x{frame.lin_id:X}"
            )

        else:

            self.id_value.setText(
                f"0x{frame.can_id:X}"
            )



        start = signal.start_bit
        length = signal.signal_length


        self.bit_value.setText(
            f"{start}:{start+length-1} ({length} bits)"
        )


        self.scale_value.setText(
            f"×{signal.scaling_factor:g} + {signal.offset:g}"
        )


        self.encoding_value.setText(
            f"{signal.endianness}, {signal.signedness}"
        )



        if not signal_series.samples:

            return



        values = [
            s.physical_value
            for s in signal_series.samples
        ]


        latest = signal_series.samples[-1]


        self.decoded_value.setText(
            f"{latest.physical_value:.2f}"
        )


        self.unit_value.setText(
            signal.unit or ""
        )


        self.raw_hex.setText(
            f"Raw: 0x{latest.raw_value:X}"
        )


        self.min_val.setText(
            f"{min(values):.2f}"
        )


        self.max_val.setText(
            f"{max(values):.2f}"
        )


        self.avg_val.setText(
            f"{sum(values)/len(values):.2f}"
        )



    # ==================================================
    # Update Point From Plot Click
    # ==================================================

    def update_point(
            self,
            sample
    ):
        """
        Update selected measurement point
        from Workspace click event.

        Receives a DecodedSignalPoint object.
        """


        if sample is None:
            return



        # Timestamp

        self.point_time.setText(
            f"{sample.timestamp:.3f} s"
        )


        # Raw value

        self.point_raw.setText(
            str(sample.raw_value)
        )


        # Physical value

        self.point_physical.setText(
            f"{sample.physical_value:.3f}"
        )


        # Communication context

        self.event_type.setText(
            "Signal Update"
        )


        self.frame_timestamp.setText(
            f"{sample.timestamp:.3f} s"
        )
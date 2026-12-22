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

        for val_lbl in (self.bus_value, self.frame_value, self.id_value,
                        self.bit_value, self.scale_value, self.encoding_value):
            val_lbl.setObjectName("inspectorValue")


        metadata = QGroupBox(
            "Signal Metadata"
        )


        metadata_form = QFormLayout(
            metadata
        )

        metadata_form.setContentsMargins(12, 24, 12, 12)
        metadata_form.setVerticalSpacing(8)
        metadata_form.setHorizontalSpacing(12)

        metadata_form.setLabelAlignment(
            Qt.AlignmentFlag.AlignRight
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
        self.raw_hex.setObjectName("inspectorValue")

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

        stats_layout.setContentsMargins(12, 24, 12, 12)
        stats_layout.setVerticalSpacing(8)
        stats_layout.setHorizontalSpacing(12)


        self.min_val = QLabel("—")
        self.max_val = QLabel("—")
        self.avg_val = QLabel("—")

        for val_lbl in (self.min_val, self.max_val, self.avg_val):
            val_lbl.setObjectName("inspectorValue")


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

        point_layout.setContentsMargins(12, 24, 12, 12)
        point_layout.setVerticalSpacing(8)
        point_layout.setHorizontalSpacing(12)


        self.point_time = QLabel("—")
        self.point_raw = QLabel("—")
        self.point_physical = QLabel("—")

        for val_lbl in (self.point_time, self.point_raw, self.point_physical):
            val_lbl.setObjectName("inspectorValue")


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

        communication_layout.setContentsMargins(12, 24, 12, 12)
        communication_layout.setVerticalSpacing(8)
        communication_layout.setHorizontalSpacing(12)


        self.event_type = QLabel("—")
        self.frame_timestamp = QLabel("—")

        for val_lbl in (self.event_type, self.frame_timestamp):
            val_lbl.setObjectName("inspectorValue")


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

        from Decoding.value_converter import ValueConverter
        val_table = getattr(signal, "value_table", {})
        sig_len = getattr(signal, "signal_length", 0)

        formatted_latest = ValueConverter.format_signal_value(
            latest.physical_value,
            signal_name=signal.signal_name,
            unit=signal.unit,
            value_table=val_table,
            signal_length=sig_len,
            raw_value=latest.raw_value,
            short_format=True
        )

        self.decoded_value.setText(formatted_latest)

        if formatted_latest in ("Open", "Closed", "On", "Off", "Active", "Inactive"):
            self.unit_value.setText(f"({signal.unit})" if signal.unit else "(Status)")
        else:
            self.unit_value.setText(signal.unit or "")


        self.raw_hex.setText(
            f"Raw: 0x{latest.raw_value:X}"
        )


        self.min_val.setText(
            ValueConverter.format_signal_value(
                min(values), signal_name=signal.signal_name, value_table=val_table, signal_length=sig_len, short_format=True
            )
        )


        self.max_val.setText(
            ValueConverter.format_signal_value(
                max(values), signal_name=signal.signal_name, value_table=val_table, signal_length=sig_len, short_format=True
            )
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

        from Decoding.value_converter import ValueConverter
        sig_name = self.current_signal.signal_name if self.current_signal else ""
        val_table = getattr(self.current_signal, "value_table", {}) if self.current_signal else {}
        sig_len = getattr(self.current_signal, "signal_length", 0) if self.current_signal else 0

        formatted_point = ValueConverter.format_signal_value(
            sample.physical_value,
            signal_name=sig_name,
            unit=getattr(self.current_signal, "unit", "") if self.current_signal else "",
            value_table=val_table,
            signal_length=sig_len,
            raw_value=sample.raw_value
        )

        self.point_physical.setText(formatted_point)


        # Communication context

        self.event_type.setText(
            "Signal Update"
        )


        self.frame_timestamp.setText(
            f"{sample.timestamp:.3f} s"
        )
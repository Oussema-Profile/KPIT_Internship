from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFormLayout, QGroupBox, QLabel, QLineEdit, QVBoxLayout, QWidget


class RightPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("panel")

        title = QLabel("Inspector")
        title.setObjectName("panelTitle")
        subtitle = QLabel("Selected signal properties and decoded snapshot")
        subtitle.setObjectName("panelSubtitle")

        self.active_signal = QLineEdit("-")
        self.active_signal.setObjectName("readonlyField")
        self.active_signal.setReadOnly(True)

        self.bus_value = QLabel("-")
        self.frame_value = QLabel("-")
        self.can_id_value = QLabel("-")
        self.bit_value = QLabel("-")
        self.scale_value = QLabel("-")
        self.encoding_value = QLabel("-")

        metadata = QGroupBox("Signal Metadata")
        metadata_form = QFormLayout(metadata)
        metadata_form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        metadata_form.addRow("Bus", self.bus_value)
        metadata_form.addRow("Frame", self.frame_value)
        metadata_form.addRow("ID", self.can_id_value)
        metadata_form.addRow("Bit Range", self.bit_value)
        metadata_form.addRow("Scale", self.scale_value)
        metadata_form.addRow("Encoding", self.encoding_value)

        self.decoded_value = QLabel("Waiting for selection")
        self.decoded_value.setObjectName("heroValue")
        self.unit_value = QLabel("-")
        self.unit_value.setObjectName("panelSubtitle")

        decoded = QGroupBox("Decoded Preview")
        decoded_layout = QVBoxLayout(decoded)
        decoded_layout.addWidget(self.decoded_value)
        decoded_layout.addWidget(self.unit_value)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(self.active_signal)
        layout.addWidget(metadata)
        layout.addWidget(decoded)
        layout.addStretch(1)

    def update_signal(self, frame, signal, bus_type: str):
        """Populates the complete raw bus mapping matrix fields upon node selection."""
        self.active_signal.setText(signal.signal_name)
        self.bus_value.setText(bus_type)
        self.frame_value.setText(frame.frame_name)

        # Handle protocol fallback mappings gracefully
        if bus_type == "LIN":
            self.can_id_value.setText(str(getattr(frame, 'lin_id', 'N/A')))
        else:
            self.can_id_value.setText(str(getattr(frame, 'can_id', 'N/A')))

        self.bit_value.setText(f"{signal.start_bit} - {signal.start_bit + signal.signal_length - 1}")
        self.scale_value.setText(f"x{signal.scaling_factor:g} + {signal.offset:g}")
        self.encoding_value.setText(f"{signal.endianness}, {signal.signedness}")
        self.decoded_value.setText(f"{signal.offset:.2f}")
        self.unit_value.setText(signal.unit or "No unit")

    def update_visualization_displays(self, signal_name: str, numeric_val: float, unit_label: str):
        """Directly overrides readable text blocks contextually from streaming curves."""
        self.active_signal.setText(signal_name)
        self.decoded_value.setText(f"{numeric_val:.2f}")
        self.unit_value.setText(unit_label or "No unit")
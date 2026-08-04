from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QWidget, QVBoxLayout


class BottomPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("bottomPanel")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 10, 16, 10)
        layout.setSpacing(16)

        # Build individual metric and configuration readouts
        self.status_card = self._create_status_card()
        self.c1_card = self._create_metric_card("Cursor 1", "--", "#ff5c7a")
        self.c2_card = self._create_metric_card("Cursor 2", "--", "#8bd450")
        self.delta_card = self._create_metric_card("Δ Delta", "--", "#4cc9f0")

        layout.addWidget(self.status_card, 2)
        layout.addWidget(self.c1_card)
        layout.addWidget(self.c2_card)
        layout.addWidget(self.delta_card)

    def _create_status_card(self) -> QFrame:
        """Creates the main status card with icon and message."""
        card = QFrame()
        card.setObjectName("metricCard")
        card.setMinimumHeight(48)

        layout = QHBoxLayout(card)
        layout.setContentsMargins(14, 8, 14, 8)
        layout.setSpacing(10)

        self.status_icon = QLabel("●")
        self.status_icon.setStyleSheet("color: #8bd450; font-size: 10pt;")

        self.status_text = QLabel("Ready")
        self.status_text.setStyleSheet("font-weight: 600; color: #f1f5f9;")

        self.status_detail = QLabel("")
        self.status_detail.setObjectName("panelSubtitle")

        layout.addWidget(self.status_icon)
        layout.addWidget(self.status_text)
        layout.addWidget(self.status_detail)
        layout.addStretch(1)

        return card

    def _create_metric_card(self, title: str, value: str, accent_color: str) -> QFrame:
        """Creates a compact metric card with colored accent."""
        card = QFrame()
        card.setObjectName("metricCard")
        card.setMinimumHeight(48)
        card.setMinimumWidth(160)

        layout = QHBoxLayout(card)
        layout.setContentsMargins(14, 8, 14, 8)
        layout.setSpacing(8)

        # Colored indicator dot
        dot = QLabel("●")
        dot.setStyleSheet(f"color: {accent_color}; font-size: 8pt;")

        title_label = QLabel(title)
        title_label.setObjectName("metricTitle")

        value_label = QLabel(value)
        value_label.setStyleSheet(f"font-weight: 700; color: {accent_color}; font-size: 11pt;")

        layout.addWidget(dot)
        layout.addWidget(title_label)
        layout.addStretch(1)
        layout.addWidget(value_label)

        card.value_label = value_label
        return card

    def set_message(self, message: str, status: str = "normal"):
        """Updates the general application system info message strip."""
        self.status_detail.setText(message)
        self.status_text.setText("Ready" if status == "normal" else status.capitalize())

        color_map = {
            "normal": "#8bd450",
            "warning": "#f0c94c",
            "error": "#ff5c7a",
            "busy": "#4cc9f0"
        }
        self.status_icon.setStyleSheet(f"color: {color_map.get(status, '#8bd450')}; font-size: 10pt;")

    def set_measured_deltas(self, c1: float, c2: float, delta: float):
        """
        Receives timing synchronization measurements straight from the Workspace curves
        and updates the visual timing feedback cards.
        """
        self.c1_card.value_label.setText(f"{c1:.3f} s")
        self.c2_card.value_label.setText(f"{c2:.3f} s")
        self.delta_card.value_label.setText(f"{delta:.3f} s")
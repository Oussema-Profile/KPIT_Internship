from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QWidget, QVBoxLayout


class BottomPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("bottomPanel")
        self.setFixedHeight(60)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 6, 12, 6)
        layout.setSpacing(12)

        # Build individual metric and configuration readouts
        self.status_card = self._create_status_card()
        self.c1_card = self._create_metric_card("Cursor 1", "--", "#FF4D6A")
        self.c2_card = self._create_metric_card("Cursor 2", "--", "#76D435")
        self.delta_card = self._create_metric_card("Δ Delta", "--", "#3ECFCF")

        layout.addWidget(self.status_card, 2)
        layout.addWidget(self.c1_card)
        layout.addWidget(self.c2_card)
        layout.addWidget(self.delta_card)

    def _create_status_card(self) -> QFrame:
        """Creates the main status card with icon and message."""
        card = QFrame()
        card.setObjectName("metricCard")
        card.setFixedHeight(44)

        layout = QHBoxLayout(card)
        layout.setContentsMargins(12, 4, 12, 4)
        layout.setSpacing(10)

        self.status_icon = QLabel("●")
        self.status_icon.setStyleSheet("color: #76D435; font-size: 10pt;")

        self.status_text = QLabel("Ready")
        self.status_text.setObjectName("metricValue")
        self.status_text.setStyleSheet("font-weight: 600;")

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
        card.setFixedHeight(44)
        card.setMinimumWidth(150)

        layout = QHBoxLayout(card)
        layout.setContentsMargins(12, 4, 12, 4)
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
            "normal": "#76D435",
            "warning": "#F0B429",
            "error": "#FF4D6A",
            "busy": "#3ECFCF"
        }
        self.status_icon.setStyleSheet(f"color: {color_map.get(status, '#76D435')}; font-size: 10pt;")

    def set_measured_deltas(self, c1: float, c2: float, delta: float):
        """
        Receives timing synchronization measurements straight from the Workspace curves
        and updates the visual timing feedback cards.
        """
        self.c1_card.value_label.setText(f"{c1:.3f} s")
        self.c2_card.value_label.setText(f"{c2:.3f} s")
        self.delta_card.value_label.setText(f"{delta:.3f} s")
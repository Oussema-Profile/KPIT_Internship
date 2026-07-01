from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QWidget


class BottomPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("bottomPanel")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(10)

        # Build individual metric and configuration readouts
        self.status_card = self._create_card("Status", "--", stretch=True)
        self.c1_card = self._create_card("Cursor 1", "--")
        self.c2_card = self._create_card("Cursor 2", "--")
        self.delta_card = self._create_card("Delta", "--")

        layout.addWidget(self.status_card, 1)
        layout.addWidget(self.c1_card)
        layout.addWidget(self.c2_card)
        layout.addWidget(self.delta_card)

    def _create_card(self, title: str, value: str, stretch=False) -> QFrame:
        card = QFrame()
        card.setObjectName("metricCard")
        card.setMinimumHeight(44)
        if not stretch:
            card.setMinimumWidth(150)

        title_label = QLabel(title)
        title_label.setObjectName("metricTitle")
        value_label = QLabel(value)
        value_label.setObjectName("metricValue")

        layout = QHBoxLayout(card)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(8)
        layout.addWidget(title_label)
        layout.addStretch(1)
        layout.addWidget(value_label)

        # Safely assign a dynamic runtime attribute handle to update the target text easily
        card.value_label = value_label
        return card

    def set_message(self, message: str):
        """Updates the general application system info message strip."""
        self.status_card.value_label.setText(message)

    def set_measured_deltas(self, c1: float, c2: float, delta: float):
        """
        Receives timing synchronization measurements straight from the Workspace curves
        and updates the visual timing feedback cards.
        """
        self.c1_card.value_label.setText(f"{c1:.3f} s")
        self.c2_card.value_label.setText(f"{c2:.3f} s")
        self.delta_card.value_label.setText(f"{delta:.3f} s")
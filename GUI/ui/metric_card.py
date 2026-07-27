from PyQt6.QtWidgets import QFrame, QLabel, QHBoxLayout


class MetricCard(QFrame):

    def __init__(
        self,
        title: str,
        value: str,
        color: str
    ):
        super().__init__()

        self.setObjectName("metricCard")

        layout = QHBoxLayout(self)

        layout.setContentsMargins(
            12, 8, 12, 8
        )

        self.dot = QLabel("●")
        self.dot.setStyleSheet(
            f"color:{color}"
        )

        self.title = QLabel(title)

        self.value = QLabel(value)

        self.value.setStyleSheet(
            f"""
            color:{color};
            font-weight:700;
            """
        )

        layout.addWidget(self.dot)
        layout.addWidget(self.title)

        layout.addStretch()

        layout.addWidget(self.value)


    def set_value(self, value):
        self.value.setText(value)
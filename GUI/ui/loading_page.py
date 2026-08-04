import json
from pathlib import Path

from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PyQt6.QtWebEngineWidgets import QWebEngineView


class LoadingPage(QWidget):

    def __init__(self):
        super().__init__()

        self.setObjectName("loadingPage")

        # =====================
        # Assets directory
        # =====================

        assets = (
            Path(__file__)
            .resolve()
            .parent.parent
            / "assets"
        )

        # =====================
        # Main Layout
        # =====================

        layout = QVBoxLayout(self)

        layout.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.setSpacing(15)

        layout.setContentsMargins(
            20, 20, 20, 20
        )

        # =====================
        # Logo
        # =====================

        logo = QLabel()

        logo_path = assets / "kpit_logo.jpg"

        if logo_path.exists():
            logo.setPixmap(
                QPixmap(str(logo_path)).scaledToWidth(
                    160,
                    Qt.TransformationMode.SmoothTransformation
                )
            )

        logo.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        # =====================
        # Title
        # =====================

        title = QLabel(
            "AUTOMOTIVE\nSIGNAL ANALYZER"
        )

        title.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        title.setFont(
            QFont(
                "Segoe UI",
                24,
                QFont.Weight.Bold
            )
        )

        # =====================
        # Subtitle
        # =====================

        subtitle = QLabel(
            "Professional CAN / LIN Analysis Platform"
        )

        subtitle.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        # =====================
        # Lottie Animation
        # =====================

        self.animation = QWebEngineView()

        self.animation.setFixedSize(
            220,
            220
        )

        self.animation.setStyleSheet("""
            QWebEngineView {
                background: transparent;
                border: none;
            }
        """)

        self.animation.page().setBackgroundColor(
            Qt.GlobalColor.transparent
        )

        json_path = assets / "lottie.json"
        lottie_js_path = assets / "lottie.min.js"

        if json_path.exists() and lottie_js_path.exists():

            with open(
                json_path,
                "r",
                encoding="utf-8"
            ) as file:
                lottie_json = file.read()

            with open(
                lottie_js_path,
                "r",
                encoding="utf-8"
            ) as file:
                lottie_js = file.read()

            html = f"""
            <!DOCTYPE html>

            <html>
            <head>

                <meta charset="UTF-8">

                <style>

                    html,
                    body {{
                        margin: 0;
                        padding: 0;

                        width: 100%;
                        height: 100%;

                        overflow: hidden;

                        background: transparent;
                    }}

                    #lottie {{
                        width: 100%;
                        height: 100%;

                        display: flex;
                        align-items: center;
                        justify-content: center;
                    }}

                    svg {{
                        width: 100%;
                        height: 100%;
                    }}

                </style>

            </head>

            <body>

                <div id="lottie"></div>

                <script>
                    {lottie_js}
                </script>

                <script>

                    const animationData = {lottie_json};

                    const animation = lottie.loadAnimation({{
                        container:
                            document.getElementById("lottie"),

                        renderer: "svg",

                        loop: true,

                        autoplay: true,

                        animationData: animationData
                    }});

                </script>

            </body>
            </html>
            """

            self.animation.setHtml(
                html,
                QUrl.fromLocalFile(
                    str(assets) + "/"
                )
            )

        else:

            self.animation.setHtml("""
                <html>
                <body style="
                    background: transparent;
                    color: #ff5555;
                    font-family: Segoe UI;
                    text-align: center;
                ">
                    <p>Lottie files missing</p>
                </body>
                </html>
            """)

        # =====================
        # Status
        # =====================

        self.status = QLabel(
            "Initializing application..."
        )

        self.status.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        # =====================
        # Add Widgets
        # =====================

        layout.addWidget(
            logo,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(
            title,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(
            subtitle,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        layout.addSpacing(10)

        layout.addWidget(
            self.animation,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(
            self.status,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

    # =====================
    # Update Status
    # =====================

    def set_status(self, text):
        self.status.setText(text)
"""
Cinematic Loading Page — KPIT Automotive Signal Analyzer

Full-screen dark gradient with pulsating KPIT green glow on logo,
tool name, slogan, about section, animated progress bar,
and smooth status text transitions.
Uses pure Qt animations (no Lottie / WebEngine dependency).
"""

from pathlib import Path
from resource_utils import resource_path

from PyQt6.QtCore import (
    Qt, QPropertyAnimation, QEasingCurve,
    QSequentialAnimationGroup, QTimer, pyqtProperty
)
from PyQt6.QtGui import (
    QFont, QPixmap, QColor, QPainter,
    QLinearGradient, QPalette
)
from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QGraphicsDropShadowEffect, QGraphicsOpacityEffect,
    QProgressBar, QFrame, QSizePolicy
)


class GlowEffect(QGraphicsDropShadowEffect):
    """
    A drop-shadow effect whose blur radius can be
    animated via QPropertyAnimation for the glow pulse.
    """

    def __init__(self, color: QColor, parent=None):
        super().__init__(parent)
        self.setColor(color)
        self.setOffset(0, 0)
        self.setBlurRadius(30)


class LoadingPage(QWidget):

    def __init__(self):
        super().__init__()
        self.setObjectName("loadingPage")

        # =====================
        # Main Layout
        # =====================

        layout = QVBoxLayout(self)
        layout.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)

        # Spacer top
        layout.addStretch(3)

        # =====================
        # Logo with Glow
        # =====================

        self.logo_label = QLabel()
        self.logo_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        logo_path = resource_path("GUI/assets/kpit_logo.jpg")
        if logo_path.exists():
            pixmap = QPixmap(str(logo_path)).scaledToWidth(
                200,
                Qt.TransformationMode.SmoothTransformation
            )
            self.logo_label.setPixmap(pixmap)

        # Pulsating green glow effect
        self.glow = GlowEffect(
            QColor(118, 212, 53, 120)
        )
        self.logo_label.setGraphicsEffect(self.glow)

        # Animate the glow blur radius
        self._glow_anim = QPropertyAnimation(
            self.glow, b"blurRadius"
        )
        self._glow_anim.setDuration(1800)
        self._glow_anim.setStartValue(20)
        self._glow_anim.setEndValue(60)
        self._glow_anim.setEasingCurve(
            QEasingCurve.Type.InOutSine
        )

        self._glow_group = QSequentialAnimationGroup()
        self._glow_group.addAnimation(self._glow_anim)

        # Reverse animation
        self._glow_anim_reverse = QPropertyAnimation(
            self.glow, b"blurRadius"
        )
        self._glow_anim_reverse.setDuration(1800)
        self._glow_anim_reverse.setStartValue(60)
        self._glow_anim_reverse.setEndValue(20)
        self._glow_anim_reverse.setEasingCurve(
            QEasingCurve.Type.InOutSine
        )
        self._glow_group.addAnimation(self._glow_anim_reverse)
        self._glow_group.setLoopCount(-1)  # Loop forever
        self._glow_group.start()

        layout.addWidget(
            self.logo_label,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        layout.addSpacing(28)

        # =====================
        # Tool Name (Title)
        # =====================

        title = QLabel(
            "AUTOMOTIVE SIGNAL ANALYZER\n"
            "AND TRACE DECODING SOFTWARE"
        )
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setObjectName("loadingTitle")
        title.setFont(
            QFont("Segoe UI", 18, QFont.Weight.Bold)
        )
        title.setStyleSheet("""
            QLabel#loadingTitle {
                color: #E8EDF4;
                letter-spacing: 4px;
                padding: 0 20px;
            }
        """)

        layout.addWidget(
            title,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        layout.addSpacing(10)

        # =====================
        # Slogan
        # =====================

        slogan = QLabel(
            "Making Vehicle Communication Visible."
        )
        slogan.setAlignment(Qt.AlignmentFlag.AlignCenter)
        slogan.setObjectName("sloganLabel")

        layout.addWidget(
            slogan,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        layout.addSpacing(24)

        # =====================
        # About Card
        # =====================

        about_card = QFrame()
        about_card.setObjectName("aboutCard")
        about_card.setFixedWidth(560)

        about_layout = QVBoxLayout(about_card)
        about_layout.setContentsMargins(24, 18, 24, 18)
        about_layout.setSpacing(8)

        about_header = QLabel("ABOUT")
        about_header.setAlignment(
            Qt.AlignmentFlag.AlignLeft
        )
        about_header.setStyleSheet(
            "color: #76D435; font-size: 8pt; "
            "font-weight: 700; letter-spacing: 2px;"
        )

        about_text = QLabel(
            "Developed by KPIT, this tool is designed to simplify the "
            "analysis of automotive communication data. It helps engineers "
            "decode and analyze CAN and LIN signals and trace files, "
            "transforming raw vehicle data into meaningful information "
            "and supporting efficient testing workflows."
        )
        about_text.setObjectName("aboutText")
        about_text.setWordWrap(True)
        about_text.setAlignment(
            Qt.AlignmentFlag.AlignLeft
        )

        about_layout.addWidget(about_header)
        about_layout.addWidget(about_text)

        layout.addWidget(
            about_card,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        layout.addSpacing(36)

        # =====================
        # Progress Bar
        # =====================

        progress_container = QWidget()
        progress_container.setFixedWidth(420)
        progress_layout = QVBoxLayout(progress_container)
        progress_layout.setContentsMargins(0, 0, 0, 0)
        progress_layout.setSpacing(12)

        self.progress_bar = QProgressBar()
        self.progress_bar.setObjectName("loadingProgress")
        self.progress_bar.setFixedHeight(4)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setStyleSheet("""
            QProgressBar#loadingProgress {
                background: #1A2230;
                border: none;
                border-radius: 2px;
            }
            QProgressBar#loadingProgress::chunk {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #5BA828,
                    stop:0.5 #76D435,
                    stop:1 #9AE85C
                );
                border-radius: 2px;
            }
        """)

        progress_layout.addWidget(self.progress_bar)

        # =====================
        # Status Text
        # =====================

        self.status = QLabel("Initializing application...")
        self.status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status.setObjectName("loadingStatus")
        self.status.setStyleSheet("""
            QLabel#loadingStatus {
                color: #5A6B80;
                font-size: 9pt;
                letter-spacing: 1px;
            }
        """)

        # Opacity effect for smooth fade
        self._status_opacity = QGraphicsOpacityEffect()
        self._status_opacity.setOpacity(1.0)
        self.status.setGraphicsEffect(self._status_opacity)

        progress_layout.addWidget(
            self.status,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(
            progress_container,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        layout.addStretch(2)

        # =====================
        # Footer — KPIT + Version
        # =====================

        footer_container = QWidget()
        footer_layout = QVBoxLayout(footer_container)
        footer_layout.setContentsMargins(0, 0, 0, 20)
        footer_layout.setSpacing(4)
        footer_layout.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        # KPIT branding line
        footer_brand = QLabel("KPIT Technologies")
        footer_brand.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        footer_brand.setStyleSheet(
            "color: #2A3545; font-size: 9pt; "
            "font-weight: 600; letter-spacing: 1.5px;"
        )

        # Thin separator dot
        footer_version = QLabel("Version 1.0")
        footer_version.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        footer_version.setStyleSheet(
            "color: #1E2A38; font-size: 8pt; "
            "letter-spacing: 1px;"
        )

        footer_layout.addWidget(footer_brand)
        footer_layout.addWidget(footer_version)

        layout.addWidget(
            footer_container,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        # =====================
        # Progress Animation
        # =====================

        self._progress_value = 0
        self._progress_timer = QTimer(self)
        self._progress_timer.setInterval(50)
        self._progress_timer.timeout.connect(
            self._advance_progress
        )
        self._progress_timer.start()

    # =====================
    # Progress Control
    # =====================

    def _advance_progress(self):
        """Smoothly advance the progress bar."""
        if self._progress_value >= 100:
            self._progress_timer.stop()
            return

        # Slow down as we approach 90% (waits for real completion)
        if self._progress_value < 20:
            self._progress_value += 1.2
        elif self._progress_value < 60:
            self._progress_value += 0.8
        elif self._progress_value < 85:
            self._progress_value += 0.4
        else:
            self._progress_value += 0.15

        self.progress_bar.setValue(
            int(min(self._progress_value, 95))
        )

    def complete_progress(self):
        """Snap progress to 100% when loading is done."""
        self._progress_value = 100
        self.progress_bar.setValue(100)
        self._progress_timer.stop()

    # =====================
    # Update Status
    # =====================

    def set_status(self, text):
        """Update status text with a subtle fade."""
        # Fade out
        fade_out = QPropertyAnimation(
            self._status_opacity, b"opacity"
        )
        fade_out.setDuration(150)
        fade_out.setStartValue(1.0)
        fade_out.setEndValue(0.0)

        def _update_and_fade_in():
            self.status.setText(text)
            fade_in = QPropertyAnimation(
                self._status_opacity, b"opacity"
            )
            fade_in.setDuration(250)
            fade_in.setStartValue(0.0)
            fade_in.setEndValue(1.0)
            fade_in.start()
            # Keep reference alive
            self._fade_in_anim = fade_in

        fade_out.finished.connect(_update_and_fade_in)
        fade_out.start()
        # Keep reference alive
        self._fade_out_anim = fade_out
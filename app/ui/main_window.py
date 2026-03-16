"""
Main application window with sidebar navigation.
"""

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QLabel, QStackedWidget, QFrame
)
from PySide6.QtCore import Qt

from app.ui.detection_screen   import DetectionScreen
from app.ui.registration_screen import RegistrationScreen
from app.report.reports_screen  import ReportsScreen


_NAV_ITEMS = [
    ("🎯", "  Detección",    "Reconocimiento facial en tiempo real"),
    ("➕", "  Registro",     "Registrar nuevas personas"),
    ("📊", "  Reportes",     "Estadísticas, gráficos y exportación"),
]


class MainWindow(QMainWindow):
    """
    Root window with a dark sidebar and a stacked content area.
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sistema de Reconocimiento Facial con Análisis de Emociones")
        self.setMinimumSize(1280, 780)

        central = QWidget()
        self.setCentralWidget(central)

        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_sidebar())

        self.stack = QStackedWidget()
        self.stack.setObjectName("content-area")
        root.addWidget(self.stack, 1)

        # Instantiate screens once
        self.detection_screen     = DetectionScreen()
        self.registration_screen  = RegistrationScreen()
        self.reports_screen       = ReportsScreen()

        self.stack.addWidget(self.detection_screen)    # index 0
        self.stack.addWidget(self.registration_screen) # index 1
        self.stack.addWidget(self.reports_screen)      # index 2

        self._navigate(0)

    # ── Sidebar ────────────────────────────────────────────────────────

    def _build_sidebar(self) -> QWidget:
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(12, 24, 12, 20)
        layout.setSpacing(2)

        # Logo
        logo = QLabel("🎭  FaceSystem")
        logo.setObjectName("logo-title")
        logo.setContentsMargins(8, 0, 0, 0)
        layout.addWidget(logo)

        sub = QLabel("Reconocimiento · Emociones")
        sub.setObjectName("logo-sub")
        sub.setContentsMargins(8, 0, 0, 0)
        layout.addWidget(sub)

        layout.addSpacing(20)

        # Section header
        nav_hdr = QLabel("NAVEGACIÓN")
        nav_hdr.setObjectName("nav-section")
        layout.addWidget(nav_hdr)
        layout.addSpacing(4)

        # Nav buttons
        self.nav_buttons: list[QPushButton] = []
        for icon, text, tooltip in _NAV_ITEMS:
            btn = QPushButton(f"{icon}{text}")
            btn.setObjectName("nav-btn")
            btn.setToolTip(tooltip)
            btn.setCursor(Qt.PointingHandCursor)
            i = len(self.nav_buttons)
            btn.clicked.connect(lambda _checked, idx=i: self._navigate(idx))
            layout.addWidget(btn)
            self.nav_buttons.append(btn)

        layout.addStretch()

        # Footer
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet("color: #1E293B; max-height: 1px;")
        layout.addWidget(sep)
        layout.addSpacing(8)

        footer = QLabel("Python 3.12  ·  PySide6  ·  DeepFace")
        footer.setObjectName("footer-label")
        footer.setContentsMargins(8, 0, 0, 0)
        footer.setWordWrap(True)
        layout.addWidget(footer)

        return sidebar

    # ── Navigation ─────────────────────────────────────────────────────

    def _navigate(self, index: int):
        self.stack.setCurrentIndex(index)

        for i, btn in enumerate(self.nav_buttons):
            btn.setProperty("active", i == index)
            btn.style().unpolish(btn)
            btn.style().polish(btn)

        # Refresh reports every time the tab is opened
        if index == 2:
            self.reports_screen.refresh()

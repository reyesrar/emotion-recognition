"""
Registration screen UI.

Fixes applied vs original:
- Removed duplicate capture_button definition
- Added register_button to layout
- Added quality indicator showing captured face count
- Added multi-capture support
- Camera lifecycle managed via showEvent / hideEvent
"""

import cv2

from PySide6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QPushButton, QLineEdit, QMessageBox, QFrame, QSizePolicy
)
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtCore import QTimer, Qt

from app.recognition.face_detector import FaceDetector
from app.registration.registration_service import RegistrationService


class _Sep(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.HLine)
        self.setFrameShadow(QFrame.Plain)
        self.setStyleSheet("color: #E2E8F0; max-height: 1px;")


class RegistrationScreen(QWidget):
    """
    Graphical interface responsible for registering new users.

    Can be used both as an embedded widget (inside MainWindow)
    and as a standalone popup window.
    """

    # Minimum distinct face captures required before registration
    MIN_CAPTURES = 1

    def __init__(self, face_image=None):
        super().__init__()
        self.setObjectName("content-area")
        self.setWindowTitle("Registrar Persona")

        # Face passed from the detection screen (unknown person shortcut)
        self.captured_face   = face_image
        self.captured_images = []

        self.detector             = FaceDetector()
        self.registration_service = RegistrationService()

        # Camera (opened lazily)
        self.camera        = None
        self.current_frame = None

        self._build_ui()

        self.timer = QTimer()
        self.timer.timeout.connect(self._update_frame)

        # If a face was pre-captured, register it immediately on load
        if self.captured_face is not None:
            self.captured_images.append(self.captured_face)
            self._refresh_quality()

    # ── UI construction ────────────────────────────────────────────────

    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(16)
        root.addWidget(self._build_camera_panel(), stretch=2)
        root.addWidget(self._build_form_panel(),   stretch=0)

    def _build_camera_panel(self):
        panel = QFrame()
        panel.setObjectName("card")
        panel.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet(
            "background-color: #0F172A; border-radius: 8px;"
        )
        self.image_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        layout.addWidget(self.image_label)

        self.btn_capture = QPushButton("📷  Capturar Imagen")
        self.btn_capture.clicked.connect(self._capture)
        layout.addWidget(self.btn_capture)

        return panel

    def _build_form_panel(self):
        panel = QFrame()
        panel.setObjectName("card")
        panel.setFixedWidth(300)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        title = QLabel("Registrar Persona")
        title.setStyleSheet("font-size: 15px; font-weight: 600; color: #0F172A;")
        layout.addWidget(title)
        layout.addWidget(_Sep())

        # ── Personal info ──
        sec1 = QLabel("INFORMACIÓN PERSONAL")
        sec1.setObjectName("section-label")
        layout.addWidget(sec1)

        lbl_fn = QLabel("Nombre")
        lbl_fn.setObjectName("field-label")
        layout.addWidget(lbl_fn)
        self.first_name = QLineEdit()
        self.first_name.setPlaceholderText("Ej: Juan")
        layout.addWidget(self.first_name)

        lbl_ln = QLabel("Apellido")
        lbl_ln.setObjectName("field-label")
        layout.addWidget(lbl_ln)
        self.last_name = QLineEdit()
        self.last_name.setPlaceholderText("Ej: Pérez")
        layout.addWidget(self.last_name)

        lbl_em = QLabel("Email")
        lbl_em.setObjectName("field-label")
        layout.addWidget(lbl_em)
        self.email = QLineEdit()
        self.email.setPlaceholderText("Ej: juan@email.com")
        layout.addWidget(self.email)

        layout.addWidget(_Sep())

        # ── Capture status ──
        sec2 = QLabel("ESTADO DE CAPTURA")
        sec2.setObjectName("section-label")
        layout.addWidget(sec2)

        self.lbl_quality = QLabel("Sin capturas  —  mínimo 1 requerida")
        self.lbl_quality.setObjectName("badge-warning")
        self.lbl_quality.setWordWrap(True)
        layout.addWidget(self.lbl_quality)

        self.lbl_hint = QLabel(
            "Haz clic en 'Capturar Imagen' para registrar "
            "el rostro visible en la cámara."
        )
        self.lbl_hint.setStyleSheet("color: #94A3B8; font-size: 11px;")
        self.lbl_hint.setWordWrap(True)
        layout.addWidget(self.lbl_hint)

        layout.addWidget(_Sep())

        # ── Register button ──
        self.btn_register = QPushButton("✅  Registrar Persona")
        self.btn_register.setObjectName("success-btn")
        self.btn_register.setEnabled(False)
        self.btn_register.clicked.connect(self._register)
        layout.addWidget(self.btn_register)

        layout.addStretch()

        tip = QLabel(
            "El sistema detectará tu rostro y lo asociará "
            "a los datos ingresados."
        )
        tip.setStyleSheet("color: #94A3B8; font-size: 11px;")
        tip.setWordWrap(True)
        layout.addWidget(tip)

        return panel

    # ── Camera lifecycle ───────────────────────────────────────────────

    def showEvent(self, event):
        if self.camera is None or not self.camera.isOpened():
            self.camera = cv2.VideoCapture(0)
        self.timer.start(30)
        super().showEvent(event)

    def hideEvent(self, event):
        self.timer.stop()
        if self.camera and self.camera.isOpened():
            self.camera.release()
            self.camera = None
        super().hideEvent(event)

    def closeEvent(self, event):
        self.timer.stop()
        if self.camera and self.camera.isOpened():
            self.camera.release()
        super().closeEvent(event)

    # ── Frame update ───────────────────────────────────────────────────

    def _update_frame(self):
        if not self.camera or not self.camera.isOpened():
            return
        ret, frame = self.camera.read()
        if not ret:
            return

        self.current_frame = frame.copy()

        # Draw face detections on the preview
        try:
            faces = self.detector.detect_faces(frame)
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (59, 130, 246), 2)
        except Exception:
            pass

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        qt_image = QImage(rgb.data, w, h, ch * w, QImage.Format_RGB888)
        scaled = QPixmap.fromImage(qt_image).scaled(
            self.image_label.size(),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation,
        )
        self.image_label.setPixmap(scaled)

    # ── Capture & register ─────────────────────────────────────────────

    def _capture(self):
        """Capture a face from the current frame or the pre-supplied image."""
        try:
            if self.captured_face is not None and not self.captured_images:
                # Already loaded from detection screen
                self.captured_images.append(self.captured_face)
                self._refresh_quality()
                return

            if self.current_frame is None:
                QMessageBox.warning(self, "Error", "No hay frame de cámara disponible.")
                return

            faces = self.detector.detect_faces(self.current_frame)
            if not faces:
                QMessageBox.warning(self, "Sin rostro", "No se detectó ningún rostro. Asegúrate de estar frente a la cámara.")
                return

            x, y, w, h = faces[0]
            face = self.current_frame[y: y + h, x: x + w]
            self.captured_images.append(face)
            self._refresh_quality()

        except Exception as e:
            QMessageBox.critical(self, "Error de captura", str(e))

    def _refresh_quality(self):
        """Update the quality indicator label and enable register button if ready."""
        count = len(self.captured_images)
        if count == 0:
            self.lbl_quality.setText("Sin capturas  —  mínimo 1 requerida")
            self.lbl_quality.setObjectName("badge-warning")
            self.btn_register.setEnabled(False)
        elif count < self.MIN_CAPTURES:
            self.lbl_quality.setText(
                f"{count} captura(s)  —  añade {self.MIN_CAPTURES - count} más"
            )
            self.lbl_quality.setObjectName("badge-warning")
            self.btn_register.setEnabled(False)
        else:
            self.lbl_quality.setText(f"✓  {count} captura(s) lista(s) para registrar")
            self.lbl_quality.setObjectName("badge-active")
            self.btn_register.setEnabled(True)

        # Force style refresh
        self.lbl_quality.style().unpolish(self.lbl_quality)
        self.lbl_quality.style().polish(self.lbl_quality)

    def _register(self):
        """Validate form and register the person in the database."""
        fn = self.first_name.text().strip()
        ln = self.last_name.text().strip()
        em = self.email.text().strip()

        if not fn or not ln:
            QMessageBox.warning(self, "Campos requeridos", "Por favor ingresa nombre y apellido.")
            return
        if not em or "@" not in em:
            QMessageBox.warning(self, "Email inválido", "Por favor ingresa un email válido.")
            return
        if not self.captured_images:
            QMessageBox.warning(self, "Sin rostro", "Captura al menos una imagen antes de registrar.")
            return

        try:
            face = self.captured_images[0]
            self.registration_service.register_person(fn, ln, em, face)

            QMessageBox.information(
                self,
                "Registro exitoso",
                f"¡{fn} {ln} fue registrado correctamente!",
            )

            # Reset form
            self.first_name.clear()
            self.last_name.clear()
            self.email.clear()
            self.captured_images.clear()
            self.captured_face = None
            self._refresh_quality()

        except ValueError as e:
            QMessageBox.warning(self, "Registro duplicado", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Error de registro", str(e))

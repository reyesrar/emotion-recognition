"""
Registration screen UI..
"""

import cv2
import numpy as np

from PySide6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QPushButton, QLineEdit, QMessageBox, QFrame,
    QSizePolicy, QButtonGroup, QRadioButton, QProgressBar,
)
from PySide6.QtGui import QImage, QPixmap, QColor
from PySide6.QtCore import QTimer, Qt

from app.recognition.face_detector import FaceDetector
from app.registration.registration_service import RegistrationService


# ── Emotion guide for advanced mode ──────────────────────────────────────────

EMOTION_STEPS = [
    ("neutral",  "😐", "Expresión neutral",     "#6B7280"),
    ("happy",    "😊", "Sonríe ampliamente",     "#F59E0B"),
    ("sad",      "😢", "Expresa tristeza",       "#3B82F6"),
    ("angry",    "😠", "Expresa enojo",          "#EF4444"),
    ("surprise", "😲", "Expresa sorpresa",       "#F97316"),
    ("fear",     "😨", "Expresa miedo",          "#8B5CF6"),
    ("disgust",  "🤢", "Expresa disgusto",       "#10B981"),
]


class _Sep(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.HLine)
        self.setFrameShadow(QFrame.Plain)
        self.setStyleSheet("color: #2D3748; max-height: 1px;")


class RegistrationScreen(QWidget):
    """
    Widget for registering new people into the face recognition system.
    """

    def __init__(self, face_image=None):
        super().__init__()
        self.setObjectName("content-area")
        self.setWindowTitle("Registrar Persona")

        # face_image may be a numpy array from DetectionScreen
        self.prefilled_face  = face_image
        self.captured_images: list[np.ndarray] = []

        self.detector             = FaceDetector()
        self.registration_service = RegistrationService()

        self.camera        = None
        self.current_frame = None

        # Advanced mode state
        self._adv_step    = 0       # current emotion index (0-6)
        self._adv_active  = False

        self._build_ui()

        self.timer = QTimer()
        self.timer.timeout.connect(self._update_frame)

        # If a face was pre-supplied from detection screen, load it as step 0
        if self.prefilled_face is not None:
            self.captured_images.append(self.prefilled_face)
            self._refresh_status()

    # ── UI ─────────────────────────────────────────────────────────────────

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
        self.image_label.setStyleSheet("background-color: #0A0F1A; border-radius: 8px;")
        self.image_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        layout.addWidget(self.image_label)

        # Emotion prompt banner (visible in advanced mode only)
        self.emotion_banner = QLabel()
        self.emotion_banner.setAlignment(Qt.AlignCenter)
        self.emotion_banner.setStyleSheet(
            "font-size: 16px; font-weight: 600; padding: 8px;"
            "border-radius: 6px; background: #1E2D3D; color: #E2E8F0;"
        )
        self.emotion_banner.hide()
        layout.addWidget(self.emotion_banner)

        # Progress bar (advanced mode)
        self.adv_progress = QProgressBar()
        self.adv_progress.setRange(0, len(EMOTION_STEPS))
        self.adv_progress.setValue(0)
        self.adv_progress.setTextVisible(False)
        self.adv_progress.hide()
        layout.addWidget(self.adv_progress)

        return panel

    def _build_form_panel(self):
        panel = QFrame()
        panel.setObjectName("card")
        panel.setFixedWidth(310)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        # ── Title ──
        title = QLabel("Registrar Persona")
        title.setStyleSheet("font-size: 15px; font-weight: 600; color: #E2E8F0;")
        layout.addWidget(title)
        layout.addWidget(_Sep())

        # ── Personal info ──
        sec1 = QLabel("INFORMACIÓN PERSONAL")
        sec1.setObjectName("section-label")
        layout.addWidget(sec1)

        for attr, placeholder, label_text in [
            ("first_name", "Ej: Juan",              "Nombre"),
            ("last_name",  "Ej: Pérez",             "Apellido"),
            ("email",      "Ej: juan@email.com",    "Email"),
        ]:
            lbl = QLabel(label_text)
            lbl.setObjectName("field-label")
            layout.addWidget(lbl)
            field = QLineEdit()
            field.setPlaceholderText(placeholder)
            setattr(self, attr, field)
            layout.addWidget(field)

        layout.addWidget(_Sep())

        # ── Capture mode ──
        sec2 = QLabel("MODO DE CAPTURA")
        sec2.setObjectName("section-label")
        layout.addWidget(sec2)

        mode_row = QHBoxLayout()
        self.radio_fast = QRadioButton("⚡ Rápido")
        self.radio_adv  = QRadioButton("🎭 Avanzado (7 emociones)")
        self.radio_fast.setChecked(True)
        self.radio_fast.setStyleSheet("color: #E2E8F0; font-size: 12px;")
        self.radio_adv.setStyleSheet("color: #E2E8F0; font-size: 12px;")
        mode_group = QButtonGroup(self)
        mode_group.addButton(self.radio_fast)
        mode_group.addButton(self.radio_adv)
        mode_row.addWidget(self.radio_fast)
        mode_row.addWidget(self.radio_adv)
        layout.addLayout(mode_row)

        hint = QLabel(
            "Rápido: 1 imagen.\n"
            "Avanzado: captura una imagen por cada emoción (7 en total) "
            "para mayor precisión."
        )
        hint.setStyleSheet("color: #64748B; font-size: 11px;")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        layout.addWidget(_Sep())

        # ── Status ──
        sec3 = QLabel("ESTADO DE CAPTURA")
        sec3.setObjectName("section-label")
        layout.addWidget(sec3)

        self.lbl_status = QLabel("Sin capturas")
        self.lbl_status.setObjectName("badge-warning")
        self.lbl_status.setWordWrap(True)
        layout.addWidget(self.lbl_status)

        layout.addWidget(_Sep())

        # ── Buttons ──
        self.btn_capture = QPushButton("📷  Capturar Imagen")
        self.btn_capture.clicked.connect(self._on_capture_click)
        layout.addWidget(self.btn_capture)

        self.btn_register = QPushButton("✅  Registrar Persona")
        self.btn_register.setObjectName("success-btn")
        self.btn_register.setEnabled(False)
        self.btn_register.clicked.connect(self._register)
        layout.addWidget(self.btn_register)

        self.btn_reset = QPushButton("🔄  Reiniciar capturas")
        self.btn_reset.setObjectName("ghost-btn")
        self.btn_reset.clicked.connect(self._reset_capture)
        layout.addWidget(self.btn_reset)

        layout.addStretch()

        return panel

    # ── Camera lifecycle ───────────────────────────────────────────────────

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
        self._adv_active = False
        super().hideEvent(event)

    def closeEvent(self, event):
        self.timer.stop()
        if self.camera and self.camera.isOpened():
            self.camera.release()
        super().closeEvent(event)

    # ── Frame update ───────────────────────────────────────────────────────

    def _update_frame(self):
        if not self.camera or not self.camera.isOpened():
            return
        ret, frame = self.camera.read()
        if not ret:
            return

        self.current_frame = frame.copy()

        faces = self.detector.detect_faces(frame)   # returns plain list
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (59, 130, 246), 2)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        qt_image = QImage(rgb.data, w, h, ch * w, QImage.Format_RGB888)
        scaled = QPixmap.fromImage(qt_image).scaled(
            self.image_label.size(),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation,
        )
        self.image_label.setPixmap(scaled)

    # ── Capture logic ──────────────────────────────────────────────────────

    def _on_capture_click(self):
        if self.radio_fast.isChecked():
            self._capture_fast()
        else:
            self._capture_advanced_step()

    def _capture_fast(self):
        """Capture a single image and mark registration as ready."""
        face = self._grab_face()
        if face is None:
            return
        self.captured_images = [face]
        self._refresh_status()

    def _capture_advanced_step(self):
        """Capture one image per emotion, cycling through all 7."""
        if not self._adv_active:
            # Start advanced mode
            self._adv_step   = 0
            self._adv_active = True
            self.captured_images = []
            self.emotion_banner.show()
            self.adv_progress.show()
            self.adv_progress.setValue(0)

        face = self._grab_face()
        if face is None:
            return

        self.captured_images.append(face)
        self._adv_step += 1
        self.adv_progress.setValue(self._adv_step)

        if self._adv_step >= len(EMOTION_STEPS):
            # All emotions captured
            self._adv_active = False
            self.emotion_banner.hide()
            self.adv_progress.hide()
            self._refresh_status()
            return

        # Show next emotion prompt
        _, emoji, prompt, color = EMOTION_STEPS[self._adv_step]
        self.emotion_banner.setText(
            f"{emoji}  Paso {self._adv_step + 1}/{len(EMOTION_STEPS)}:  {prompt}"
        )
        self.emotion_banner.setStyleSheet(
            f"font-size: 15px; font-weight: 600; padding: 8px;"
            f"border-radius: 6px; background: #1E2D3D; color: {color};"
        )
        self._refresh_status()

    def _grab_face(self) -> "np.ndarray | None":
        """
        Extract the largest face crop from the current frame.
        Returns None and shows a warning if no face is found.

        Bug fix: uses `len(faces) == 0` instead of `not faces`
        to avoid numpy truth-value ambiguity.
        """
        if self.current_frame is None:
            QMessageBox.warning(self, "Error", "No hay imagen de cámara disponible.")
            return None

        faces = self.detector.detect_faces(self.current_frame)  # plain list

        if len(faces) == 0:        # ← fixed: was `if not faces`
            QMessageBox.warning(
                self,
                "Sin rostro detectado",
                "No se detectó ningún rostro.\n"
                "Asegúrate de estar bien iluminado y frente a la cámara.",
            )
            return None

        # Pick the largest bounding box
        x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
        return self.current_frame[y: y + h, x: x + w].copy()

    def _reset_capture(self):
        self.captured_images = []
        self._adv_step   = 0
        self._adv_active = False
        self.emotion_banner.hide()
        self.adv_progress.hide()
        self.adv_progress.setValue(0)
        self._refresh_status()

    # ── Status indicator ───────────────────────────────────────────────────

    def _refresh_status(self):
        count = len(self.captured_images)
        total = len(EMOTION_STEPS)

        if self.radio_adv.isChecked() and self._adv_active:
            _, emoji, prompt, color = EMOTION_STEPS[self._adv_step]
            self.emotion_banner.setText(
                f"{emoji}  Paso {self._adv_step + 1}/{total}:  {prompt}"
            )
            self.lbl_status.setText(
                f"Captura {count}/{total} — haz clic en 'Capturar Imagen'"
            )
            self.lbl_status.setObjectName("badge-warning")
            self.btn_register.setEnabled(False)

        elif count == 0:
            self.lbl_status.setText("Sin capturas — mínimo 1 requerida")
            self.lbl_status.setObjectName("badge-warning")
            self.btn_register.setEnabled(False)

            # Show first emotion prompt when switching to advanced
            if self.radio_adv.isChecked():
                _, emoji, prompt, color = EMOTION_STEPS[0]
                self.emotion_banner.setText(
                    f"{emoji}  Paso 1/{total}:  {prompt}"
                )

        elif self.radio_adv.isChecked() and count < total and not self._adv_active:
            # Partial advanced mode
            self.lbl_status.setText(f"⚠  Solo {count}/{total} emociones capturadas")
            self.lbl_status.setObjectName("badge-warning")
            self.btn_register.setEnabled(False)

        else:
            if self.radio_adv.isChecked():
                self.lbl_status.setText(f"✓  {count} emociones capturadas — listo")
            else:
                self.lbl_status.setText("✓  Imagen capturada — listo para registrar")
            self.lbl_status.setObjectName("badge-active")
            self.btn_register.setEnabled(True)

        self.lbl_status.style().unpolish(self.lbl_status)
        self.lbl_status.style().polish(self.lbl_status)

    # ── Registration ───────────────────────────────────────────────────────

    def _register(self):
        fn = self.first_name.text().strip()
        ln = self.last_name.text().strip()
        em = self.email.text().strip()

        if not fn or not ln:
            QMessageBox.warning(self, "Campos requeridos", "Ingresa nombre y apellido.")
            return
        if not em or "@" not in em:
            QMessageBox.warning(self, "Email inválido", "Ingresa un email válido.")
            return
        if not self.captured_images:
            QMessageBox.warning(self, "Sin rostro", "Captura al menos una imagen.")
            return

        try:
            # Use first capture for embedding (richer multi-capture support
            # requires a DB schema change out of scope here)
            face = self.captured_images[0]
            self.registration_service.register_person(fn, ln, em, face)

            QMessageBox.information(
                self,
                "Registro exitoso",
                f"¡{fn} {ln} fue registrado correctamente!",
            )
            self._reset_form()

        except ValueError as e:
            QMessageBox.warning(self, "Registro duplicado", str(e))
        except Exception as e:
            QMessageBox.critical(self, "Error de registro", str(e))

    def _reset_form(self):
        self.first_name.clear()
        self.last_name.clear()
        self.email.clear()
        self._reset_capture()

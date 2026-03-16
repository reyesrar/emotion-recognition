"""
Real-time detection screen.
"""

from datetime import datetime

import cv2

from PySide6.QtWidgets import (
    QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QFrame, QProgressBar, QSizePolicy
)
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtCore import QTimer, Qt

from app.database.db_manager import DatabaseManager
from app.services.recognition_service import RecognitionService


EMOTION_EMOJIS = {
    "happy":    "😊",
    "sad":      "😢",
    "angry":    "😠",
    "surprise": "😲",
    "neutral":  "😐",
    "fear":     "😨",
    "disgust":  "🤢",
    "unknown":  "❓",
}

OVERLAY_COLOR_KNOWN   = (34, 197, 94)
OVERLAY_COLOR_UNKNOWN = (251, 146, 60)


class _Sep(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.HLine)
        self.setFrameShadow(QFrame.Plain)
        self.setStyleSheet("color: #E2E8F0; max-height: 1px;")


class DetectionScreen(QWidget):
    """
    Main screen for real-time face detection, recognition and emotion analysis.
    """

    def __init__(self):
        super().__init__()
        self.setObjectName("content-area")

        self.db = DatabaseManager()
        self.db.connect()
        self.recognition_service = RecognitionService(self.db)

        self.camera = None
        self.detecting = False
        self.unknown_face = None

        self._build_ui()

        self.timer = QTimer()
        self.timer.timeout.connect(self._update_frame)

    def _build_ui(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(20, 20, 20, 20)
        root.setSpacing(16)
        root.addWidget(self._build_camera_panel(), stretch=3)
        root.addWidget(self._build_info_panel(), stretch=0)

    def _build_camera_panel(self):
        panel = QFrame()
        panel.setObjectName("card")
        panel.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("background-color: #0F172A; border-radius: 8px;")
        self.image_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        layout.addWidget(self.image_label)

        self.status_badge = QLabel("● Detección inactiva")
        self.status_badge.setObjectName("badge-inactive")
        self.status_badge.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_badge, alignment=Qt.AlignHCenter)

        return panel

    def _build_info_panel(self):
        panel = QFrame()
        panel.setObjectName("card")
        panel.setFixedWidth(280)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        title = QLabel("Panel de Detección")
        title.setStyleSheet("font-size: 15px; font-weight: 600; color: #0534a1;")
        layout.addWidget(title)
        layout.addWidget(_Sep())

        sec1 = QLabel("PERSONA DETECTADA")
        sec1.setObjectName("section-label")
        layout.addWidget(sec1)

        self.lbl_name = QLabel("—")
        self.lbl_name.setObjectName("detected-name")
        self.lbl_name.setWordWrap(True)
        layout.addWidget(self.lbl_name)

        self.lbl_time = QLabel("Sin detección reciente")
        self.lbl_time.setObjectName("detected-time")
        layout.addWidget(self.lbl_time)

        layout.addWidget(_Sep())

        sec2 = QLabel("EMOCIÓN ANALIZADA")
        sec2.setObjectName("section-label")
        layout.addWidget(sec2)

        self.lbl_emotion = QLabel("—")
        self.lbl_emotion.setObjectName("detected-emotion")
        layout.addWidget(self.lbl_emotion)

        self.lbl_conf = QLabel("Confianza: 0%")
        self.lbl_conf.setStyleSheet("font-size: 11px; color: #94A3B8;")
        layout.addWidget(self.lbl_conf)

        self.progress_conf = QProgressBar()
        self.progress_conf.setRange(0, 100)
        self.progress_conf.setValue(0)
        self.progress_conf.setTextVisible(False)
        layout.addWidget(self.progress_conf)

        layout.addWidget(_Sep())

        sec3 = QLabel("CONTROLES")
        sec3.setObjectName("section-label")
        layout.addWidget(sec3)

        self.btn_start = QPushButton("▶  Iniciar Detección")
        self.btn_start.setObjectName("success-btn")
        self.btn_start.clicked.connect(self._start_detection)
        layout.addWidget(self.btn_start)

        self.btn_stop = QPushButton("■  Detener Detección")
        self.btn_stop.setObjectName("stop-btn")
        self.btn_stop.setEnabled(False)
        self.btn_stop.clicked.connect(self._stop_detection)
        layout.addWidget(self.btn_stop)

        self.btn_register = QPushButton("➕  Registrar Desconocido")
        self.btn_register.setObjectName("secondary-btn")
        self.btn_register.setEnabled(False)
        self.btn_register.clicked.connect(self._open_registration)
        layout.addWidget(self.btn_register)

        layout.addStretch()

        tip = QLabel(
            "Tip: inicia la detección y apunta la cámara hacia "
            "una persona registrada."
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

    # ── Frame processing ───────────────────────────────────────────────

    def _update_frame(self):
        if not self.camera or not self.camera.isOpened():
            return
        ret, frame = self.camera.read()
        if not ret:
            return

        self.btn_register.setEnabled(False)
        self.unknown_face = None

        results = self.recognition_service.process_frame(frame) if self.detecting else []

        for r in results:
            x, y, w, h = r["bbox"]
            is_known = r["person_id"] is not None
            color = OVERLAY_COLOR_KNOWN if is_known else OVERLAY_COLOR_UNKNOWN

            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)

            name_str = r["name"] if is_known else "Desconocido"
            emotion  = (r.get("emotion") or "unknown").capitalize()
            conf     = r.get("confidence") or 0.0
            cv2.putText(
                frame,
                f"{name_str}  {emotion} {conf:.0f}%",
                (x, max(y - 10, 14)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6, color, 2, cv2.LINE_AA,
            )

            if not is_known:
                self.unknown_face = r["face"]
                self.btn_register.setEnabled(True)

            self._refresh_info_panel(r)

        self._render_frame(frame)

    def _refresh_info_panel(self, result: dict):
        name    = result.get("name") or "Persona desconocida"
        emotion = result.get("emotion") or "unknown"
        conf    = float(result.get("confidence") or 0.0)
        emoji   = EMOTION_EMOJIS.get(emotion.lower(), "❓")
        now     = datetime.now().strftime("%H:%M:%S  ·  %d/%m/%Y")

        self.lbl_name.setText(name)
        self.lbl_time.setText(f"Última detección: {now}")
        self.lbl_emotion.setText(f"{emoji}  {emotion.capitalize()}")
        self.lbl_conf.setText(f"Confianza: {conf:.1f}%")
        self.progress_conf.setValue(int(conf))

    def _render_frame(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        qt_image = QImage(rgb.data, w, h, ch * w, QImage.Format_RGB888)
        scaled = QPixmap.fromImage(qt_image).scaled(
            self.image_label.size(),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation,
        )
        self.image_label.setPixmap(scaled)

    # ── Handlers ──────────────────────────────────────────────────────

    def _start_detection(self):
        self.detecting = True
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.status_badge.setText("● Detección activa")
        self.status_badge.setObjectName("badge-active")
        self.status_badge.style().unpolish(self.status_badge)
        self.status_badge.style().polish(self.status_badge)

    def _stop_detection(self):
        self.detecting = False
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.btn_register.setEnabled(False)
        self.status_badge.setText("● Detección inactiva")
        self.status_badge.setObjectName("badge-inactive")
        self.status_badge.style().unpolish(self.status_badge)
        self.status_badge.style().polish(self.status_badge)
        self.lbl_name.setText("—")
        self.lbl_time.setText("Sin detección reciente")
        self.lbl_emotion.setText("—")
        self.lbl_conf.setText("Confianza: 0%")
        self.progress_conf.setValue(0)

    def _open_registration(self):
        from app.ui.registration_screen import RegistrationScreen
        self.registration_window = RegistrationScreen(face_image=self.unknown_face)
        self.registration_window.setWindowTitle("Registrar Persona")
        self.registration_window.resize(960, 600)
        self.registration_window.show()

"""
Registration screen UI.
"""

import cv2

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QPushButton,
    QLineEdit,
)

from PySide6.QtGui import QImage, QPixmap
from PySide6.QtCore import QTimer

from app.recognition.face_detector import FaceDetector
from app.registration.registration_service import RegistrationService


class RegistrationScreen(QWidget):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("Register Person")

        self.detector = FaceDetector()
        self.registration_service = RegistrationService()

        self.camera = cv2.VideoCapture(0)

        self.image_label = QLabel()

        self.first_name = QLineEdit()
        self.first_name.setPlaceholderText("First name")

        self.last_name = QLineEdit()
        self.last_name.setPlaceholderText("Last name")

        self.email = QLineEdit()
        self.email.setPlaceholderText("Email")

        self.capture_button = QPushButton("Capture & Register")

        layout = QVBoxLayout()

        layout.addWidget(self.image_label)
        layout.addWidget(self.first_name)
        layout.addWidget(self.last_name)
        layout.addWidget(self.email)
        layout.addWidget(self.capture_button)

        self.setLayout(layout)

        self.capture_button.clicked.connect(self.capture)

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(30)

    def update_frame(self):

        ret, frame = self.camera.read()

        if not ret:
            return

        self.current_frame = frame

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        h, w, ch = rgb.shape
        bytes_per_line = ch * w

        qt_image = QImage(
            rgb.data,
            w,
            h,
            bytes_per_line,
            QImage.Format_RGB888
        )

        self.image_label.setPixmap(QPixmap.fromImage(qt_image))

    def capture(self):

        faces = self.detector.detect_faces(self.current_frame)

        if len(faces) == 0:
            print("No face detected")
            return

        x, y, w, h = faces[0]

        face = self.current_frame[y:y+h, x:x+w]

        self.registration_service.register_person(
            self.first_name.text(),
            self.last_name.text(),
            self.email.text(),
            face
        )

        print("User registered")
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
    QMessageBox
)

from PySide6.QtGui import QImage, QPixmap
from PySide6.QtCore import QTimer

from app.recognition.face_detector import FaceDetector
from app.registration.registration_service import RegistrationService


class RegistrationScreen(QWidget):
    """
    Graphical interface responsible for registering new users.
    """

    def __init__(self, face_image=None):
        """
        Initialize the registration screen.
        """

        super().__init__()

        self.setWindowTitle("Register Person")

        # Face passed from detection screen (unknown person)
        self.captured_face = face_image

        # Initialize services
        self.detector = FaceDetector()
        self.registration_service = RegistrationService()

        # Camera initialization
        self.camera = cv2.VideoCapture(0)

        # UI elements
        self.image_label = QLabel()

        self.first_name = QLineEdit()
        self.first_name.setPlaceholderText("First name")

        self.last_name = QLineEdit()
        self.last_name.setPlaceholderText("Last name")

        self.email = QLineEdit()
        self.email.setPlaceholderText("Email")

        self.capture_button = QPushButton("Capture & Register")
        self.capture_button = QPushButton("Capture Image")
        self.register_button = QPushButton("Register Person")

        self.captured_images = []
        
        # Layout configuration
        layout = QVBoxLayout()
        layout.addWidget(self.image_label)
        layout.addWidget(self.first_name)
        layout.addWidget(self.last_name)
        layout.addWidget(self.email)
        layout.addWidget(self.capture_button)

        self.setLayout(layout)

        # Button connection
        self.capture_button.clicked.connect(self.capture)

        # Timer for updating camera frames
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(30)

        self.current_frame = None

    def update_frame(self):
        """
        Continuously capture frames from the camera and display them in the UI.
        """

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
        """
        Capture a face and attempt to register the user.
        """

        try:

            # If a face was already captured from detection screen
            if self.captured_face is not None:
                face = self.captured_face

            else:

                faces = self.detector.detect_faces(self.current_frame)

                if len(faces) == 0:
                    QMessageBox.warning(self, "Error", "No face detected.")
                    return

                x, y, w, h = faces[0]
                face = self.current_frame[y:y+h, x:x+w]
                self.captured_images.append(face)

            # Register person through service
            self.registration_service.register_person(
                self.first_name.text(),
                self.last_name.text(),
                self.email.text(),
                face
            )

            QMessageBox.information(self, "Success", "User registered successfully.")

        except Exception as e:

            QMessageBox.critical(self, "Registration Error", str(e))
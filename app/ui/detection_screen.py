"""
Real-time detection screen.
"""

import cv2

from PySide6.QtWidgets import QWidget, QLabel, QPushButton, QVBoxLayout
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtCore import QTimer

from app.database.db_manager import DatabaseManager
from app.services.recognition_service import RecognitionService
from app.ui.registration_screen import RegistrationScreen


class DetectionScreen(QWidget):
    """
    Main screen for real-time face detection and recognition.
    """
    def __init__(self):
        """
        Initialize the detection screen.
        """
        super().__init__()

        self.setWindowTitle("Face Detection")

        self.db = DatabaseManager()
        self.db.connect()

        # Initialize the recognition service with the database connection
        self.recognition_service = RecognitionService(self.db)

        self.camera = cv2.VideoCapture(0)

        self.image_label = QLabel()

        self.register_button = QPushButton("Register Person")
        self.register_button.setEnabled(False)

        # Set up the layout
        layout = QVBoxLayout()

        layout.addWidget(self.image_label)
        layout.addWidget(self.register_button)

        self.setLayout(layout)

        self.register_button.clicked.connect(self.open_registration)

        # Set up a timer to update the video feed every 30 ms
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(30)

        self.unknown_face = None

    def update_frame(self):
        """
        Read a frame from the camera, process it and display.
        """
        ret, frame = self.camera.read()

        if not ret:
            return

        # Process the frame through the recognition service to get detection and recognition results
        results = self.recognition_service.process_frame(frame)

        self.register_button.setEnabled(False)

        for r in results:
            """
            Draw bounding box and label on the frame.
            """
            x, y, w, h = r["bbox"]

            if r["person_id"] is None:

                label = "Unknown"

                self.unknown_face = r["face"]

                self.register_button.setEnabled(True)

            else:

                label = r["name"]

            # Draw bounding box and label on the frame
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0,255,0), 2)

            cv2.putText(
                frame,
                label,
                (x, y-10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0,255,0),
                2
            )
            
        # Convert the frame to RGB format for display
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        h, w, ch = rgb.shape
        bytes_per_line = ch * w

        qt_image = QImage(rgb.data, w, h, bytes_per_line, QImage.Format_RGB888)

        self.image_label.setPixmap(QPixmap.fromImage(qt_image))

    def open_registration(self):
        """
        Open the registration screen for the unknown face.
        """
        if self.unknown_face is None:
            return

        self.registration_window = RegistrationScreen(self.unknown_face)
        self.registration_window.show()
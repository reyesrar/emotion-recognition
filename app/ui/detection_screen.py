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
        
        self.start_button = QPushButton("Start Detection")
        self.stop_button = QPushButton("Stop Detection")

        self.stop_button.setEnabled(False)

        # Set up the layout
        layout = QVBoxLayout()

        layout.addWidget(self.image_label)
        layout.addWidget(self.register_button)
        layout.addWidget(self.start_button)
        layout.addWidget(self.stop_button)

        self.setLayout(layout)

        self.register_button.clicked.connect(self.open_registration)
        self.start_button.clicked.connect(self.start_detection)
        self.stop_button.clicked.connect(self.stop_detection)

        # Set up a timer to update the video feed every 30 ms
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.timer.start(30)

        self.unknown_face = None
        self.detecting = False

    def update_frame(self):
        """
        Read a frame from the camera, process it and display.
        """
        ret, frame = self.camera.read()

        if not ret:
            return

        # Process the frame through the recognition service to get detection and recognition results
        if self.detecting:
            results = self.recognition_service.process_frame(frame)
        else:
            results = []

        self.register_button.setEnabled(False)

        for r in results:
            """
            Draw bounding box and label on the frame.
            """
            x, y, w, h = r["bbox"]

            if r["person_id"] is None:

                label = f"Unknown | {r['emotion']} ({r['confidence']:.1f}%)"

                self.unknown_face = r["face"]

                self.register_button.setEnabled(True)

            else:

                label = f"{r['name']} | {r['emotion']} ({r['confidence']:.1f}%)"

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
        
    def start_detection(self):

        self.detecting = True

        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)


    def stop_detection(self):

        self.detecting = False

        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
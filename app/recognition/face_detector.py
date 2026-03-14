"""
Face detection module using OpenCV.
"""

import cv2


class FaceDetector:
    """
    Detects faces using Haar Cascades.
    """

    def __init__(self):

        self.detector = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )

    def detect_faces(self, frame):
        """
        Detect faces in a frame.

        Returns:
            list of bounding boxes
        """

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = self.detector.detectMultiScale(
            gray,
            scaleFactor=1.3,
            minNeighbors=5,
            minSize=(30, 30),
        )

        return faces
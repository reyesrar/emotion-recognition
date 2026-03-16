"""
Face detection module using OpenCV
"""

import cv2
import numpy as np


class FaceDetector:
    """
    Detects faces using Haar Cascades and returns plain Python lists.
    """

    def __init__(self):
        self.detector = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )

    def detect_faces(self, frame) -> list[tuple[int, int, int, int]]:
        """
        Detect faces in a frame.

        Returns:
            list of bounding boxes
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        raw = self.detector.detectMultiScale(
            gray,
            scaleFactor=1.1,     # finer scale steps (was 1.3) for better recall
            minNeighbors=4,      # slightly more permissive (was 5)
            minSize=(48, 48),    # ignore tiny detections that confuse DeepFace
            flags=cv2.CASCADE_SCALE_IMAGE,
        )

        # detectMultiScale returns () when no faces found and a numpy array
        # otherwise. Normalise to a plain list of tuples in both cases.
        if not isinstance(raw, np.ndarray) or len(raw) == 0:
            return []

        return [tuple(int(v) for v in face) for face in raw]

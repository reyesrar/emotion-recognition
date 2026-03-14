"""
Orchestrates detection, embedding and recognition.
"""

from app.recognition.face_detector import FaceDetector
from app.recognition.face_embedding import FaceEmbeddingExtractor
from app.recognition.face_recognizer import FaceRecognizer


class RecognitionService:
    """
    Main service that orchestrates face detection, embedding extraction and recognition.
    """

    def __init__(self, db):
        """
        Initialize the service with database connection.
        """
        self.detector = FaceDetector()
        self.embedder = FaceEmbeddingExtractor()
        self.recognizer = FaceRecognizer(db)

        self.db = db

    def process_frame(self, frame):
        """
        Process a video frame: detect faces, extract embeddings and recognize.
        """
        faces = self.detector.detect_faces(frame)

        results = []

        # For each detected face, extract embedding and recognize person
        for (x, y, w, h) in faces:

            face = frame[y:y+h, x:x+w]

            embedding = self.embedder.extract_embedding(face)

            person_id = self.recognizer.recognize(embedding)

            results.append(
                {
                    "bbox": (x, y, w, h),
                    "person_id": person_id,
                    "face": face
                }
            )

        return results
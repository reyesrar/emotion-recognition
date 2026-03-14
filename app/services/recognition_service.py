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

        # performance optimization
        self.frame_count = 0
        self.embedding_interval = 10

        self.cached_result = None

    def get_person_name(self, person_id):
        """
        Retrieve full name of a person.
        """

        cursor = self.db.connection.cursor()

        cursor.execute(
            """
            SELECT first_name, last_name
            FROM persons
            WHERE id = ?
            """,
            (person_id,),
        )

        result = cursor.fetchone()

        if result:
            return f"{result[0]} {result[1]}"

        return "Unknown"

    def process_frame(self, frame):
        """
        Process a video frame: detect faces, extract embeddings and recognize.
        """
        faces = self.detector.detect_faces(frame)

        results = []

        self.frame_count += 1

        # For each detected face, extract embedding and recognize person
        for (x, y, w, h) in faces:

            face = frame[y:y+h, x:x+w]

            person_id = None

            if self.frame_count % self.embedding_interval == 0:

                embedding = self.embedder.extract_embedding(face)

                person_id = self.recognizer.recognize(embedding)

                self.cached_result = person_id

            else:

                person_id = self.cached_result

            name = None

            if person_id:
                name = self.get_person_name(person_id)

            results.append(
                {
                    "bbox": (x, y, w, h),
                    "person_id": person_id,
                    "name": name,
                    "face": face
                }
            )

        return results
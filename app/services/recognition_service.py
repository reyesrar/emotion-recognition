"""
Orchestrates detection, embedding and recognition.
"""

from app.recognition.face_detector import FaceDetector
from app.recognition.face_embedding import FaceEmbeddingExtractor
from app.recognition.face_recognizer import FaceRecognizer
from app.recognition.emotion_detector import EmotionDetector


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
        self.emotion_detector = EmotionDetector()

        self.db = db

        # performance counters
        self.frame_count = 0
        self.embedding_interval = 10
        self.emotion_interval = 15

        self.cached_person = None
        self.cached_emotion = ("unknown", 0)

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

    def store_emotion(self, person_id, emotion, confidence):
        """
        Store emotion detection only for registered users.
        """

        if person_id is None:
            return

        cursor = self.db.connection.cursor()

        cursor.execute(
            """
            INSERT INTO emotion_detections(person_id, emotion, confidence)
            VALUES (?, ?, ?)
            """,
            (person_id, emotion, confidence)
        )

        self.db.connection.commit()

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

            person_id = self.cached_person
            emotion, confidence = self.cached_emotion

            # run recognition occasionally
            if self.frame_count % self.embedding_interval == 0:

                embedding = self.embedder.extract_embedding(face)

                person_id = self.recognizer.recognize(embedding)

                self.cached_person = person_id

            # run emotion detection occasionally
            if self.frame_count % self.emotion_interval == 0:

                emotion, confidence = self.emotion_detector.detect_emotion(face)

                self.cached_emotion = (emotion, confidence)

                self.store_emotion(person_id, emotion, confidence)

            name = None

            if person_id:
                name = self.get_person_name(person_id)

            results.append(
                {
                    "bbox": (x, y, w, h),
                    "person_id": person_id,
                    "name": name,
                    "emotion": emotion,
                    "confidence": confidence,
                    "face": face
                }
            )

        return results
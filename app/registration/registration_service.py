"""
Service for registering new persons.
"""

import pickle
from app.database.db_manager import DatabaseManager
from app.recognition.face_embedding import FaceEmbeddingExtractor


class RegistrationService:
    """
    Handles the registration workflow.
    """

    def __init__(self):

        self.db = DatabaseManager()
        self.db.connect()

        self.embedding_extractor = FaceEmbeddingExtractor()

    def register_person(self, first_name, last_name, email):
        """
        Register a new person with facial embedding.
        """
        existing = self.db.find_person_by_email(email)

        if existing:
            return existing[0]

        return self.db.insert_person(first_name, last_name, email)
    
    def add_embedding(self, person_id, face_image):

        embedding = self.embedding_extractor.extract_embedding(face_image)

        serialized = pickle.dumps(embedding)

        cursor = self.db.connection.cursor()

        cursor.execute(
            """
            INSERT INTO face_embeddings(person_id, embedding)
            VALUES (?, ?)
            """,
            (person_id, serialized),
        )

        self.db.connection.commit()
"""
Face recognition module using embedding comparison.
"""

import numpy as np
import pickle
from sklearn.metrics.pairwise import cosine_similarity


class FaceRecognizer:
    """
    Recognizes faces by comparing embeddings.
    """

    def __init__(self, db):
        """
        Initialize with database connection.
        """
        self.db = db
        self.known_embeddings = []
        self.person_ids = []

        self.load_embeddings()

    def load_embeddings(self):
        """
        Load known embeddings from the database.
        """
        cursor = self.db.connection.cursor()

        cursor.execute(
            """
            SELECT person_id, embedding
            FROM face_embeddings
            """
        )
        # Fetch all rows containing person_id and embedding blob
        rows = cursor.fetchall()

        self.known_embeddings = []
        self.person_ids = []

        # Iterate through each row, deserialize the embedding and store it along with the person_id
        for person_id, embedding_blob in rows:

            embedding = pickle.loads(embedding_blob)

            self.known_embeddings.append(embedding)
            self.person_ids.append(person_id)

    def recognize(self, embedding, threshold=0.6):
        """
        Recognize a face by comparing its embedding to known embeddings.
        """
        if len(self.known_embeddings) == 0:
            return None
        
        # Compute cosine similarity between the input embedding and all known embeddings
        similarities = cosine_similarity(
            [embedding],
            self.known_embeddings
        )[0]

        # Find the index of the known embedding with the highest similarity score
        best_index = np.argmax(similarities)
        best_score = similarities[best_index]

        if best_score > threshold:
            return self.person_ids[best_index]

        return None
"""
Face embedding extraction using DeepFace.
"""

from deepface import DeepFace
import numpy as np


class FaceEmbeddingExtractor:
    """
    Extracts embeddings from facial images.
    """

    def extract_embedding(self, face_image):
        """
        Generate embedding from a cropped face image.
        """

        try:

            embedding = DeepFace.represent(
                img_path=face_image,
                model_name="Facenet",
                enforce_detection=False
            )

            vector = embedding[0]["embedding"]

            return np.array(vector, dtype="float32")

        except Exception as e:
            raise RuntimeError(f"Embedding extraction failed: {e}")
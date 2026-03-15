"""
Emotion detection module.
"""

from deepface import DeepFace


class EmotionDetector:

    def detect_emotion(self, face_image):
        """
        Analyze emotion in a face image.

        Returns
        -------
        tuple (emotion, confidence)
        """

        try:

            result = DeepFace.analyze(
                img_path=face_image,
                actions=["emotion"],
                enforce_detection=False
            )

            emotion = result[0]["dominant_emotion"]

            confidence = result[0]["emotion"][emotion]

            return emotion, confidence

        except Exception:

            return "unknown", 0.0
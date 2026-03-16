"""
Emotion detection module.
"""

import collections

import cv2
import numpy as np
from deepface import DeepFace

# Only trust a detection if its top score exceeds this threshold.
MIN_CONFIDENCE = 25.0

# If neutral is dominant but another emotion is within this gap, suppress neutral.
NEUTRAL_SUPPRESS_MARGIN = 18.0

# How many past detections to keep for temporal voting.
HISTORY_LEN = 6

# Minimum face dimension (pixels) fed to DeepFace.
MIN_FACE_SIZE = 64


def _preprocess(face_bgr: np.ndarray) -> np.ndarray:
    """
    Resize small faces and enhance local contrast so DeepFace sees a clean input.
    """
    h, w = face_bgr.shape[:2]
    if h < MIN_FACE_SIZE or w < MIN_FACE_SIZE:
        scale  = MIN_FACE_SIZE / min(h, w)
        face_bgr = cv2.resize(
            face_bgr,
            (int(w * scale), int(h * scale)),
            interpolation=cv2.INTER_LINEAR,
        )

    # CLAHE on L channel of LAB for contrast boost
    lab   = cv2.cvtColor(face_bgr, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(4, 4))
    l     = clahe.apply(l)
    lab   = cv2.merge([l, a, b])
    return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)


def _suppress_neutral(scores: dict) -> str:
    """
    Return the best non-neutral label when it is close enough to neutral.
    Otherwise return the original dominant emotion.
    """
    neutral_score = scores.get("neutral", 0.0)
    best_non_neutral_label = None
    best_non_neutral_score = 0.0

    for label, score in scores.items():
        if label != "neutral" and score > best_non_neutral_score:
            best_non_neutral_score = score
            best_non_neutral_label = label

    if (
        best_non_neutral_label is not None
        and (neutral_score - best_non_neutral_score) < NEUTRAL_SUPPRESS_MARGIN
    ):
        return best_non_neutral_label

    return "neutral"


class EmotionDetector:
    """
    Detects the dominant facial emotion with improved stability.
    """

    def __init__(self):
        self._history: collections.deque = collections.deque(maxlen=HISTORY_LEN)

    def detect_emotion(self, face_image: np.ndarray):
        """
        Analyze emotion in a face image.

        Returns
        -------
        tuple (emotion: str, confidence: float)
        """
        try:
            face = _preprocess(face_image)

            result = DeepFace.analyze(
                img_path=face,
                actions=["emotion"],
                enforce_detection=False,
                silent=True,
            )

            scores    = result[0]["emotion"]        # dict label -> float
            dominant  = result[0]["dominant_emotion"]
            top_score = scores[dominant]

            # Reject low-confidence reads entirely
            if top_score < MIN_CONFIDENCE:
                self._history.append(("neutral", top_score))
                return self._voted_result()

            # Suppress neutral bias when a non-neutral emotion is close
            if dominant == "neutral":
                dominant = _suppress_neutral(scores)
                top_score = scores[dominant]

            self._history.append((dominant, top_score))
            return self._voted_result()

        except Exception:
            return "neutral", 0.0

    def _voted_result(self):
        """
        Return the most frequent emotion in recent history.

        Prefer the most frequent NON-neutral label if it appears in at least
        two of the last HISTORY_LEN frames.
        """
        if not self._history:
            return "neutral", 0.0

        counts: dict[str, list[float]] = {}
        for label, score in self._history:
            counts.setdefault(label, []).append(score)

        # Most common non-neutral that appears >= 2 times
        non_neutral = {
            k: v for k, v in counts.items() if k != "neutral" and len(v) >= 2
        }

        if non_neutral:
            best = max(non_neutral, key=lambda k: (len(non_neutral[k]), sum(non_neutral[k])))
            avg_score = sum(non_neutral[best]) / len(non_neutral[best])
            return best, round(avg_score, 1)

        # Fall back to the most common overall label
        best = max(counts, key=lambda k: (len(counts[k]), sum(counts[k])))
        avg_score = sum(counts[best]) / len(counts[best])
        return best, round(avg_score, 1)

    def reset(self):
        """Clear the temporal voting history (call when switching subjects)."""
        self._history.clear()

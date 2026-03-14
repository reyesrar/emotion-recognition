"""
Database models used by the application.
"""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class Person:
    """
    Registered person in the system.
    """

    id: int | None
    first_name: str
    last_name: str
    email: str
    created_at: datetime | None = None


@dataclass
class FaceEmbedding:
    """
    Stores the facial embedding vector associated with a person.
    """

    id: int | None
    person_id: int
    embedding: bytes
    created_at: datetime | None = None


@dataclass
class EmotionDetection:
    """
    Represents an emotion detection event.
    """

    id: int | None
    person_id: int | None
    emotion: str
    confidence: float
    detected_at: datetime | None = None
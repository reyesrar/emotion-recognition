"""
Database manager for the application.

Handles:
- database connection
- schema creation
- CRUD operations
"""

import sqlite3
from sqlite3 import Error
from typing import Optional
from app.core.config import DATABASE_PATH


class DatabaseManager:
    """
    Manages the SQLite database connection and operations.
    """

    def __init__(self):
        self.connection: Optional[sqlite3.Connection] = None

    def connect(self):
        """
        Establish connection to the SQLite database.
        """

        try:
            self.connection = sqlite3.connect(DATABASE_PATH)
            self.connection.execute("PRAGMA foreign_keys = 1")
        except Error as e:
            raise RuntimeError(f"Database connection failed: {e}")

    def close(self):
        """
        Close database connection safely.
        """

        if self.connection:
            self.connection.close()

    def create_tables(self):
        """
        Create database tables if they do not exist.
        """

        try:
            cursor = self.connection.cursor()

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS persons (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    first_name TEXT NOT NULL,
                    last_name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS face_embeddings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    person_id INTEGER NOT NULL,
                    embedding BLOB NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(person_id) REFERENCES persons(id)
                )
                """
            )

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS emotion_detections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    person_id INTEGER,
                    emotion TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(person_id) REFERENCES persons(id)
                )
                """
            )

            self.connection.commit()

        except Error as e:
            raise RuntimeError(f"Failed to create tables: {e}")

    def insert_person(self, first_name: str, last_name: str, email: str) -> int:
        """
        Insert a new person into the database.
        """

        try:
            cursor = self.connection.cursor()

            cursor.execute(
                """
                INSERT INTO persons(first_name, last_name, email)
                VALUES (?, ?, ?)
                """,
                (first_name, last_name, email),
            )

            self.connection.commit()

            return cursor.lastrowid

        except Error as e:
            raise RuntimeError(f"Failed to insert person: {e}")

    def find_person_by_email(self, email: str):
        """
        Check if a person with this email already exists.
        """

        try:
            cursor = self.connection.cursor()

            cursor.execute(
                """
                SELECT id, first_name, last_name, email
                FROM persons
                WHERE email = ?
                """,
                (email,),
            )

            return cursor.fetchone()

        except Error as e:
            raise RuntimeError(f"Failed to query person: {e}")

    def get_all_persons(self) -> list:
        """
        Return all registered persons as (id, first_name, last_name, email) tuples.
        """
        try:
            cursor = self.connection.cursor()
            cursor.execute(
                """
                SELECT id, first_name, last_name, email
                FROM persons
                ORDER BY first_name, last_name
                """
            )
            return cursor.fetchall()
        except Error as e:
            raise RuntimeError(f"Failed to fetch persons: {e}")

    def get_emotion_counts(self, person_id: int | None = None) -> list:
        """
        Return emotion counts as (emotion, count) tuples.
        Optionally filtered by person_id.
        """
        try:
            cursor = self.connection.cursor()
            if person_id is not None:
                cursor.execute(
                    """
                    SELECT emotion, COUNT(*) AS cnt
                    FROM emotion_detections
                    WHERE person_id = ?
                    GROUP BY emotion
                    ORDER BY cnt DESC
                    """,
                    (person_id,),
                )
            else:
                cursor.execute(
                    """
                    SELECT emotion, COUNT(*) AS cnt
                    FROM emotion_detections
                    GROUP BY emotion
                    ORDER BY cnt DESC
                    """
                )
            return cursor.fetchall()
        except Error as e:
            raise RuntimeError(f"Failed to fetch emotion counts: {e}")

    def get_detection_history(
        self, person_id: int | None = None, limit: int = 100
    ) -> list:
        """
        Return recent detection history as
        (id, person_name, emotion, confidence, detected_at) tuples.
        """
        try:
            cursor = self.connection.cursor()
            if person_id is not None:
                cursor.execute(
                    """
                    SELECT
                        ed.id,
                        p.first_name || ' ' || p.last_name AS person_name,
                        ed.emotion,
                        ROUND(ed.confidence, 1)            AS confidence,
                        ed.detected_at
                    FROM emotion_detections ed
                    LEFT JOIN persons p ON ed.person_id = p.id
                    WHERE ed.person_id = ?
                    ORDER BY ed.detected_at DESC
                    LIMIT ?
                    """,
                    (person_id, limit),
                )
            else:
                cursor.execute(
                    """
                    SELECT
                        ed.id,
                        COALESCE(
                            p.first_name || ' ' || p.last_name,
                            'Unknown'
                        )                                  AS person_name,
                        ed.emotion,
                        ROUND(ed.confidence, 1)            AS confidence,
                        ed.detected_at
                    FROM emotion_detections ed
                    LEFT JOIN persons p ON ed.person_id = p.id
                    ORDER BY ed.detected_at DESC
                    LIMIT ?
                    """,
                    (limit,),
                )
            return cursor.fetchall()
        except Error as e:
            raise RuntimeError(f"Failed to fetch detection history: {e}")

    def get_stats(self) -> dict:
        """
        Return summary statistics used by the reports screen.
        """
        try:
            cursor = self.connection.cursor()

            cursor.execute("SELECT COUNT(*) FROM emotion_detections")
            total_detections = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM persons")
            total_persons = cursor.fetchone()[0]

            cursor.execute(
                """
                SELECT emotion, COUNT(*) AS cnt
                FROM emotion_detections
                GROUP BY emotion
                ORDER BY cnt DESC
                LIMIT 1
                """
            )
            row = cursor.fetchone()
            top_emotion = row[0].capitalize() if row else "N/A"

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM emotion_detections
                WHERE date(detected_at) = date('now')
                """
            )
            today_count = cursor.fetchone()[0]

            return {
                "total_detections": total_detections,
                "total_persons": total_persons,
                "top_emotion": top_emotion,
                "today_count": today_count,
            }
        except Error as e:
            raise RuntimeError(f"Failed to fetch stats: {e}")
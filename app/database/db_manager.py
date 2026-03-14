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
"""
Temporal entry point for the face detection application.
"""


import sys

from PySide6.QtWidgets import QApplication

from app.database.db_manager import DatabaseManager
from app.ui.detection_screen import DetectionScreen


def main():
    """
    Initialize the database and start the application.
    """
    db = DatabaseManager()
    db.connect()
    db.create_tables()

    app = QApplication(sys.argv)

    window = DetectionScreen()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
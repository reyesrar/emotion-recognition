"""
Temporal entry point for testing the registration module.
"""

import sys
from PySide6.QtWidgets import QApplication

from app.ui.registration_screen import RegistrationScreen
from app.database.db_manager import DatabaseManager


def main():
    """
    Launch the registration test application.
    """

    # Initialize database
    db = DatabaseManager()
    db.connect()
    db.create_tables()

    # Start GUI
    app = QApplication(sys.argv)

    window = RegistrationScreen()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
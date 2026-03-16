"""
Entry point for the facial recognition and emotion analysis application.
"""

import sys

from PySide6.QtWidgets import QApplication

from app.database.db_manager import DatabaseManager
from app.ui.main_window import MainWindow
from app.ui.styles import APP_STYLESHEET


def main():
    """
    Initialise the database, apply the stylesheet and launch the window.
    """
    # Ensure tables exist before any screen tries to query them
    db = DatabaseManager()
    db.connect()
    db.create_tables()
    db.close()

    app = QApplication(sys.argv)
    app.setStyleSheet(APP_STYLESHEET)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()

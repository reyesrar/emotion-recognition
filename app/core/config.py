"""
Configuration variables.
"""

import os

# Base directories
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))

DATA_DIR = os.path.join(BASE_DIR, "data")

DATABASE_PATH = os.path.join(DATA_DIR, "database.db")

EMBEDDINGS_DIR = os.path.join(DATA_DIR, "embeddings")

# Recognition parameters
FACE_DISTANCE_THRESHOLD = 0.6

# Camera settings
CAMERA_INDEX = 0
# 🎭 Facial Recognition System with Emotion Analysis

A desktop application built in **Python 3.12** that combines real-time facial recognition with emotion classification, person registration, and statistical reporting.

---

## Features

- **Real-time facial recognition** using face embeddings and cosine similarity
- **7-emotion classification** (happiness, sadness, anger, surprise, neutral, fear, disgust) with confidence scores
- **Two registration modes**: quick capture (1 image) or advanced guided capture through all 7 emotions
- **SQLite database** with per-person detection history
- **Reports screen** with emotion distribution chart, detection history table, and CSV export
- **Dark-themed interface** with sidebar navigation

---

## Tech Stack

| Component | Technology |
|---|---|
| Language | Python 3.12 |
| GUI | PySide6 (Qt 6) |
| Face detection | OpenCV — Haar Cascades |
| Embeddings & emotions | DeepFace (Facenet + FER) |
| Database | SQLite 3 (built-in) |
| Charts | Matplotlib (QtAgg backend) |
| Recognition | scikit-learn (cosine similarity) |

---

## Project Structure

```
proyecto2/
├── run.py                          # Entry point
├── requirements.txt
├── .gitignore
│
├── app/
│   ├── core/
│   │   └── config.py               # Global paths and parameters
│   │
│   ├── database/
│   │   ├── db_manager.py           # SQLite connection, schema and queries
│   │   └── models.py               # Dataclasses: Person, FaceEmbedding, EmotionDetection
│   │
│   ├── recognition/
│   │   ├── face_detector.py        # Detection via Haar Cascades
│   │   ├── face_embedding.py       # Embedding extraction (Facenet via DeepFace)
│   │   ├── face_recognizer.py      # Cosine similarity matching
│   │   └── emotion_detector.py     # Emotion classification with temporal voting
│   │
│   ├── registration/
│   │   └── registration_service.py # Registration logic: validation + DB insertion
│   │
│   ├── services/
│   │   └── recognition_service.py  # Orchestrator: detect → embed → recognize → emotion
│   │
│   ├── report/
│   │   └── reports_screen.py       # Reports screen with charts and export
│   │
│   └── ui/
│       ├── main_window.py          # Main window with sidebar navigation
│       ├── detection_screen.py     # Real-time detection screen
│       ├── registration_screen.py  # Registration screen (quick / advanced mode)
│       └── styles.py               # Global QSS stylesheet (dark theme)
│
└── data/
    └── database.db                 # SQLite database (auto-generated on first run)
```

---

## Installation

### Prerequisites

- Python 3.12
- A working webcam
- OS: Windows 10+, macOS 12+, or Linux (Ubuntu 20.04+)

### Setup

```bash
# 1. Clone the repository
git clone <repository-url>
cd proyecto2

# 2. Create a virtual environment
python3.12 -m venv venv

# 3. Activate the virtual environment
source venv/bin/activate          # Linux / macOS
venv\Scripts\activate             # Windows

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run the application
python run.py
```

> **Note:** The first run downloads DeepFace models (~500 MB). An internet connection is only required once.

---

## Database Schema

The SQLite database is created automatically at `data/database.db` on startup.

### `persons`

| Column | Type | Description |
|---|---|---|
| id | INTEGER PK | Auto-increment primary key |
| first_name | TEXT | First name |
| last_name | TEXT | Last name |
| email | TEXT UNIQUE | Email address (used to prevent duplicates) |
| created_at | TIMESTAMP | Registration timestamp |

### `face_embeddings`

| Column | Type | Description |
|---|---|---|
| id | INTEGER PK | Auto-increment primary key |
| person_id | INTEGER FK | Reference to `persons.id` |
| embedding | BLOB | Serialized face vector (pickle, float32) |
| created_at | TIMESTAMP | Creation timestamp |

### `emotion_detections`

| Column | Type | Description |
|---|---|---|
| id | INTEGER PK | Auto-increment primary key |
| person_id | INTEGER FK | Reference to `persons.id` (nullable) |
| emotion | TEXT | Detected emotion label |
| confidence | REAL | Confidence score (0–100) |
| detected_at | TIMESTAMP | Detection timestamp |

---

## Usage

### Detection Screen

1. Open the application — the webcam feed appears immediately.
2. Click **▶ Start Detection**.
3. The system detects faces, matches them against the database, and displays:
   - Person name (or "Unknown")
   - Detected emotion with emoji
   - Confidence score (progress bar)
   - Timestamp of the last detection
4. Click **■ Stop Detection** to pause.

> Emotion detections are automatically stored in the database for registered people.

### Registration Screen

Accessible from the sidebar. Two modes available:

**⚡ Quick Mode**

1. Fill in first name, last name, and email.
2. Click **📷 Capture Image** — the system crops the face automatically.
3. Click **✅ Register Person**.

**🎭 Advanced Mode (7 emotions)**

1. Fill in the personal details.
2. Select *Advanced* and click **📷 Capture Image**.
3. The system guides you through each emotion (neutral → happiness → sadness → ...) with on-screen instructions.
4. After all 7 captures, click **✅ Register Person**.

> Advanced mode produces a more robust embedding by capturing different facial variations.

### Reports Screen

- **Stat cards**: total detections, registered people, most frequent emotion, today's detections.
- **Person filter**: view individual or global statistics.
- **Bar chart**: emotion distribution across all 7 categories, color-coded.
- **History table**: last 200 detections with person, emotion, confidence, and timestamp.
- **Export CSV**: saves the current filtered history as a `.csv` file.

---

## Technical Details

### Recognition Pipeline

```
Camera frame
      ↓
FaceDetector (Haar Cascades)      → list of bounding boxes (x, y, w, h)
      ↓
FaceEmbeddingExtractor (Facenet)  → float32 vector, 128 dimensions
      ↓
FaceRecognizer (cosine similarity)
  threshold = 0.6
  → person_id if similarity > threshold, None if unknown
      ↓
EmotionDetector (DeepFace FER)
  → dominant emotion + confidence
```

### Emotion Detection — Stability Improvements

The emotion detector includes four mechanisms to reduce the neutral bias common in DeepFace:

1. **CLAHE pre-processing**: applies local contrast enhancement to the face crop before passing it to DeepFace, especially useful in poor lighting conditions.
2. **Minimum confidence threshold** (25%): low-confidence readings are discarded and fall back to neutral.
3. **Neutral bias suppression** (18% margin): if neutral wins but another emotion is within 18 points of it, the non-neutral emotion is preferred.
4. **Temporal voting** (6-frame window): the most frequent emotion across the last 6 frames wins; a non-neutral emotion appearing ≥2 times takes priority over an isolated neutral read.

### Processing Intervals

To maintain a smooth frame rate, recognition and emotion detection do not run on every frame:

| Process | Default interval |
|---|---|
| Recognition (embedding) | Every 10 frames |
| Emotion detection | Every 15 frames |

These values can be adjusted in `recognition_service.py` (`embedding_interval`, `emotion_interval`).

### Configurable Parameters

In `app/core/config.py`:

```python
FACE_DISTANCE_THRESHOLD = 0.6   # Cosine similarity threshold for recognition
CAMERA_INDEX = 0                # Camera index (0 = default webcam)
```

---

## Dependencies

```
opencv-python     # Camera capture and face detection
deepface          # Face embeddings and emotion analysis
numpy             # Vector operations
pandas            # Data utilities (used internally by DeepFace)
PySide6           # GUI framework (Qt 6)
matplotlib        # Charts on the reports screen
scikit-learn      # Cosine similarity for recognition
tqdm              # Progress bars (used internally by DeepFace)
tf-keras          # DeepFace backend
```

---

## Troubleshooting

**Camera does not open**

- Make sure no other application is using the webcam.
- Change `CAMERA_INDEX` in `config.py` if you have multiple cameras (try 1, 2…).

**"No face detected" when registering**

- Make sure you are well lit and facing the camera directly.
- The detector requires a face of at least 48×48 pixels.

**Slow startup on first run**

- DeepFace downloads and loads its models the first time. A 20–60 second delay on startup is expected.

**Recognition fails to identify a registered person**

- Re-register using **Advanced Mode** for a more robust embedding.
- If lighting conditions changed significantly since registration, re-register under the new conditions.
- Lower `FACE_DISTANCE_THRESHOLD` to `0.5` in `config.py` for higher sensitivity (may increase false positives).


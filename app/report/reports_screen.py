"""
Reports screen — emotion statistics, detection history and CSV export.
"""

import csv
import os
from datetime import datetime

import matplotlib
matplotlib.use("QtAgg")

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from PySide6.QtWidgets import (
    QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QFrame,
    QComboBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QSizePolicy, QFileDialog, QMessageBox,
    QScrollArea
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor

from app.database.db_manager import DatabaseManager


# Ordered list of all 7 emotions + unknown
ALL_EMOTIONS = ["happy", "sad", "angry", "surprise", "neutral", "fear", "disgust"]

EMOTION_LABELS = {
    "happy":    "Felicidad",
    "sad":      "Tristeza",
    "angry":    "Enojo",
    "surprise": "Sorpresa",
    "neutral":  "Neutral",
    "fear":     "Miedo",
    "disgust":  "Disgusto",
    "unknown":  "Desconocida",
}

EMOTION_COLORS = {
    "happy":    "#F59E0B",
    "sad":      "#3B82F6",
    "angry":    "#EF4444",
    "surprise": "#F97316",
    "neutral":  "#6B7280",
    "fear":     "#8B5CF6",
    "disgust":  "#10B981",
    "unknown":  "#94A3B8",
}


class _Sep(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.HLine)
        self.setFrameShadow(QFrame.Plain)
        self.setStyleSheet("color: #E2E8F0; max-height: 1px;")


class _StatCard(QFrame):
    """Small metric card displaying an icon, a number and a description."""

    def __init__(self, icon: str, value: str, description: str, color: str = "#3B82F6"):
        super().__init__()
        self.setObjectName("stat-card")
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setMinimumHeight(100)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(4)

        icon_lbl = QLabel(icon)
        icon_lbl.setObjectName("stat-icon")
        layout.addWidget(icon_lbl)

        self.value_lbl = QLabel(value)
        self.value_lbl.setObjectName("stat-number")
        self.value_lbl.setStyleSheet(f"font-size: 28px; font-weight: 700; color: {color};")
        layout.addWidget(self.value_lbl)

        desc_lbl = QLabel(description)
        desc_lbl.setObjectName("stat-desc")
        layout.addWidget(desc_lbl)

    def set_value(self, value: str):
        self.value_lbl.setText(value)


class ReportsScreen(QWidget):
    """
    Reports screen with:
    - Summary stat cards
    - Person filter
    - Emotion distribution bar chart (matplotlib)
    - Detection history table
    - CSV export
    """

    def __init__(self):
        super().__init__()
        self.setObjectName("content-area")

        self.db = DatabaseManager()
        self.db.connect()

        # State
        self._persons:  list = []   # (id, fn, ln, email)
        self._history:  list = []   # raw rows from DB

        self._build_ui()
        self.refresh()

    # ── UI construction ────────────────────────────────────────────────

    def _build_ui(self):
        scroll_area = QScrollArea(self)
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)

        container = QWidget()
        scroll_area.setWidget(container)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll_area)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        layout.addWidget(self._build_header())
        layout.addWidget(self._build_stats_row())
        layout.addWidget(self._build_charts_section())
        layout.addWidget(self._build_history_section())

    def _build_header(self):
        row = QWidget()
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)

        title = QLabel("Reportes y Estadísticas")
        title.setObjectName("screen-title")
        layout.addWidget(title)

        layout.addStretch()

        self.btn_refresh = QPushButton("↻  Actualizar")
        self.btn_refresh.setObjectName("ghost-btn")
        self.btn_refresh.clicked.connect(self.refresh)
        layout.addWidget(self.btn_refresh)

        self.btn_export = QPushButton("⬇  Exportar CSV")
        self.btn_export.setObjectName("secondary-btn")
        self.btn_export.clicked.connect(self._export_csv)
        layout.addWidget(self.btn_export)

        return row

    def _build_stats_row(self):
        row = QWidget()
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        self.card_total     = _StatCard("📊", "0", "Detecciones totales",  "#3B82F6")
        self.card_persons   = _StatCard("👤", "0", "Personas registradas", "#10B981")
        self.card_emotion   = _StatCard("😊", "—", "Emoción más frecuente","#F59E0B")
        self.card_today     = _StatCard("📅", "0", "Detecciones hoy",      "#8B5CF6")

        for card in (self.card_total, self.card_persons, self.card_emotion, self.card_today):
            layout.addWidget(card)

        return row

    def _build_charts_section(self):
        section = QFrame()
        section.setObjectName("card")

        layout = QVBoxLayout(section)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        # Header row with filter
        hdr = QHBoxLayout()
        lbl = QLabel("Distribución de Emociones")
        lbl.setStyleSheet("font-size: 14px; font-weight: 600; color: #E2E8F0;")
        hdr.addWidget(lbl)
        hdr.addStretch()

        filter_lbl = QLabel("Filtrar por persona:")
        filter_lbl.setStyleSheet("font-size: 12px; color: #4A5568;")
        hdr.addWidget(filter_lbl)

        self.person_combo = QComboBox()
        self.person_combo.setMinimumWidth(200)
        self.person_combo.currentIndexChanged.connect(self._on_filter_changed)
        hdr.addWidget(self.person_combo)

        layout.addLayout(hdr)
        layout.addWidget(_Sep())

        # Matplotlib canvas
        self.fig = Figure(figsize=(8, 3.5), facecolor="none")
        self.canvas = FigureCanvas(self.fig)
        self.canvas.setMinimumHeight(260)
        self.canvas.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        layout.addWidget(self.canvas)

        return section

    def _build_history_section(self):
        section = QFrame()
        section.setObjectName("card")

        layout = QVBoxLayout(section)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        hdr = QLabel("Historial de Detecciones")
        hdr.setStyleSheet("font-size: 14px; font-weight: 600; color: #E2E8F0;")
        layout.addWidget(hdr)
        layout.addWidget(_Sep())

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(
            ["#", "Persona", "Emoción", "Confianza", "Fecha y hora"]
        )
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Stretch)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setMinimumHeight(300)
        layout.addWidget(self.table)

        return section

    # ── Data loading ───────────────────────────────────────────────────

    def refresh(self):
        """Reload all data from the database."""
        try:
            # Stats cards
            stats = self.db.get_stats()
            self.card_total.set_value(str(stats["total_detections"]))
            self.card_persons.set_value(str(stats["total_persons"]))
            self.card_emotion.set_value(stats["top_emotion"])
            self.card_today.set_value(str(stats["today_count"]))

            # Rebuild person filter combo
            self._persons = self.db.get_all_persons()
            self.person_combo.blockSignals(True)
            self.person_combo.clear()
            self.person_combo.addItem("Todas las personas", userData=None)
            for pid, fn, ln, _ in self._persons:
                self.person_combo.addItem(f"{fn} {ln}", userData=pid)
            self.person_combo.blockSignals(False)

            # Draw chart & table for current selection
            self._refresh_chart_and_table()

        except Exception as e:
            QMessageBox.warning(self, "Error al cargar datos", str(e))

    def _on_filter_changed(self, _index: int):
        self._refresh_chart_and_table()

    def _refresh_chart_and_table(self):
        person_id = self.person_combo.currentData()
        self._draw_chart(person_id)
        self._fill_table(person_id)

    # ── Chart ──────────────────────────────────────────────────────────

    def _draw_chart(self, person_id=None):
        """Draw a horizontal bar chart of emotion counts."""
        self.fig.clear()
        ax = self.fig.add_subplot(111)

        rows   = self.db.get_emotion_counts(person_id)
        counts = {r[0]: r[1] for r in rows}

        labels = []
        values = []
        colors = []
        for em in ALL_EMOTIONS:
            labels.append(EMOTION_LABELS.get(em, em.capitalize()))
            values.append(counts.get(em, 0))
            colors.append(EMOTION_COLORS.get(em, "#94A3B8"))

        bars = ax.barh(labels, values, color=colors, height=0.55, edgecolor="none")

        # Value labels on bars
        for bar, val in zip(bars, values):
            if val > 0:
                ax.text(
                    bar.get_width() + max(values) * 0.01,
                    bar.get_y() + bar.get_height() / 2,
                    str(val),
                    va="center",
                    ha="left",
                    fontsize=10,
                    color="#94A3B8",
                )

        ax.set_xlabel("Cantidad de detecciones", fontsize=10, color="#4A5568")
        ax.tick_params(axis="both", labelsize=10, colors="#94A3B8")
        ax.set_facecolor("#0F1829")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#1E2D45")
        ax.spines["bottom"].set_color("#1E2D45")
        self.fig.patch.set_facecolor("#151F2E")
        ax.grid(axis="x", linestyle="--", alpha=0.3, color="#1E2D45")
        ax.set_xlim(0, max(max(values) * 1.15, 1))

        self.fig.tight_layout(pad=1.5)
        self.canvas.draw()

    # ── Table ──────────────────────────────────────────────────────────

    def _fill_table(self, person_id=None):
        """Populate the history table."""
        self._history = self.db.get_detection_history(person_id, limit=200)

        self.table.setRowCount(len(self._history))

        for row_idx, (det_id, person_name, emotion, confidence, detected_at) in enumerate(
            self._history
        ):
            em_label = EMOTION_LABELS.get(emotion.lower(), emotion.capitalize())
            em_color = EMOTION_COLORS.get(emotion.lower(), "#94A3B8")

            items = [
                QTableWidgetItem(str(det_id)),
                QTableWidgetItem(person_name),
                QTableWidgetItem(em_label),
                QTableWidgetItem(f"{confidence:.1f}%"),
                QTableWidgetItem(str(detected_at)),
            ]

            # Colour-code the emotion cell
            items[2].setForeground(QColor(em_color))
            items[2].setFont(items[2].font())

            for col_idx, item in enumerate(items):
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                self.table.setItem(row_idx, col_idx, item)

        self.table.resizeColumnToContents(0)
        self.table.resizeColumnToContents(2)
        self.table.resizeColumnToContents(3)

    # ── Export ─────────────────────────────────────────────────────────

    def _export_csv(self):
        """Export the current history table to a CSV file."""
        if not self._history:
            QMessageBox.information(
                self, "Sin datos", "No hay detecciones para exportar."
            )
            return

        default_name = f"detecciones_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        path, _ = QFileDialog.getSaveFileName(
            self,
            "Guardar CSV",
            os.path.join(os.path.expanduser("~"), default_name),
            "CSV Files (*.csv)",
        )
        if not path:
            return

        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "Persona", "Emoción", "Confianza (%)", "Fecha y hora"])
                for det_id, person_name, emotion, confidence, detected_at in self._history:
                    writer.writerow(
                        [det_id, person_name, emotion.capitalize(), f"{confidence:.1f}", detected_at]
                    )

            QMessageBox.information(
                self,
                "Exportación exitosa",
                f"Archivo guardado en:\n{path}",
            )
        except Exception as e:
            QMessageBox.critical(self, "Error al exportar", str(e))

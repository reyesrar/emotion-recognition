"""
Application-wide Qt stylesheet.
"""

APP_STYLESHEET = """
/* ─── Palette reference ─────────────────────────────────────────────────
   bg-deep   : #0A0F1A   page / window background
   bg-base   : #0F1829   sidebar / primary surface
   bg-card   : #151F2E   card / panel background
   bg-hover  : #1A2540   hover / subtle interactive states
   bg-input  : #0D1524   input fields
   border    : #1E2D45   default border
   border-hi : #2A3F5F   highlighted border
   text-pri  : #E2E8F0   primary text
   text-sec  : #94A3B8   secondary / muted text
   text-hint : #4A5568   placeholder / disabled text
   accent    : #3B82F6   primary action
   accent-h  : #2563EB   accent hover
   success   : #10B981   success / start
   danger    : #EF4444   danger / stop
   warning   : #F59E0B   warning / caution
   info      : #8B5CF6   info / purple accent
─────────────────────────────────────────────────────────────────────── */

/* ─── Window / base ─────────────────────────────────────────────────── */

QMainWindow, QDialog {
    background-color: #0A0F1A;
}

QWidget {
    font-family: -apple-system, "Segoe UI", sans-serif;
    font-size: 13px;
    color: #E2E8F0;
    background-color: transparent;
}

/* ─── Content area ──────────────────────────────────────────────────── */

QWidget#content-area {
    background-color: #0A0F1A;
}

/* ─── Sidebar ───────────────────────────────────────────────────────── */

QWidget#sidebar {
    background-color: #0F1829;
    border-right: 1px solid #1E2D45;
}

QLabel#logo-title {
    color: #E2E8F0;
    font-size: 15px;
    font-weight: 600;
}

QLabel#logo-sub {
    color: #2A3F5F;
    font-size: 10px;
    letter-spacing: 0.5px;
}

QLabel#nav-section {
    color: #2A3F5F;
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 1px;
    padding-left: 8px;
}

QPushButton#nav-btn {
    background-color: transparent;
    color: #4A5568;
    border: none;
    text-align: left;
    padding: 10px 16px;
    font-size: 13px;
    border-radius: 6px;
}

QPushButton#nav-btn:hover {
    background-color: #1A2540;
    color: #94A3B8;
}

QPushButton#nav-btn[active=true] {
    background-color: rgba(59, 130, 246, 0.12);
    color: #60A5FA;
    font-weight: 500;
    border-left: 2px solid #3B82F6;
    padding-left: 14px;
}

QLabel#footer-label {
    color: #1E2D45;
    font-size: 10px;
    line-height: 1.6;
}

/* ─── Cards ─────────────────────────────────────────────────────────── */

QFrame#card {
    background-color: #151F2E;
    border: 1px solid #1E2D45;
    border-radius: 12px;
}

QFrame#stat-card {
    background-color: #151F2E;
    border: 1px solid #1E2D45;
    border-radius: 10px;
}

QLabel#stat-number {
    font-size: 28px;
    font-weight: 700;
}

QLabel#stat-desc {
    font-size: 12px;
    color: #4A5568;
}

QLabel#stat-icon {
    font-size: 20px;
}

/* ─── Labels ────────────────────────────────────────────────────────── */

QLabel#screen-title {
    font-size: 20px;
    font-weight: 600;
    color: #E2E8F0;
}

QLabel#screen-subtitle {
    font-size: 13px;
    color: #4A5568;
}

QLabel#section-label {
    font-size: 10px;
    font-weight: 600;
    color: #2A3F5F;
    letter-spacing: 0.8px;
}

QLabel#field-label {
    font-size: 12px;
    font-weight: 500;
    color: #94A3B8;
}

QLabel#detected-name {
    font-size: 17px;
    font-weight: 600;
    color: #E2E8F0;
}

QLabel#detected-emotion {
    font-size: 14px;
    color: #94A3B8;
}

QLabel#detected-time {
    font-size: 11px;
    color: #2A3F5F;
}

/* ─── Badges ────────────────────────────────────────────────────────── */

QLabel#badge-active {
    background-color: rgba(16, 185, 129, 0.12);
    color: #34D399;
    border: 1px solid rgba(16, 185, 129, 0.25);
    border-radius: 8px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 500;
}

QLabel#badge-inactive {
    background-color: rgba(74, 85, 104, 0.15);
    color: #4A5568;
    border: 1px solid #1E2D45;
    border-radius: 8px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 500;
}

QLabel#badge-warning {
    background-color: rgba(245, 158, 11, 0.1);
    color: #FBBF24;
    border: 1px solid rgba(245, 158, 11, 0.2);
    border-radius: 8px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 500;
}

QLabel#badge-error {
    background-color: rgba(239, 68, 68, 0.1);
    color: #F87171;
    border: 1px solid rgba(239, 68, 68, 0.2);
    border-radius: 8px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 500;
}

/* ─── Buttons ───────────────────────────────────────────────────────── */

QPushButton {
    background-color: #3B82F6;
    color: #FFFFFF;
    border: none;
    border-radius: 7px;
    padding: 8px 18px;
    font-size: 13px;
    font-weight: 500;
    min-height: 34px;
}

QPushButton:hover {
    background-color: #2563EB;
}

QPushButton:pressed {
    background-color: #1D4ED8;
}

QPushButton:disabled {
    background-color: #1A2540;
    color: #2A3F5F;
    border: 1px solid #1E2D45;
}

QPushButton#stop-btn {
    background-color: rgba(239, 68, 68, 0.15);
    color: #F87171;
    border: 1px solid rgba(239, 68, 68, 0.25);
}

QPushButton#stop-btn:hover {
    background-color: rgba(239, 68, 68, 0.25);
    color: #FCA5A5;
}

QPushButton#stop-btn:disabled {
    background-color: #1A2540;
    color: #2A3F5F;
    border: 1px solid #1E2D45;
}

QPushButton#success-btn {
    background-color: rgba(16, 185, 129, 0.15);
    color: #34D399;
    border: 1px solid rgba(16, 185, 129, 0.25);
}

QPushButton#success-btn:hover {
    background-color: rgba(16, 185, 129, 0.25);
    color: #6EE7B7;
}

QPushButton#success-btn:disabled {
    background-color: #1A2540;
    color: #2A3F5F;
    border: 1px solid #1E2D45;
}

QPushButton#secondary-btn {
    background-color: transparent;
    color: #60A5FA;
    border: 1px solid rgba(59, 130, 246, 0.3);
}

QPushButton#secondary-btn:hover {
    background-color: rgba(59, 130, 246, 0.08);
    border-color: rgba(59, 130, 246, 0.5);
}

QPushButton#secondary-btn:disabled {
    color: #2A3F5F;
    border-color: #1E2D45;
}

QPushButton#ghost-btn {
    background-color: transparent;
    color: #4A5568;
    border: 1px solid #1E2D45;
}

QPushButton#ghost-btn:hover {
    background-color: #1A2540;
    color: #94A3B8;
    border-color: #2A3F5F;
}

/* ─── Forms ─────────────────────────────────────────────────────────── */

QLineEdit {
    background-color: #0D1524;
    border: 1.5px solid #1E2D45;
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 13px;
    color: #E2E8F0;
    min-height: 34px;
}

QLineEdit:focus {
    border-color: #3B82F6;
    background-color: #0F1829;
}

QLineEdit::placeholder {
    color: #2A3F5F;
}

/* ─── Radio buttons ─────────────────────────────────────────────────── */

QRadioButton {
    color: #94A3B8;
    spacing: 6px;
    font-size: 12px;
}

QRadioButton::indicator {
    width: 14px;
    height: 14px;
    border-radius: 7px;
    border: 1.5px solid #2A3F5F;
    background-color: #0D1524;
}

QRadioButton::indicator:checked {
    background-color: #3B82F6;
    border-color: #3B82F6;
}

QRadioButton:hover {
    color: #E2E8F0;
}

/* ─── ComboBox ──────────────────────────────────────────────────────── */

QComboBox {
    background-color: #0D1524;
    border: 1.5px solid #1E2D45;
    border-radius: 6px;
    padding: 6px 12px;
    font-size: 13px;
    color: #E2E8F0;
    min-height: 34px;
}

QComboBox:focus {
    border-color: #3B82F6;
}

QComboBox::drop-down {
    border: none;
    width: 26px;
}

QComboBox::down-arrow {
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid #4A5568;
}

QComboBox QAbstractItemView {
    background-color: #151F2E;
    border: 1px solid #1E2D45;
    border-radius: 6px;
    selection-background-color: rgba(59, 130, 246, 0.15);
    selection-color: #60A5FA;
    color: #E2E8F0;
    padding: 4px;
    outline: 0;
}

/* ─── Table ─────────────────────────────────────────────────────────── */

QTableWidget {
    background-color: #151F2E;
    border: 1px solid #1E2D45;
    border-radius: 10px;
    gridline-color: #1A2540;
    font-size: 13px;
    outline: 0;
    alternate-background-color: #111827;
}

QTableWidget::item {
    padding: 10px 14px;
    color: #94A3B8;
    border: none;
}

QTableWidget::item:selected {
    background-color: rgba(59, 130, 246, 0.12);
    color: #60A5FA;
}

QHeaderView::section {
    background-color: #0F1829;
    color: #2A3F5F;
    border: none;
    border-bottom: 1px solid #1E2D45;
    padding: 10px 14px;
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}

QTableWidget QTableCornerButton::section {
    background-color: #0F1829;
    border: none;
}

/* ─── Scroll bars ───────────────────────────────────────────────────── */

QScrollBar:vertical {
    background: transparent;
    width: 5px;
    margin: 2px 0;
}

QScrollBar::handle:vertical {
    background: #1E2D45;
    border-radius: 2px;
    min-height: 24px;
}

QScrollBar::handle:vertical:hover {
    background: #2A3F5F;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    height: 0; background: none;
}

QScrollBar:horizontal {
    background: transparent;
    height: 5px;
    margin: 0 2px;
}

QScrollBar::handle:horizontal {
    background: #1E2D45;
    border-radius: 2px;
    min-width: 24px;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal,
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {
    width: 0; background: none;
}

/* ─── Progress bar ──────────────────────────────────────────────────── */

QProgressBar {
    background-color: #1A2540;
    border: none;
    border-radius: 4px;
    max-height: 6px;
    text-align: center;
    font-size: 0px;
}

QProgressBar::chunk {
    background-color: #3B82F6;
    border-radius: 4px;
}

/* ─── Separators ────────────────────────────────────────────────────── */

QFrame[frameShape="4"],
QFrame[frameShape="HLine"] {
    color: #1E2D45;
    max-height: 1px;
}

/* ─── Scroll area ───────────────────────────────────────────────────── */

QScrollArea {
    background-color: transparent;
    border: none;
}

QScrollArea > QWidget > QWidget {
    background-color: transparent;
}

/* ─── Message boxes ─────────────────────────────────────────────────── */

QMessageBox {
    background-color: #151F2E;
}

QMessageBox QLabel {
    color: #94A3B8;
    font-size: 13px;
}

QMessageBox QPushButton {
    min-width: 80px;
}

/* ─── Tooltips ──────────────────────────────────────────────────────── */

QToolTip {
    background-color: #1A2540;
    color: #94A3B8;
    border: 1px solid #1E2D45;
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 12px;
}
"""

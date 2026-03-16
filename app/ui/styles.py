"""
Application-wide Qt stylesheet.
"""

APP_STYLESHEET = """
/* ─── Base ──────────────────────────────────────────────── */

QMainWindow, QDialog {
    background-color: #F1F5F9;
}

QWidget {
    font-size: 13px;
    color: #1E293B;
}

/* ─── Sidebar ───────────────────────────────────────────── */

QWidget#sidebar {
    background-color: #0F172A;
}

QLabel#logo-title {
    color: #F1F5F9;
    font-size: 15px;
    font-weight: 600;
}

QLabel#logo-sub {
    color: #334155;
    font-size: 11px;
}

QLabel#nav-section {
    color: #334155;
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 1px;
    padding-left: 8px;
}

QPushButton#nav-btn {
    background-color: transparent;
    color: #64748B;
    border: none;
    text-align: left;
    padding: 10px 16px;
    font-size: 13px;
    border-radius: 6px;
    font-weight: 400;
}

QPushButton#nav-btn:hover {
    background-color: rgba(148, 163, 184, 0.08);
    color: #E2E8F0;
}

QPushButton#nav-btn[active=true] {
    background-color: rgba(59, 130, 246, 0.15);
    color: #60A5FA;
    font-weight: 500;
}

QLabel#footer-label {
    color: #1E293B;
    font-size: 10px;
}

/* ─── Content area ──────────────────────────────────────── */

QWidget#content-area {
    background-color: #F1F5F9;
}

/* ─── Screen headers ────────────────────────────────────── */

QLabel#screen-title {
    font-size: 20px;
    font-weight: 600;
    color: #0F172A;
}

QLabel#screen-subtitle {
    font-size: 13px;
    color: #64748B;
}

/* ─── Cards ─────────────────────────────────────────────── */

QFrame#card {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 12px;
}

QFrame#stat-card {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
}

QLabel#stat-number {
    font-size: 30px;
    font-weight: 700;
    color: #0F172A;
}

QLabel#stat-desc {
    font-size: 12px;
    color: #64748B;
}

QLabel#stat-icon {
    font-size: 22px;
}

/* ─── Section labels ────────────────────────────────────── */

QLabel#section-label {
    font-size: 10px;
    font-weight: 600;
    color: #94A3B8;
    letter-spacing: 0.8px;
}

QLabel#field-label {
    font-size: 12px;
    font-weight: 500;
    color: #374151;
}

/* ─── Detection info labels ─────────────────────────────── */

QLabel#detected-name {
    font-size: 17px;
    font-weight: 600;
    color: #0F172A;
}

QLabel#detected-emotion {
    font-size: 14px;
    color: #374151;
}

QLabel#detected-time {
    font-size: 11px;
    color: #94A3B8;
}

/* ─── Badges ────────────────────────────────────────────── */

QLabel#badge-active {
    background-color: #D1FAE5;
    color: #065F46;
    border-radius: 10px;
    padding: 2px 10px;
    font-size: 11px;
    font-weight: 500;
}

QLabel#badge-inactive {
    background-color: #F1F5F9;
    color: #64748B;
    border-radius: 10px;
    padding: 2px 10px;
    font-size: 11px;
    font-weight: 500;
}

QLabel#badge-warning {
    background-color: #FEF3C7;
    color: #92400E;
    border-radius: 10px;
    padding: 2px 10px;
    font-size: 11px;
    font-weight: 500;
}

QLabel#badge-error {
    background-color: #FEE2E2;
    color: #991B1B;
    border-radius: 10px;
    padding: 2px 10px;
    font-size: 11px;
    font-weight: 500;
}

/* ─── Buttons ───────────────────────────────────────────── */

QPushButton {
    background-color: #3B82F6;
    color: #FFFFFF;
    border: none;
    border-radius: 6px;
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
    background-color: #E2E8F0;
    color: #94A3B8;
}

QPushButton#stop-btn {
    background-color: #EF4444;
}

QPushButton#stop-btn:hover {
    background-color: #DC2626;
}

QPushButton#stop-btn:disabled {
    background-color: #E2E8F0;
    color: #94A3B8;
}

QPushButton#success-btn {
    background-color: #10B981;
}

QPushButton#success-btn:hover {
    background-color: #059669;
}

QPushButton#success-btn:disabled {
    background-color: #E2E8F0;
    color: #94A3B8;
}

QPushButton#secondary-btn {
    background-color: transparent;
    color: #3B82F6;
    border: 1.5px solid #BFDBFE;
}

QPushButton#secondary-btn:hover {
    background-color: #EFF6FF;
}

QPushButton#secondary-btn:disabled {
    border-color: #E2E8F0;
    color: #94A3B8;
    background-color: transparent;
}

QPushButton#ghost-btn {
    background-color: transparent;
    color: #64748B;
    border: 1px solid #E2E8F0;
}

QPushButton#ghost-btn:hover {
    background-color: #F8FAFC;
    color: #374151;
}

/* ─── Forms ─────────────────────────────────────────────── */

QLineEdit {
    background-color: #FFFFFF;
    border: 1.5px solid #CBD5E1;
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 13px;
    color: #0F172A;
    min-height: 34px;
}

QLineEdit:focus {
    border-color: #3B82F6;
}

QLineEdit::placeholder {
    color: #94A3B8;
}

/* ─── ComboBox ──────────────────────────────────────────── */

QComboBox {
    background-color: #FFFFFF;
    border: 1.5px solid #CBD5E1;
    border-radius: 6px;
    padding: 6px 12px;
    font-size: 13px;
    color: #0F172A;
    min-height: 34px;
}

QComboBox:focus {
    border-color: #3B82F6;
}

QComboBox::drop-down {
    border: none;
    width: 26px;
}

QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    selection-background-color: #EFF6FF;
    selection-color: #1D4ED8;
    padding: 4px;
}

/* ─── Table ─────────────────────────────────────────────── */

QTableWidget {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    gridline-color: #F1F5F9;
    font-size: 13px;
    outline: 0;
}

QTableWidget::item {
    padding: 10px 14px;
    color: #374151;
    border: none;
}

QTableWidget::item:selected {
    background-color: #EFF6FF;
    color: #1E40AF;
}

QHeaderView::section {
    background-color: #F8FAFC;
    color: #6B7280;
    border: none;
    border-bottom: 1px solid #E2E8F0;
    padding: 10px 14px;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.5px;
}

QTableWidget QTableCornerButton::section {
    background-color: #F8FAFC;
    border: none;
}

/* ─── Scrollbars ────────────────────────────────────────── */

QScrollBar:vertical {
    background: transparent;
    width: 6px;
    margin: 2px 0;
}

QScrollBar::handle:vertical {
    background: #CBD5E1;
    border-radius: 3px;
    min-height: 24px;
}

QScrollBar::handle:vertical:hover {
    background: #94A3B8;
}

QScrollBar::add-line:vertical,
QScrollBar::sub-line:vertical,
QScrollBar::add-page:vertical,
QScrollBar::sub-page:vertical {
    height: 0;
    background: none;
}

QScrollBar:horizontal {
    background: transparent;
    height: 6px;
    margin: 0 2px;
}

QScrollBar::handle:horizontal {
    background: #CBD5E1;
    border-radius: 3px;
    min-width: 24px;
}

QScrollBar::add-line:horizontal,
QScrollBar::sub-line:horizontal,
QScrollBar::add-page:horizontal,
QScrollBar::sub-page:horizontal {
    width: 0;
    background: none;
}

/* ─── Progress bar ──────────────────────────────────────── */

QProgressBar {
    background-color: #E2E8F0;
    border: none;
    border-radius: 4px;
    max-height: 8px;
    text-align: center;
    font-size: 0px;
}

QProgressBar::chunk {
    background-color: #3B82F6;
    border-radius: 4px;
}

/* ─── Separators ────────────────────────────────────────── */

QFrame[frameShape="4"],
QFrame[frameShape="HLine"] {
    color: #E2E8F0;
    max-height: 1px;
}

/* ─── Message boxes ─────────────────────────────────────── */

QMessageBox {
    background-color: #FFFFFF;
}

QMessageBox QLabel {
    color: #374151;
    font-size: 13px;
}

QMessageBox QPushButton {
    min-width: 80px;
}
"""

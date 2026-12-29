import platform
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QApplication
)
from PyQt6.QtCore import Qt, pyqtSignal


class KanekiOverlay(QWidget):
    status_changed = pyqtSignal(str, str)
    message_received = pyqtSignal(str, str)

    def __init__(self):
        super().__init__()
        self._drag_pos = None
        self._last_command = ""
        self._init_ui()

        self.status_changed.connect(self._update_status)
        self.message_received.connect(self._update_text)

    def _init_ui(self):
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedWidth(360)

        font_family = "Segoe UI" if platform.system() == "Windows" else "Sans Serif"

        self.container = QWidget(self)
        self.container.setStyleSheet(f"""
            QWidget {{
                background-color: rgba(18, 18, 22, 225);
                border: 1px solid rgba(220, 38, 38, 140);
                border-radius: 12px;
                color: #E5E7EB;
                font-family: '{font_family}', sans-serif;
            }}
        """)

        layout = QVBoxLayout(self.container)
        layout.setContentsMargins(14, 10, 14, 12)
        layout.setSpacing(8)

        header = QHBoxLayout()
        self.dot = QLabel("[ ]")
        self.dot.setStyleSheet("color: #6B7280; border: none; font-size: 12px; font-weight: bold;")

        self.title = QLabel("JARVIS // Ожидание [F8]")
        self.title.setStyleSheet("font-weight: bold; font-size: 12px; border: none; color: #F3F4F6;")

        btn_close = QPushButton("x")
        btn_close.setFixedSize(20, 20)
        btn_close.setStyleSheet("""
            QPushButton { border: none; color: #9CA3AF; font-weight: bold; font-size: 14px; }
            QPushButton:hover { color: #EF4444; }
        """)
        btn_close.clicked.connect(QApplication.quit)

        header.addWidget(self.dot)
        header.addWidget(self.title)
        header.addStretch()
        header.addWidget(btn_close)
        layout.addLayout(header)

        self.body = QLabel("JARVIS готов. Зажми F8 и говори. F9 — очистка истории.")
        self.body.setWordWrap(True)
        self.body.setStyleSheet("border: none; font-size: 13px; color: #D1D5DB;")
        layout.addWidget(self.body)

        self.btn_copy = QPushButton("Скопировать команду")
        self.btn_copy.setStyleSheet("""
            QPushButton {
                background-color: rgba(220, 38, 38, 45);
                border: 1px solid #DC2626;
                border-radius: 6px;
                padding: 5px;
                color: #FCA5A5;
                font-size: 12px;
            }
            QPushButton:hover { background-color: rgba(220, 38, 38, 90); }
        """)
        self.btn_copy.hide()
        self.btn_copy.clicked.connect(self._copy_command)
        layout.addWidget(self.btn_copy)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(self.container)

        screen = QApplication.primaryScreen().availableGeometry()
        self.adjustSize()
        self.move(screen.width() - self.width() - 20, screen.height() - self.height() - 20)

    def _update_status(self, text: str, color: str):
        self.title.setText(f"JARVIS // {text}")
        self.dot.setStyleSheet(f"color: {color}; border: none; font-size: 12px; font-weight: bold;")

    def _update_text(self, user_text: str, reply: str):
        display_text = f"Вы: {user_text}\n\nКанеки: {reply}"
        self.body.setText(display_text)

        if "Команда:" in reply:
            self._last_command = reply.split("Команда:")[-1].strip().strip("`")
            self.btn_copy.setText(f"Копировать: {self._last_command[:35]}...")
            self.btn_copy.show()
        else:
            self._last_command = ""
            self.btn_copy.hide()

        self.adjustSize()
        screen = QApplication.primaryScreen().availableGeometry()
        new_x = max(20, screen.width() - self.width() - 20)
        new_y = max(20, screen.height() - self.height() - 20)
        self.move(new_x, new_y)


    def _copy_command(self):
        if self._last_command:
            QApplication.clipboard().setText(self._last_command)
            self.btn_copy.setText("Скопировано [OK]")

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if self._drag_pos and event.buttons() == Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None

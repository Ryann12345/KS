from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
from config import COLORS, FONTS


class ConfirmDialog(QDialog):
    confirmed = pyqtSignal()
    cancelled = pyqtSignal()
    
    def __init__(self, title: str, message: str, 
                 confirm_text: str = "确认", cancel_text: str = "取消",
                 is_danger: bool = False, parent=None):
        super().__init__(parent)
        self._is_danger = is_danger
        self._setup_ui(title, message, confirm_text, cancel_text)
        self._setup_connections()
    
    def _setup_ui(self, title: str, message: str, 
                  confirm_text: str, cancel_text: str):
        self.setWindowTitle(title)
        self.setMinimumWidth(360)
        self.setModal(True)
        self.setWindowFlags(
            Qt.Dialog | 
            Qt.WindowTitleHint | 
            Qt.WindowCloseButtonHint
        )
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {COLORS['card_bg']};
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)
        
        message_label = QLabel(message)
        message_label.setWordWrap(True)
        message_font = QFont(FONTS["family"], FONTS["size_normal"])
        message_label.setFont(message_font)
        message_label.setStyleSheet(f"color: {COLORS['text']};")
        layout.addWidget(message_label)
        
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setStyleSheet(f"background-color: {COLORS['border']};")
        layout.addWidget(separator)
        
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.cancel_btn = QPushButton(cancel_text)
        self.cancel_btn.setCursor(Qt.PointingHandCursor)
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['light']};
                color: {COLORS['text']};
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                padding: 8px 16px;
                font-size: {FONTS['size_normal']}px;
            }}
            QPushButton:hover {{
                background-color: {COLORS['hover']};
            }}
        """)
        button_layout.addWidget(self.cancel_btn)
        
        confirm_color = COLORS['danger'] if self._is_danger else COLORS['primary']
        self.confirm_btn = QPushButton(confirm_text)
        self.confirm_btn.setCursor(Qt.PointingHandCursor)
        self.confirm_btn.setMinimumWidth(80)
        self.confirm_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {confirm_color};
                color: {COLORS['white']};
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-size: {FONTS['size_normal']}px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {'#c82333' if self._is_danger else '#3651d4'};
            }}
        """)
        button_layout.addWidget(self.confirm_btn)
        
        layout.addLayout(button_layout)
    
    def _setup_connections(self):
        self.confirm_btn.clicked.connect(self._on_confirm)
        self.cancel_btn.clicked.connect(self._on_cancel)
    
    def _on_confirm(self):
        self.confirmed.emit()
        self.accept()
    
    def _on_cancel(self):
        self.cancelled.emit()
        self.reject()
    
    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self._on_cancel()
        elif event.key() in (Qt.Key_Enter, Qt.Key_Return):
            self._on_confirm()
        else:
            super().keyPressEvent(event)
    
    @staticmethod
    def show_dialog(title: str, message: str, 
                    confirm_text: str = "确认", cancel_text: str = "取消",
                    is_danger: bool = False, parent=None) -> bool:
        dialog = ConfirmDialog(title, message, confirm_text, cancel_text, 
                               is_danger, parent)
        return dialog.exec_() == QDialog.Accepted

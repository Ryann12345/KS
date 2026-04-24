from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton,
    QFrame, QSizePolicy
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
from config import COLORS, FONTS


class EmptyStateWidget(QWidget):
    action_triggered = pyqtSignal()
    
    def __init__(self, icon_text: str, title: str, description: str, 
                 button_text: str = None, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"background-color: {COLORS['card_bg']};")
        self._setup_ui(icon_text, title, description, button_text)
    
    def _setup_ui(self, icon_text: str, title: str, description: str, 
                  button_text: str = None):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 60, 40, 60)
        layout.setSpacing(16)
        layout.setAlignment(Qt.AlignCenter)
        
        icon_label = QLabel(icon_text)
        icon_label.setAlignment(Qt.AlignCenter)
        icon_font = QFont(FONTS["family"], 48)
        icon_label.setFont(icon_font)
        icon_label.setStyleSheet(f"color: {COLORS['text_muted']};")
        layout.addWidget(icon_label)
        
        title_label = QLabel(title)
        title_label.setAlignment(Qt.AlignCenter)
        title_font = QFont(FONTS["family"], FONTS["size_large"])
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet(f"color: {COLORS['text']};")
        layout.addWidget(title_label)
        
        desc_label = QLabel(description)
        desc_label.setAlignment(Qt.AlignCenter)
        desc_label.setWordWrap(True)
        desc_font = QFont(FONTS["family"], FONTS["size_normal"])
        desc_label.setFont(desc_font)
        desc_label.setStyleSheet(f"color: {COLORS['text_muted']};")
        layout.addWidget(desc_label)
        
        if button_text:
            self.action_button = QPushButton(button_text)
            self.action_button.setCursor(Qt.PointingHandCursor)
            self.action_button.setStyleSheet(f"""
                QPushButton {{
                    background-color: {COLORS['primary']};
                    color: {COLORS['white']};
                    border: none;
                    border-radius: 6px;
                    padding: 10px 24px;
                    font-size: {FONTS['size_normal']}px;
                    font-weight: bold;
                }}
                QPushButton:hover {{
                    background-color: #3651d4;
                }}
                QPushButton:pressed {{
                    background-color: #2c42a8;
                }}
            """)
            self.action_button.clicked.connect(self.action_triggered.emit)
            layout.addWidget(self.action_button, 0, Qt.AlignCenter)
        
        layout.addStretch()
    
    def set_button_enabled(self, enabled: bool):
        if hasattr(self, 'action_button'):
            self.action_button.setEnabled(enabled)
    
    def update_content(self, title: str = None, description: str = None):
        layout = self.layout()
        if layout:
            if title is not None:
                title_label = layout.itemAt(2).widget() if layout.count() > 2 else None
                if title_label and isinstance(title_label, QLabel):
                    title_label.setText(title)
            if description is not None:
                desc_label = layout.itemAt(3).widget() if layout.count() > 3 else None
                if desc_label and isinstance(desc_label, QLabel):
                    desc_label.setText(description)

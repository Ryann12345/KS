from datetime import date
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QLineEdit, QTextEdit, QDateEdit,
    QDoubleSpinBox, QFrame, QSpacerItem, QSizePolicy
)
from PyQt5.QtCore import Qt, QDate, pyqtSignal
from PyQt5.QtGui import QFont, QRegExpValidator
from PyQt5.QtCore import QRegExp
from config import COLORS, FONTS, DATE_FORMAT, QT_DATE_FORMAT
from data_manager import Exam


class ExamDialog(QDialog):
    exam_saved = pyqtSignal(object)
    
    def __init__(self, exam: Exam = None, parent=None):
        super().__init__(parent)
        self._exam = exam
        self._is_edit = exam is not None
        self._setup_ui()
        self._setup_connections()
        if exam:
            self._load_exam_data()
    
    def _setup_ui(self):
        title = "编辑考试" if self._is_edit else "新建考试"
        self.setWindowTitle(title)
        self.setMinimumWidth(450)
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
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(20)
        
        title_label = QLabel(title)
        title_font = QFont(FONTS["family"], FONTS["size_large"])
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet(f"color: {COLORS['text']};")
        main_layout.addWidget(title_label)
        
        form_layout = QVBoxLayout()
        form_layout.setSpacing(16)
        
        name_layout = QVBoxLayout()
        name_layout.setSpacing(6)
        name_label = QLabel("考试名称 *")
        name_label.setStyleSheet(f"color: {COLORS['text']}; font-size: {FONTS['size_normal']}px;")
        name_layout.addWidget(name_label)
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("例如：期末考试、期中考试")
        self.name_input.setStyleSheet(f"""
            QLineEdit {{
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                padding: 10px 12px;
                font-size: {FONTS['size_normal']}px;
                background-color: {COLORS['white']};
            }}
            QLineEdit:focus {{
                border-color: {COLORS['primary']};
            }}
        """)
        name_layout.addWidget(self.name_input)
        form_layout.addLayout(name_layout)
        
        subject_layout = QVBoxLayout()
        subject_layout.setSpacing(6)
        subject_label = QLabel("科目 *")
        subject_label.setStyleSheet(f"color: {COLORS['text']}; font-size: {FONTS['size_normal']}px;")
        subject_layout.addWidget(subject_label)
        self.subject_input = QLineEdit()
        self.subject_input.setPlaceholderText("例如：高等数学、英语、计算机网络")
        self.subject_input.setStyleSheet(f"""
            QLineEdit {{
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                padding: 10px 12px;
                font-size: {FONTS['size_normal']}px;
                background-color: {COLORS['white']};
            }}
            QLineEdit:focus {{
                border-color: {COLORS['primary']};
            }}
        """)
        subject_layout.addWidget(self.subject_input)
        form_layout.addLayout(subject_layout)
        
        date_layout = QVBoxLayout()
        date_layout.setSpacing(6)
        date_label = QLabel("考试日期 *")
        date_label.setStyleSheet(f"color: {COLORS['text']}; font-size: {FONTS['size_normal']}px;")
        date_layout.addWidget(date_label)
        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setMinimumDate(QDate.currentDate())
        self.date_input.setDisplayFormat("yyyy-MM-dd")
        self.date_input.setStyleSheet(f"""
            QDateEdit {{
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                padding: 10px 12px;
                font-size: {FONTS['size_normal']}px;
                background-color: {COLORS['white']};
            }}
            QDateEdit:focus {{
                border-color: {COLORS['primary']};
            }}
            QDateEdit::drop-down {{
                border: none;
                padding-right: 8px;
            }}
        """)
        date_layout.addWidget(self.date_input)
        form_layout.addLayout(date_layout)
        
        score_layout = QVBoxLayout()
        score_layout.setSpacing(6)
        score_label = QLabel("目标分数")
        score_label.setStyleSheet(f"color: {COLORS['text']}; font-size: {FONTS['size_normal']}px;")
        score_layout.addWidget(score_label)
        self.score_input = QDoubleSpinBox()
        self.score_input.setRange(0, 1000)
        self.score_input.setDecimals(1)
        self.score_input.setValue(100.0)
        self.score_input.setSuffix(" 分")
        self.score_input.setStyleSheet(f"""
            QDoubleSpinBox {{
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                padding: 10px 12px;
                font-size: {FONTS['size_normal']}px;
                background-color: {COLORS['white']};
            }}
            QDoubleSpinBox:focus {{
                border-color: {COLORS['primary']};
            }}
        """)
        score_layout.addWidget(self.score_input)
        form_layout.addLayout(score_layout)
        
        notes_layout = QVBoxLayout()
        notes_layout.setSpacing(6)
        notes_label = QLabel("备注")
        notes_label.setStyleSheet(f"color: {COLORS['text']}; font-size: {FONTS['size_normal']}px;")
        notes_layout.addWidget(notes_label)
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("添加备注信息...")
        self.notes_input.setMaximumHeight(100)
        self.notes_input.setStyleSheet(f"""
            QTextEdit {{
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                padding: 10px 12px;
                font-size: {FONTS['size_normal']}px;
                background-color: {COLORS['white']};
            }}
            QTextEdit:focus {{
                border-color: {COLORS['primary']};
            }}
        """)
        notes_layout.addWidget(self.notes_input)
        form_layout.addLayout(notes_layout)
        
        main_layout.addLayout(form_layout)
        
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setStyleSheet(f"background-color: {COLORS['border']};")
        main_layout.addWidget(separator)
        
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setCursor(Qt.PointingHandCursor)
        self.cancel_btn.setMinimumWidth(80)
        self.cancel_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['light']};
                color: {COLORS['text']};
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                padding: 10px 20px;
                font-size: {FONTS['size_normal']}px;
            }}
            QPushButton:hover {{
                background-color: {COLORS['hover']};
            }}
        """)
        button_layout.addWidget(self.cancel_btn)
        
        self.save_btn = QPushButton("保存")
        self.save_btn.setCursor(Qt.PointingHandCursor)
        self.save_btn.setMinimumWidth(80)
        self.save_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['primary']};
                color: {COLORS['white']};
                border: none;
                border-radius: 6px;
                padding: 10px 20px;
                font-size: {FONTS['size_normal']}px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #3651d4;
            }}
        """)
        button_layout.addWidget(self.save_btn)
        
        main_layout.addLayout(button_layout)
    
    def _setup_connections(self):
        self.save_btn.clicked.connect(self._on_save)
        self.cancel_btn.clicked.connect(self.reject)
    
    def _load_exam_data(self):
        if self._exam:
            self.name_input.setText(self._exam.name)
            self.subject_input.setText(self._exam.subject)
            exam_date = QDate.fromString(self._exam.date, QT_DATE_FORMAT)
            if exam_date.isValid():
                self.date_input.setDate(exam_date)
            self.score_input.setValue(self._exam.target_score)
            self.notes_input.setText(self._exam.notes)
    
    def _validate_inputs(self) -> bool:
        name = self.name_input.text().strip()
        subject = self.subject_input.text().strip()
        
        if not name:
            self.name_input.setFocus()
            self.name_input.setStyleSheet(f"""
                QLineEdit {{
                    border: 1px solid {COLORS['danger']};
                    border-radius: 6px;
                    padding: 10px 12px;
                    font-size: {FONTS['size_normal']}px;
                    background-color: {COLORS['white']};
                }}
            """)
            return False
        
        if not subject:
            self.subject_input.setFocus()
            self.subject_input.setStyleSheet(f"""
                QLineEdit {{
                    border: 1px solid {COLORS['danger']};
                    border-radius: 6px;
                    padding: 10px 12px;
                    font-size: {FONTS['size_normal']}px;
                    background-color: {COLORS['white']};
                }}
            """)
            return False
        
        return True
    
    def _on_save(self):
        if not self._validate_inputs():
            return
        
        exam_data = {
            "name": self.name_input.text().strip(),
            "subject": self.subject_input.text().strip(),
            "date": self.date_input.date().toString(QT_DATE_FORMAT),
            "target_score": self.score_input.value(),
            "notes": self.notes_input.toPlainText().strip()
        }
        
        self.exam_saved.emit(exam_data)
        self.accept()

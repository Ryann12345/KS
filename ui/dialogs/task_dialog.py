from datetime import date
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QLineEdit, QTextEdit, QDateEdit,
    QDoubleSpinBox, QComboBox, QFrame, QSpacerItem, 
    QSizePolicy
)
from PyQt5.QtCore import Qt, QDate, pyqtSignal
from PyQt5.QtGui import QFont
from config import COLORS, FONTS, DATE_FORMAT, QT_DATE_FORMAT, PRIORITY_MAP
from data_manager import Task, Exam


class TaskDialog(QDialog):
    task_saved = pyqtSignal(object)
    
    def __init__(self, task: Task = None, exam: Exam = None, 
                 exams_list: list = None, parent=None):
        super().__init__(parent)
        self._task = task
        self._exam = exam
        self._exams_list = exams_list or []
        self._is_edit = task is not None
        self._setup_ui()
        self._setup_connections()
        if task:
            self._load_task_data()
    
    def _setup_ui(self):
        title = "编辑任务" if self._is_edit else "新建任务"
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
        
        if not self._exam and self._exams_list:
            exam_layout = QVBoxLayout()
            exam_layout.setSpacing(6)
            exam_label = QLabel("所属考试 *")
            exam_label.setStyleSheet(f"color: {COLORS['text']}; font-size: {FONTS['size_normal']}px;")
            exam_layout.addWidget(exam_label)
            self.exam_combo = QComboBox()
            for exam in self._exams_list:
                self.exam_combo.addItem(f"{exam.name} ({exam.subject})", exam.id)
            self.exam_combo.setStyleSheet(f"""
                QComboBox {{
                    border: 1px solid {COLORS['border']};
                    border-radius: 6px;
                    padding: 10px 12px;
                    font-size: {FONTS['size_normal']}px;
                    background-color: {COLORS['white']};
                }}
                QComboBox:focus {{
                    border-color: {COLORS['primary']};
                }}
                QComboBox::drop-down {{
                    border: none;
                    padding-right: 8px;
                }}
            """)
            exam_layout.addWidget(self.exam_combo)
            form_layout.addLayout(exam_layout)
        else:
            self.exam_combo = None
        
        name_layout = QVBoxLayout()
        name_layout.setSpacing(6)
        name_label = QLabel("任务名称 *")
        name_label.setStyleSheet(f"color: {COLORS['text']}; font-size: {FONTS['size_normal']}px;")
        name_layout.addWidget(name_label)
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("例如：背单词、刷题、整理错题")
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
        
        deadline_layout = QVBoxLayout()
        deadline_layout.setSpacing(6)
        deadline_label = QLabel("截止时间 *")
        deadline_label.setStyleSheet(f"color: {COLORS['text']}; font-size: {FONTS['size_normal']}px;")
        deadline_layout.addWidget(deadline_label)
        self.deadline_input = QDateEdit()
        self.deadline_input.setCalendarPopup(True)
        self.deadline_input.setDate(QDate.currentDate())
        self.deadline_input.setDisplayFormat("yyyy-MM-dd")
        self.deadline_input.setStyleSheet(f"""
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
        deadline_layout.addWidget(self.deadline_input)
        form_layout.addLayout(deadline_layout)
        
        row_layout = QHBoxLayout()
        row_layout.setSpacing(16)
        
        priority_layout = QVBoxLayout()
        priority_layout.setSpacing(6)
        priority_label = QLabel("优先级")
        priority_label.setStyleSheet(f"color: {COLORS['text']}; font-size: {FONTS['size_normal']}px;")
        priority_layout.addWidget(priority_label)
        self.priority_combo = QComboBox()
        for priority, label in PRIORITY_MAP.items():
            self.priority_combo.addItem(label, priority)
        self.priority_combo.setCurrentIndex(1)
        self.priority_combo.setStyleSheet(f"""
            QComboBox {{
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                padding: 10px 12px;
                font-size: {FONTS['size_normal']}px;
                background-color: {COLORS['white']};
            }}
            QComboBox:focus {{
                border-color: {COLORS['primary']};
            }}
            QComboBox::drop-down {{
                border: none;
                padding-right: 8px;
            }}
        """)
        priority_layout.addWidget(self.priority_combo)
        row_layout.addLayout(priority_layout, 1)
        
        hours_layout = QVBoxLayout()
        hours_layout.setSpacing(6)
        hours_label = QLabel("预计耗时")
        hours_label.setStyleSheet(f"color: {COLORS['text']}; font-size: {FONTS['size_normal']}px;")
        hours_layout.addWidget(hours_label)
        self.hours_input = QDoubleSpinBox()
        self.hours_input.setRange(0.5, 100)
        self.hours_input.setDecimals(1)
        self.hours_input.setValue(1.0)
        self.hours_input.setSuffix(" 小时")
        self.hours_input.setSingleStep(0.5)
        self.hours_input.setStyleSheet(f"""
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
        hours_layout.addWidget(self.hours_input)
        row_layout.addLayout(hours_layout, 1)
        
        form_layout.addLayout(row_layout)
        
        notes_layout = QVBoxLayout()
        notes_layout.setSpacing(6)
        notes_label = QLabel("备注")
        notes_label.setStyleSheet(f"color: {COLORS['text']}; font-size: {FONTS['size_normal']}px;")
        notes_layout.addWidget(notes_label)
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("添加备注信息...")
        self.notes_input.setMaximumHeight(80)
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
    
    def _load_task_data(self):
        if self._task:
            self.name_input.setText(self._task.name)
            deadline_date = QDate.fromString(self._task.deadline, QT_DATE_FORMAT)
            if deadline_date.isValid():
                self.deadline_input.setDate(deadline_date)
            
            priority_index = self.priority_combo.findData(self._task.priority)
            if priority_index >= 0:
                self.priority_combo.setCurrentIndex(priority_index)
            
            self.hours_input.setValue(self._task.estimated_hours)
            self.notes_input.setText(self._task.notes)
            
            if self.exam_combo:
                exam_index = self.exam_combo.findData(self._task.exam_id)
                if exam_index >= 0:
                    self.exam_combo.setCurrentIndex(exam_index)
    
    def _validate_inputs(self) -> bool:
        name = self.name_input.text().strip()
        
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
        
        if self.exam_combo and self.exam_combo.currentData() is None:
            return False
        
        return True
    
    def _on_save(self):
        if not self._validate_inputs():
            return
        
        exam_id = self._exam.id if self._exam else self.exam_combo.currentData()
        
        task_data = {
            "exam_id": exam_id,
            "name": self.name_input.text().strip(),
            "deadline": self.deadline_input.date().toString(QT_DATE_FORMAT),
            "priority": self.priority_combo.currentData(),
            "estimated_hours": self.hours_input.value(),
            "notes": self.notes_input.toPlainText().strip()
        }
        
        self.task_saved.emit(task_data)
        self.accept()

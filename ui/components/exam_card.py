from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame, QMenu, QSizePolicy,
    QGraphicsDropShadowEffect, QAction
)
from PyQt5.QtCore import Qt, pyqtSignal, QPoint, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QFont, QCursor, QColor
from config import COLORS, FONTS, get_exam_status, format_date
from data_manager import Exam, DataManager


class ExamCard(QFrame):
    edit_requested = pyqtSignal(object)
    delete_requested = pyqtSignal(object)
    add_task_requested = pyqtSignal(object)
    card_clicked = pyqtSignal(object)
    
    def __init__(self, exam: Exam, parent=None):
        super().__init__(parent)
        self._exam = exam
        self._data_manager = DataManager()
        self._is_selected = False
        self._setup_ui()
        self._setup_connections()
        self._update_display()
    
    def _setup_ui(self):
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(120)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 20))
        shadow.setOffset(0, 3)
        self.setGraphicsEffect(shadow)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(12)
        
        top_row = QHBoxLayout()
        top_row.setSpacing(12)
        
        info_layout = QVBoxLayout()
        info_layout.setSpacing(4)
        
        self.name_label = QLabel()
        name_font = QFont(FONTS["family"], FONTS["size_medium"])
        name_font.setBold(True)
        self.name_label.setFont(name_font)
        info_layout.addWidget(self.name_label)
        
        self.subject_label = QLabel()
        subject_font = QFont(FONTS["family"], FONTS["size_small"])
        self.subject_label.setFont(subject_font)
        info_layout.addWidget(self.subject_label)
        
        top_row.addLayout(info_layout, 1)
        
        days_layout = QVBoxLayout()
        days_layout.setSpacing(2)
        days_layout.setAlignment(Qt.AlignRight | Qt.AlignTop)
        
        self.days_count_label = QLabel()
        days_count_font = QFont(FONTS["family"], FONTS["size_xlarge"])
        days_count_font.setBold(True)
        self.days_count_label.setFont(days_count_font)
        self.days_count_label.setAlignment(Qt.AlignRight)
        days_layout.addWidget(self.days_count_label)
        
        self.days_label = QLabel()
        days_font = QFont(FONTS["family"], FONTS["size_small"])
        self.days_label.setFont(days_font)
        self.days_label.setAlignment(Qt.AlignRight)
        days_layout.addWidget(self.days_label)
        
        top_row.addLayout(days_layout)
        
        main_layout.addLayout(top_row)
        
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(8)
        
        self.date_label = QLabel()
        date_font = QFont(FONTS["family"], FONTS["size_small"])
        self.date_label.setFont(date_font)
        bottom_row.addWidget(self.date_label, 1)
        
        self.task_count_label = QLabel()
        task_count_font = QFont(FONTS["family"], FONTS["size_small"])
        self.task_count_label.setFont(task_count_font)
        bottom_row.addWidget(self.task_count_label)
        
        main_layout.addLayout(bottom_row)
        
        self._update_style()
    
    def _setup_connections(self):
        pass
    
    def _update_style(self):
        days_remaining = self._exam.days_remaining
        status = get_exam_status(days_remaining)
        
        if self._is_selected:
            border_color = COLORS["primary"]
            border_width = 1
            bg_brightness = 1.02
        else:
            border_color = COLORS["border"]
            border_width = 1
            bg_brightness = 1.0
        
        if status == "expired":
            bg_color = COLORS["exam_card"]["expired"]
        elif status == "danger":
            bg_color = COLORS["exam_card"]["danger"]
        elif status == "warning":
            bg_color = COLORS["exam_card"]["warning"]
        else:
            bg_color = COLORS["exam_card"]["normal"]
        
        hover_border = COLORS["primary"] if not self._is_selected else border_color
        
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_color};
                border: {border_width}px solid {border_color};
                border-radius: 10px;
            }}
            QFrame:hover {{
                border-color: {hover_border};
            }}
        """)
    
    def _update_display(self):
        self.name_label.setText(self._exam.name)
        self.subject_label.setText(self._exam.subject)
        self.date_label.setText(f"考试日期: {format_date(self._exam.date)}")
        
        days_remaining = self._exam.days_remaining
        if days_remaining is None:
            self.days_count_label.setText("?")
            self.days_label.setText("日期无效")
            self.days_count_label.setStyleSheet(f"color: {COLORS['text_muted']};")
            self.days_label.setStyleSheet(f"color: {COLORS['text_muted']};")
            self.subject_label.setStyleSheet(f"color: {COLORS['text_muted']};")
            self.date_label.setStyleSheet(f"color: {COLORS['text_muted']};")
        elif days_remaining < 0:
            self.days_count_label.setText(f"{abs(days_remaining)}")
            self.days_label.setText("天前已过期")
            self.days_count_label.setStyleSheet(f"color: {COLORS['secondary']};")
            self.days_label.setStyleSheet(f"color: {COLORS['secondary']};")
            self.subject_label.setStyleSheet(f"color: {COLORS['text_muted']};")
            self.date_label.setStyleSheet(f"color: {COLORS['text_muted']};")
            self.name_label.setStyleSheet(f"color: {COLORS['text_muted']};")
        elif days_remaining == 0:
            self.days_count_label.setText("今天")
            self.days_label.setText("")
            self.days_count_label.setStyleSheet(f"color: {COLORS['danger']};")
            self.days_label.setStyleSheet(f"color: {COLORS['danger']};")
            self.name_label.setStyleSheet(f"color: {COLORS['text']};")
            self.subject_label.setStyleSheet(f"color: {COLORS['text_muted']};")
            self.date_label.setStyleSheet(f"color: {COLORS['text_muted']};")
        else:
            self.days_count_label.setText(f"{days_remaining}")
            self.days_label.setText("天剩余")
            if days_remaining <= 3:
                self.days_count_label.setStyleSheet(f"color: {COLORS['danger']};")
                self.days_label.setStyleSheet(f"color: {COLORS['danger']};")
            elif days_remaining <= 7:
                self.days_count_label.setStyleSheet(f"color: {COLORS['warning']};")
                self.days_label.setStyleSheet(f"color: {COLORS['warning']};")
            else:
                self.days_count_label.setStyleSheet(f"color: {COLORS['primary']};")
                self.days_label.setStyleSheet(f"color: {COLORS['text_muted']};")
            self.name_label.setStyleSheet(f"color: {COLORS['text']};")
            self.subject_label.setStyleSheet(f"color: {COLORS['text_muted']};")
            self.date_label.setStyleSheet(f"color: {COLORS['text_muted']};")
        
        tasks = self._data_manager.get_tasks_by_exam(self._exam.id)
        total_tasks = len(tasks)
        completed_tasks = sum(1 for t in tasks if t.completed)
        pending_tasks = total_tasks - completed_tasks
        
        if total_tasks > 0:
            self.task_count_label.setText(f"任务: {completed_tasks}/{total_tasks}")
            if pending_tasks > 0:
                self.task_count_label.setStyleSheet(f"color: {COLORS['warning']};")
            else:
                self.task_count_label.setStyleSheet(f"color: {COLORS['success']};")
        else:
            self.task_count_label.setText("暂无任务")
            self.task_count_label.setStyleSheet(f"color: {COLORS['text_muted']};")
        
        self._update_style()
    
    def set_selected(self, selected: bool):
        self._is_selected = selected
        self._update_style()
    
    def get_exam(self) -> Exam:
        return self._exam
    
    def update_exam(self, exam: Exam):
        self._exam = exam
        self._update_display()
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.card_clicked.emit(self._exam)
        elif event.button() == Qt.RightButton:
            self._show_context_menu(event.pos())
        super().mousePressEvent(event)
    
    def _show_context_menu(self, pos: QPoint):
        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{
                background-color: {COLORS['card_bg']};
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                padding: 4px;
            }}
            QMenu::item {{
                padding: 8px 20px;
                border-radius: 4px;
                color: {COLORS['text']};
                font-size: {FONTS['size_normal']}px;
            }}
            QMenu::item:selected {{
                background-color: {COLORS['primary_light']};
                color: {COLORS['primary']};
            }}
        """)
        
        add_task_action = QAction("➕ 添加任务", self)
        add_task_action.triggered.connect(lambda: self.add_task_requested.emit(self._exam))
        menu.addAction(add_task_action)
        
        menu.addSeparator()
        
        edit_action = QAction("✏️ 编辑", self)
        edit_action.triggered.connect(lambda: self.edit_requested.emit(self._exam))
        menu.addAction(edit_action)
        
        delete_action = QAction("🗑️ 删除", self)
        delete_action.triggered.connect(lambda: self.delete_requested.emit(self._exam))
        menu.addAction(delete_action)
        
        menu.exec(self.mapToGlobal(pos))
    
    def refresh(self):
        self._update_display()

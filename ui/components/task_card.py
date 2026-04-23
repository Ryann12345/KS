from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame, QMenu, QSizePolicy,
    QGraphicsDropShadowEffect, QCheckBox, QAction
)
from PyQt5.QtCore import Qt, pyqtSignal, QPoint, QSize
from PyQt5.QtGui import QFont, QCursor, QColor, QFontMetrics
from config import COLORS, FONTS, PRIORITY_MAP, PRIORITY_COLORS, format_date
from data_manager import Task, DataManager, Exam


class TaskCard(QFrame):
    edit_requested = pyqtSignal(object)
    delete_requested = pyqtSignal(object)
    toggle_completed = pyqtSignal(object, bool)
    
    def __init__(self, task: Task, exam: Exam = None, parent=None):
        super().__init__(parent)
        self._task = task
        self._exam = exam
        self._data_manager = DataManager()
        self._setup_ui()
        self._setup_connections()
        self._update_display()
    
    def _setup_ui(self):
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(70)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(8)
        shadow.setColor(QColor(0, 0, 0, 15))
        shadow.setOffset(0, 2)
        self.setGraphicsEffect(shadow)
        
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(12)
        
        self.complete_check = QCheckBox()
        self.complete_check.setFixedSize(20, 20)
        self.complete_check.setCursor(Qt.PointingHandCursor)
        self.complete_check.setStyleSheet(f"""
            QCheckBox {{
                spacing: 0px;
            }}
            QCheckBox::indicator {{
                width: 18px;
                height: 18px;
                border: 2px solid {COLORS['border']};
                border-radius: 9px;
                background-color: {COLORS['white']};
            }}
            QCheckBox::indicator:checked {{
                background-color: {COLORS['success']};
                border-color: {COLORS['success']};
                image: url(data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTIiIGhlaWdodD0iMTIiIHZpZXdCb3g9IjAgMCAxMiAxMiIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPHBhdGggZD0iTTEwIDNMNSA4TDIgNSIgc3Ryb2tlPSJ3aGl0ZSIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiLz4KPC9zdmc+);
            }}
            QCheckBox::indicator:hover {{
                border-color: {COLORS['primary']};
            }}
        """)
        main_layout.addWidget(self.complete_check)
        
        content_layout = QVBoxLayout()
        content_layout.setSpacing(4)
        
        name_row = QHBoxLayout()
        name_row.setSpacing(8)
        
        self.name_label = QLabel()
        name_font = QFont(FONTS["family"], FONTS["size_normal"])
        self.name_label.setFont(name_font)
        name_row.addWidget(self.name_label, 1)
        
        self.priority_label = QLabel()
        priority_font = QFont(FONTS["family"], FONTS["size_small"])
        priority_font.setBold(True)
        self.priority_label.setFont(priority_font)
        self.priority_label.setFixedHeight(20)
        name_row.addWidget(self.priority_label)
        
        content_layout.addLayout(name_row)
        
        info_row = QHBoxLayout()
        info_row.setSpacing(12)
        
        self.deadline_label = QLabel()
        deadline_font = QFont(FONTS["family"], FONTS["size_small"])
        self.deadline_label.setFont(deadline_font)
        info_row.addWidget(self.deadline_label)
        
        self.hours_label = QLabel()
        hours_font = QFont(FONTS["family"], FONTS["size_small"])
        self.hours_label.setFont(hours_font)
        info_row.addWidget(self.hours_label)
        
        if self._exam:
            self.exam_label = QLabel()
            exam_font = QFont(FONTS["family"], FONTS["size_small"])
            self.exam_label.setFont(exam_font)
            info_row.addWidget(self.exam_label)
        
        info_row.addStretch()
        
        content_layout.addLayout(info_row)
        
        main_layout.addLayout(content_layout, 1)
        
        self.action_button = QPushButton("⋮")
        self.action_button.setFixedSize(28, 28)
        self.action_button.setCursor(Qt.PointingHandCursor)
        self.action_button.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {COLORS['text_muted']};
                border: none;
                border-radius: 6px;
                font-size: 16px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {COLORS['hover']};
                color: {COLORS['text']};
            }}
        """)
        main_layout.addWidget(self.action_button)
    
    def _setup_connections(self):
        self.complete_check.stateChanged.connect(self._on_toggle_complete)
        self.action_button.clicked.connect(self._show_context_menu)
    
    def _update_display(self):
        self.name_label.setText(self._task.name)
        self.complete_check.setChecked(self._task.completed)
        
        priority = self._task.priority
        priority_label = PRIORITY_MAP.get(priority, "中")
        priority_color = PRIORITY_COLORS.get(priority, COLORS["secondary"])
        
        self.priority_label.setText(f" {priority_label} ")
        self.priority_label.setStyleSheet(f"""
            QLabel {{
                background-color: {priority_color};
                color: {COLORS['white']};
                border-radius: 4px;
                padding: 2px 6px;
            }}
        """)
        
        days_remaining = self._task.days_remaining
        if days_remaining is None:
            deadline_text = "日期无效"
            deadline_color = COLORS["text_muted"]
        elif days_remaining < 0:
            deadline_text = f"已逾期 {abs(days_remaining)} 天"
            deadline_color = COLORS["danger"]
        elif days_remaining == 0:
            deadline_text = "今天截止"
            deadline_color = COLORS["warning"]
        elif days_remaining <= 3:
            deadline_text = f"{days_remaining} 天后截止"
            deadline_color = COLORS["warning"]
        else:
            deadline_text = f"截止: {format_date(self._task.deadline)}"
            deadline_color = COLORS["text_muted"]
        
        self.deadline_label.setText(deadline_text)
        self.deadline_label.setStyleSheet(f"color: {deadline_color};")
        
        self.hours_label.setText(f"预计 {self._task.estimated_hours} 小时")
        self.hours_label.setStyleSheet(f"color: {COLORS['text_muted']};")
        
        if self._exam:
            self.exam_label.setText(f"[{self._exam.subject}]")
            self.exam_label.setStyleSheet(f"color: {COLORS['primary']};")
        
        if self._task.completed:
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: {COLORS['light']};
                    border: 1px solid {COLORS['border']};
                    border-radius: 8px;
                }}
            """)
            name_font = QFont(FONTS["family"], FONTS["size_normal"])
            name_font.setStrikeOut(True)
            self.name_label.setFont(name_font)
            self.name_label.setStyleSheet(f"color: {COLORS['text_muted']};")
        elif self._task.is_expired:
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: {COLORS['exam_card']['danger']};
                    border: 1px solid {COLORS['danger']};
                    border-radius: 8px;
                }}
            """)
            name_font = QFont(FONTS["family"], FONTS["size_normal"])
            self.name_label.setFont(name_font)
            self.name_label.setStyleSheet(f"color: {COLORS['text']};")
        elif self._task.is_today:
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: {COLORS['primary_light']};
                    border: 1px solid {COLORS['primary']};
                    border-radius: 8px;
                }}
            """)
            name_font = QFont(FONTS["family"], FONTS["size_normal"])
            name_font.setBold(True)
            self.name_label.setFont(name_font)
            self.name_label.setStyleSheet(f"color: {COLORS['text']};")
        else:
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: {COLORS['white']};
                    border: 1px solid {COLORS['border']};
                    border-radius: 8px;
                }}
                QFrame:hover {{
                    border-color: {COLORS['primary']};
                }}
            """)
            name_font = QFont(FONTS["family"], FONTS["size_normal"])
            self.name_label.setFont(name_font)
            self.name_label.setStyleSheet(f"color: {COLORS['text']};")
    
    def _on_toggle_complete(self, state):
        is_checked = state == Qt.Checked
        self.toggle_completed.emit(self._task, is_checked)
    
    def _show_context_menu(self):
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
        
        toggle_text = "标记为未完成" if self._task.completed else "标记为已完成"
        toggle_action = QAction(f"✓ {toggle_text}", self)
        toggle_action.triggered.connect(lambda: self._toggle_complete_manually())
        menu.addAction(toggle_action)
        
        menu.addSeparator()
        
        edit_action = QAction("✏️ 编辑", self)
        edit_action.triggered.connect(lambda: self.edit_requested.emit(self._task))
        menu.addAction(edit_action)
        
        delete_action = QAction("🗑️ 删除", self)
        delete_action.triggered.connect(lambda: self.delete_requested.emit(self._task))
        menu.addAction(delete_action)
        
        button_pos = self.action_button.pos()
        global_pos = self.mapToGlobal(button_pos)
        menu.exec(global_pos)
    
    def _toggle_complete_manually(self):
        new_state = not self._task.completed
        self.toggle_completed.emit(self._task, new_state)
    
    def get_task(self) -> Task:
        return self._task
    
    def update_task(self, task: Task):
        self._task = task
        self._update_display()
    
    def refresh(self):
        self._update_display()

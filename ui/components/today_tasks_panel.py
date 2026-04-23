from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QFrame, QScrollArea, QSizePolicy
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor
from config import COLORS, FONTS
from data_manager import DataManager
from .task_card import TaskCard
from .empty_state import EmptyStateWidget


class TodayTasksPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._data_manager = DataManager()
        self._task_widgets = []
        self._setup_ui()
    
    def _setup_ui(self):
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['card_bg']};
                border: 1px solid {COLORS['border']};
                border-radius: 10px;
            }}
        """)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(12)
        
        header_layout = QHBoxLayout()
        header_layout.setSpacing(8)
        
        icon_label = QLabel("📅")
        icon_label.setStyleSheet("font-size: 20px;")
        header_layout.addWidget(icon_label)
        
        title_label = QLabel("今日任务")
        title_font = QFont(FONTS["family"], FONTS["size_large"])
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet(f"color: {COLORS['text']};")
        header_layout.addWidget(title_label)
        
        self._count_label = QLabel()
        count_font = QFont(FONTS["family"], FONTS["size_small"])
        self._count_label.setFont(count_font)
        self._count_label.setStyleSheet(f"color: {COLORS['primary']}; background-color: {COLORS['primary_light']}; padding: 2px 8px; border-radius: 8px;")
        header_layout.addWidget(self._count_label)
        
        header_layout.addStretch()
        
        main_layout.addLayout(header_layout)
        
        self._scroll_area = QScrollArea()
        self._scroll_area.setWidgetResizable(True)
        self._scroll_area.setFrameShape(QFrame.NoFrame)
        self._scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._scroll_area.setStyleSheet(f"""
            QScrollArea {{
                background-color: transparent;
            }}
            QScrollBar:vertical {{
                background-color: transparent;
                width: 8px;
                margin: 0px;
            }}
            QScrollBar::handle:vertical {{
                background-color: {COLORS['border']};
                border-radius: 4px;
                min-height: 30px;
            }}
            QScrollBar::handle:vertical:hover {{
                background-color: {COLORS['text_muted']};
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
                background-color: transparent;
            }}
        """)
        
        self._scroll_content = QWidget()
        self._task_layout = QVBoxLayout(self._scroll_content)
        self._task_layout.setContentsMargins(0, 0, 0, 0)
        self._task_layout.setSpacing(12)
        self._task_layout.setAlignment(Qt.AlignTop)
        
        self._scroll_area.setWidget(self._scroll_content)
        main_layout.addWidget(self._scroll_area, 1)
        
        self._empty_state = EmptyStateWidget(
            "🎯",
            "今天没有任务",
            "添加一些任务到今天的计划中，开始你的复习之旅吧！",
            parent=self._scroll_content
        )
        self._empty_state.hide()
        self._task_layout.addWidget(self._empty_state)
        
        self.refresh()
    
    def refresh(self):
        for widget in self._task_widgets:
            widget.setParent(None)
            widget.deleteLater()
        self._task_widgets = []
        
        today_tasks = self._data_manager.get_today_tasks()
        expired_tasks = self._data_manager.get_expired_tasks()
        
        if not today_tasks and not expired_tasks:
            self._count_label.hide()
            self._empty_state.show()
            return
        
        self._empty_state.hide()
        
        if expired_tasks:
            expired_header = QLabel(f"⚠️ 已逾期任务 ({len(expired_tasks)})")
            expired_header_font = QFont(FONTS["family"], FONTS["size_medium"])
            expired_header_font.setBold(True)
            expired_header.setFont(expired_header_font)
            expired_header.setStyleSheet(f"color: {COLORS['danger']};")
            self._task_layout.addWidget(expired_header)
            
            for task in expired_tasks:
                exam = self._data_manager.get_exam(task.exam_id)
                task_widget = TaskCard(task, exam)
                task_widget.edit_requested.connect(self._on_edit_task)
                task_widget.delete_requested.connect(self._on_delete_task)
                task_widget.toggle_completed.connect(self._on_toggle_task)
                self._task_widgets.append(task_widget)
                self._task_layout.addWidget(task_widget)
        
        if today_tasks:
            if expired_tasks:
                separator = QFrame()
                separator.setFrameShape(QFrame.HLine)
                separator.setStyleSheet(f"background-color: {COLORS['border']};")
                self._task_layout.addWidget(separator)
            
            today_header = QLabel(f"📌 今日截止 ({len(today_tasks)})")
            today_header_font = QFont(FONTS["family"], FONTS["size_medium"])
            today_header_font.setBold(True)
            today_header.setFont(today_header_font)
            today_header.setStyleSheet(f"color: {COLORS['primary']};")
            self._task_layout.addWidget(today_header)
            
            for task in today_tasks:
                exam = self._data_manager.get_exam(task.exam_id)
                task_widget = TaskCard(task, exam)
                task_widget.edit_requested.connect(self._on_edit_task)
                task_widget.delete_requested.connect(self._on_delete_task)
                task_widget.toggle_completed.connect(self._on_toggle_task)
                self._task_widgets.append(task_widget)
                self._task_layout.addWidget(task_widget)
        
        total_count = len(today_tasks) + len(expired_tasks)
        self._count_label.setText(f"{total_count} 个任务")
        self._count_label.show()
    
    def _on_edit_task(self, task):
        from ui.dialogs import TaskDialog
        exam = self._data_manager.get_exam(task.exam_id)
        dialog = TaskDialog(task, exam, parent=self)
        if dialog.exec_():
            pass
    
    def _on_delete_task(self, task):
        from ui.dialogs import ConfirmDialog
        if ConfirmDialog.show_dialog(
            "删除任务",
            f"确定要删除任务「{task.name}」吗？此操作无法撤销。",
            "删除", "取消",
            is_danger=True,
            parent=self
        ):
            self._data_manager.delete_task(task.id)
    
    def _on_toggle_task(self, task, completed):
        self._data_manager.update_task(task.id, completed=completed)

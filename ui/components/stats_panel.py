from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QFrame, QGridLayout, QScrollArea, QSizePolicy
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor
from config import COLORS, FONTS
from data_manager import DataManager


class StatsPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._data_manager = DataManager()
        self._setup_ui()
    
    def _setup_ui(self):
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['card_bg']};
                border: none;
                border-radius: 12px;
            }}
        """)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 16, 20, 20)
        main_layout.setSpacing(12)
        
        header_layout = QHBoxLayout()
        header_layout.setSpacing(8)
        
        icon_label = QLabel("📊")
        icon_label.setStyleSheet("font-size: 18px;")
        header_layout.addWidget(icon_label)
        
        title_label = QLabel("统计概览")
        title_font = QFont(FONTS["family"], FONTS["size_medium"])
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet(f"color: {COLORS['text']};")
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        main_layout.addLayout(header_layout)
        
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setStyleSheet(f"background-color: {COLORS['border']};")
        separator.setFixedHeight(1)
        main_layout.addWidget(separator)
        
        stats_grid = QGridLayout()
        stats_grid.setSpacing(16)
        
        self._exam_stat = self._create_stat_item("考试", "0", COLORS["primary"])
        stats_grid.addWidget(self._exam_stat, 0, 0)
        
        self._active_exam_stat = self._create_stat_item("进行中", "0", COLORS["info"])
        stats_grid.addWidget(self._active_exam_stat, 0, 1)
        
        self._task_stat = self._create_stat_item("任务", "0", COLORS["primary"])
        stats_grid.addWidget(self._task_stat, 0, 2)
        
        self._completed_stat = self._create_stat_item("已完成", "0", COLORS["success"])
        stats_grid.addWidget(self._completed_stat, 1, 0)
        
        self._pending_stat = self._create_stat_item("待完成", "0", COLORS["warning"])
        stats_grid.addWidget(self._pending_stat, 1, 1)
        
        self._expired_stat = self._create_stat_item("已逾期", "0", COLORS["danger"])
        stats_grid.addWidget(self._expired_stat, 1, 2)
        
        main_layout.addLayout(stats_grid)
        
        separator2 = QFrame()
        separator2.setFrameShape(QFrame.HLine)
        separator2.setStyleSheet(f"background-color: {COLORS['border']};")
        separator2.setFixedHeight(1)
        main_layout.addWidget(separator2)
        
        progress_layout = QVBoxLayout()
        progress_layout.setSpacing(8)
        
        progress_header = QHBoxLayout()
        progress_header.setSpacing(8)
        
        progress_title = QLabel("整体进度")
        progress_title_font = QFont(FONTS["family"], FONTS["size_small"])
        progress_title_font.setBold(True)
        progress_title.setFont(progress_title_font)
        progress_title.setStyleSheet(f"color: {COLORS['text']};")
        progress_header.addWidget(progress_title)
        
        self._progress_percent_label = QLabel("0%")
        progress_percent_font = QFont(FONTS["family"], FONTS["size_small"])
        progress_percent_font.setBold(True)
        self._progress_percent_label.setFont(progress_percent_font)
        self._progress_percent_label.setStyleSheet(f"color: {COLORS['success']};")
        progress_header.addWidget(self._progress_percent_label)
        
        progress_header.addStretch()
        
        progress_layout.addLayout(progress_header)
        
        self._progress_bar_frame = QFrame()
        self._progress_bar_frame.setFixedHeight(8)
        self._progress_bar_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['light']};
                border-radius: 4px;
            }}
        """)
        
        self._progress_fill = QFrame(self._progress_bar_frame)
        self._progress_fill.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['success']};
                border-radius: 4px;
            }}
        """)
        
        progress_layout.addWidget(self._progress_bar_frame)
        
        self._progress_text = QLabel()
        progress_text_font = QFont(FONTS["family"], FONTS["size_small"])
        self._progress_text.setFont(progress_text_font)
        self._progress_text.setStyleSheet(f"color: {COLORS['text_muted']};")
        progress_layout.addWidget(self._progress_text)
        
        main_layout.addLayout(progress_layout)
        
        main_layout.addStretch()
        
        self.refresh()
    
    def _create_stat_item(self, label: str, value: str, color: str) -> QWidget:
        item = QWidget()
        layout = QVBoxLayout(item)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)
        
        value_label = QLabel(value)
        value_font = QFont(FONTS["family"], FONTS["size_large"])
        value_font.setBold(True)
        value_label.setFont(value_font)
        value_label.setStyleSheet(f"color: {color};")
        layout.addWidget(value_label)
        
        label_label = QLabel(label)
        label_font = QFont(FONTS["family"], FONTS["size_small"])
        label_label.setFont(label_font)
        label_label.setStyleSheet(f"color: {COLORS['text_muted']};")
        layout.addWidget(label_label)
        
        return item
    
    def _update_stat_item(self, item: QWidget, value: str):
        layout = item.layout()
        if layout and layout.count() > 0:
            value_label = layout.itemAt(0).widget()
            if value_label:
                value_label.setText(value)
    
    def refresh(self):
        stats = self._data_manager.get_statistics()
        
        self._update_stat_item(self._exam_stat, str(stats["total_exams"]))
        self._update_stat_item(self._active_exam_stat, str(stats["active_exams"]))
        self._update_stat_item(self._task_stat, str(stats["total_tasks"]))
        self._update_stat_item(self._completed_stat, str(stats["completed_tasks"]))
        self._update_stat_item(self._pending_stat, str(stats["pending_tasks"]))
        self._update_stat_item(self._expired_stat, str(stats["expired_tasks"]))
        
        total_tasks = stats["total_tasks"]
        completed_tasks = stats["completed_tasks"]
        
        if total_tasks > 0:
            progress_percent = int((completed_tasks / total_tasks) * 100)
            self._progress_text.setText(f"已完成 {completed_tasks}/{total_tasks} 个任务")
        else:
            progress_percent = 0
            self._progress_text.setText("暂无任务")
        
        self._progress_percent_label.setText(f"{progress_percent}%")
        
        bar_width = self._progress_bar_frame.width()
        if bar_width < 10:
            bar_width = 250
        
        fill_width = int(bar_width * progress_percent / 100)
        if fill_width < 8 and progress_percent > 0:
            fill_width = 8
        
        self._progress_fill.setFixedSize(fill_width, 8)

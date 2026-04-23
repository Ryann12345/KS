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
                border: 1px solid {COLORS['border']};
                border-radius: 10px;
            }}
        """)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(16)
        
        title_label = QLabel("统计概览")
        title_font = QFont(FONTS["family"], FONTS["size_large"])
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet(f"color: {COLORS['text']};")
        main_layout.addWidget(title_label)
        
        stats_grid = QGridLayout()
        stats_grid.setSpacing(12)
        
        self._exam_stat = self._create_stat_card("考试总数", "0", COLORS["primary"])
        stats_grid.addWidget(self._exam_stat, 0, 0)
        
        self._active_exam_stat = self._create_stat_card("进行中", "0", COLORS["info"])
        stats_grid.addWidget(self._active_exam_stat, 0, 1)
        
        self._task_stat = self._create_stat_card("任务总数", "0", COLORS["primary"])
        stats_grid.addWidget(self._task_stat, 1, 0)
        
        self._completed_stat = self._create_stat_card("已完成", "0", COLORS["success"])
        stats_grid.addWidget(self._completed_stat, 1, 1)
        
        self._pending_stat = self._create_stat_card("待完成", "0", COLORS["warning"])
        stats_grid.addWidget(self._pending_stat, 2, 0)
        
        self._expired_stat = self._create_stat_card("已逾期", "0", COLORS["danger"])
        stats_grid.addWidget(self._expired_stat, 2, 1)
        
        main_layout.addLayout(stats_grid)
        
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setStyleSheet(f"background-color: {COLORS['border']};")
        main_layout.addWidget(separator)
        
        progress_title = QLabel("整体进度")
        progress_title_font = QFont(FONTS["family"], FONTS["size_medium"])
        progress_title_font.setBold(True)
        progress_title.setFont(progress_title_font)
        progress_title.setStyleSheet(f"color: {COLORS['text']};")
        main_layout.addWidget(progress_title)
        
        progress_layout = QVBoxLayout()
        progress_layout.setSpacing(8)
        
        self._progress_bar_frame = QFrame()
        self._progress_bar_frame.setFixedHeight(24)
        self._progress_bar_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['light']};
                border-radius: 12px;
            }}
        """)
        
        self._progress_fill = QFrame(self._progress_bar_frame)
        self._progress_fill.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['success']};
                border-radius: 12px;
            }}
        """)
        
        self._progress_label = QLabel("0%")
        self._progress_label.setAlignment(Qt.AlignCenter)
        progress_label_font = QFont(FONTS["family"], FONTS["size_small"])
        progress_label_font.setBold(True)
        self._progress_label.setFont(progress_label_font)
        self._progress_label.setStyleSheet(f"color: {COLORS['white']};")
        
        progress_layout.addWidget(self._progress_bar_frame)
        
        self._progress_text = QLabel()
        progress_text_font = QFont(FONTS["family"], FONTS["size_small"])
        self._progress_text.setFont(progress_text_font)
        self._progress_text.setStyleSheet(f"color: {COLORS['text_muted']};")
        self._progress_text.setAlignment(Qt.AlignCenter)
        progress_layout.addWidget(self._progress_text)
        
        main_layout.addLayout(progress_layout)
        
        main_layout.addStretch()
        
        self.refresh()
    
    def _create_stat_card(self, label: str, value: str, color: str) -> QFrame:
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['light']};
                border-radius: 8px;
                padding: 8px;
            }}
        """)
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(4)
        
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
        
        return card
    
    def _update_stat_card(self, card: QFrame, value: str):
        layout = card.layout()
        if layout and layout.count() > 0:
            value_label = layout.itemAt(0).widget()
            if value_label:
                value_label.setText(value)
    
    def refresh(self):
        stats = self._data_manager.get_statistics()
        
        self._update_stat_card(self._exam_stat, str(stats["total_exams"]))
        self._update_stat_card(self._active_exam_stat, str(stats["active_exams"]))
        self._update_stat_card(self._task_stat, str(stats["total_tasks"]))
        self._update_stat_card(self._completed_stat, str(stats["completed_tasks"]))
        self._update_stat_card(self._pending_stat, str(stats["pending_tasks"]))
        self._update_stat_card(self._expired_stat, str(stats["expired_tasks"]))
        
        total_tasks = stats["total_tasks"]
        completed_tasks = stats["completed_tasks"]
        
        if total_tasks > 0:
            progress_percent = int((completed_tasks / total_tasks) * 100)
            self._progress_text.setText(f"已完成 {completed_tasks}/{total_tasks} 个任务")
        else:
            progress_percent = 0
            self._progress_text.setText("暂无任务")
        
        self._progress_label.setText(f"{progress_percent}%")
        
        bar_width = self._progress_bar_frame.width()
        if bar_width < 10:
            bar_width = 200
        
        fill_width = int(bar_width * progress_percent / 100)
        if fill_width < 24 and progress_percent > 0:
            fill_width = 24
        
        self._progress_fill.setFixedSize(fill_width, 24)
        
        label_width = self._progress_label.sizeHint().width()
        if progress_percent > 20:
            self._progress_label.setParent(self._progress_fill)
            self._progress_label.setGeometry(
                max(0, fill_width - label_width - 8), 0,
                min(label_width, fill_width), 24
            )
            self._progress_label.setStyleSheet(f"color: {COLORS['white']};")
        else:
            self._progress_label.setParent(self._progress_bar_frame)
            self._progress_label.setGeometry(
                fill_width + 8, 0, label_width, 24
            )
            self._progress_label.setStyleSheet(f"color: {COLORS['text']};")

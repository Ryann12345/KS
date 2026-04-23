from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QFrame, QScrollArea, QSizePolicy
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor
from config import COLORS, FONTS, get_risk_level, format_date
from data_manager import DataManager


class RiskAlertPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._data_manager = DataManager()
        self._alert_widgets = []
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
        
        icon_label = QLabel("⚠️")
        icon_label.setStyleSheet("font-size: 20px;")
        header_layout.addWidget(icon_label)
        
        title_label = QLabel("风险提醒")
        title_font = QFont(FONTS["family"], FONTS["size_large"])
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet(f"color: {COLORS['text']};")
        header_layout.addWidget(title_label)
        
        self._count_label = QLabel()
        count_font = QFont(FONTS["family"], FONTS["size_small"])
        self._count_label.setFont(count_font)
        self._count_label.setStyleSheet(f"color: {COLORS['danger']}; background-color: {COLORS['exam_card']['danger']}; padding: 2px 8px; border-radius: 8px;")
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
        self._alert_layout = QVBoxLayout(self._scroll_content)
        self._alert_layout.setContentsMargins(0, 0, 0, 0)
        self._alert_layout.setSpacing(12)
        self._alert_layout.setAlignment(Qt.AlignTop)
        
        self._scroll_area.setWidget(self._scroll_content)
        main_layout.addWidget(self._scroll_area, 1)
        
        self._safe_state = QLabel("✅ 所有考试进度良好！")
        safe_state_font = QFont(FONTS["family"], FONTS["size_medium"])
        self._safe_state.setFont(safe_state_font)
        self._safe_state.setStyleSheet(f"color: {COLORS['success']};")
        self._safe_state.setAlignment(Qt.AlignCenter)
        self._alert_layout.addWidget(self._safe_state)
        
        self.refresh()
    
    def _create_risk_card(self, exam, risk_level, stats):
        card = QFrame()
        
        if risk_level == "high":
            bg_color = COLORS["exam_card"]["danger"]
            border_color = COLORS["danger"]
            risk_icon = "🔴"
            risk_text = "高风险"
        elif risk_level == "medium":
            bg_color = COLORS["exam_card"]["warning"]
            border_color = COLORS["warning"]
            risk_icon = "🟡"
            risk_text = "中风险"
        else:
            bg_color = COLORS["light"]
            border_color = COLORS["border"]
            risk_icon = "🟢"
            risk_text = "低风险"
        
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_color};
                border: 2px solid {border_color};
                border-radius: 8px;
                padding: 12px;
            }}
        """)
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)
        
        header_layout = QHBoxLayout()
        header_layout.setSpacing(8)
        
        exam_name_label = QLabel(exam.name)
        exam_name_font = QFont(FONTS["family"], FONTS["size_medium"])
        exam_name_font.setBold(True)
        exam_name_label.setFont(exam_name_font)
        exam_name_label.setStyleSheet(f"color: {COLORS['text']};")
        header_layout.addWidget(exam_name_label, 1)
        
        risk_label = QLabel(f"{risk_icon} {risk_text}")
        risk_font = QFont(FONTS["family"], FONTS["size_small"])
        risk_font.setBold(True)
        risk_label.setFont(risk_font)
        risk_label.setStyleSheet(f"color: {border_color};")
        header_layout.addWidget(risk_label)
        
        layout.addLayout(header_layout)
        
        subject_label = QLabel(f"📚 {exam.subject}")
        subject_font = QFont(FONTS["family"], FONTS["size_small"])
        subject_label.setFont(subject_font)
        subject_label.setStyleSheet(f"color: {COLORS['text_muted']};")
        layout.addWidget(subject_label)
        
        days_remaining = exam.days_remaining
        if days_remaining is not None and days_remaining >= 0:
            days_label = QLabel(f"⏰ 剩余 {days_remaining} 天")
        else:
            days_label = QLabel(f"⏰ 考试日期: {format_date(exam.date)}")
        days_font = QFont(FONTS["family"], FONTS["size_small"])
        days_label.setFont(days_font)
        days_label.setStyleSheet(f"color: {COLORS['text_muted']};")
        layout.addWidget(days_label)
        
        progress_text = f"任务进度: {stats['completed']}/{stats['total']} ({int(stats['completion_rate'] * 100)}%)"
        progress_label = QLabel(progress_text)
        progress_font = QFont(FONTS["family"], FONTS["size_small"])
        progress_font.setBold(True)
        progress_label.setFont(progress_font)
        progress_label.setStyleSheet(f"color: {border_color};")
        layout.addWidget(progress_label)
        
        progress_frame = QFrame()
        progress_frame.setFixedHeight(8)
        progress_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['light']};
                border-radius: 4px;
            }}
        """)
        
        progress_fill = QFrame(progress_frame)
        progress_percent = int(stats['completion_rate'] * 100)
        progress_fill.setStyleSheet(f"""
            QFrame {{
                background-color: {border_color};
                border-radius: 4px;
            }}
        """)
        progress_fill.setGeometry(0, 0, int(progress_percent * 2), 8)
        
        layout.addWidget(progress_frame)
        
        if stats['pending'] > 0:
            warning_label = QLabel(f"⚠️ 还有 {stats['pending']} 个任务未完成")
            warning_font = QFont(FONTS["family"], FONTS["size_small"])
            warning_label.setFont(warning_font)
            warning_label.setStyleSheet(f"color: {COLORS['danger']};")
            layout.addWidget(warning_label)
        
        return card
    
    def refresh(self):
        for widget in self._alert_widgets:
            widget.setParent(None)
            widget.deleteLater()
        self._alert_widgets = []
        
        stats = self._data_manager.get_statistics()
        risk_exams = stats.get("risk_exams", [])
        
        if not risk_exams:
            self._count_label.hide()
            self._safe_state.show()
            return
        
        self._safe_state.hide()
        self._count_label.setText(f"{len(risk_exams)} 个风险")
        self._count_label.show()
        
        risk_exams.sort(key=lambda x: {
            "high": 0,
            "medium": 1,
            "low": 2
        }.get(x["risk_level"], 3))
        
        for item in risk_exams:
            exam = item["exam"]
            risk_level = item["risk_level"]
            exam_stats = item["stats"]
            
            card = self._create_risk_card(exam, risk_level, exam_stats)
            self._alert_widgets.append(card)
            self._alert_layout.addWidget(card)
        
        self._alert_layout.addStretch()

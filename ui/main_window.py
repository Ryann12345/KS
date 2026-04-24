from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QPushButton, QFrame, QScrollArea, QSplitter,
    QSizePolicy, QMessageBox, QStackedWidget
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QCloseEvent
from config import COLORS, FONTS, APP_NAME
from data_manager import DataManager
from ui.components import (
    ExamCard, TaskCard, StatsPanel, 
    TodayTasksPanel, RiskAlertPanel, EmptyStateWidget
)
from ui.dialogs import ExamDialog, TaskDialog, ConfirmDialog


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self._data_manager = DataManager()
        self._selected_exam_id = None
        self._exam_widgets = []
        self._task_widgets = []
        self._setup_ui()
        self._setup_connections()
        self._refresh_all()
        
        self._auto_refresh_timer = QTimer(self)
        self._auto_refresh_timer.timeout.connect(self._refresh_statistics)
        self._auto_refresh_timer.start(60000)
    
    def _setup_ui(self):
        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(1200, 700)
        self.resize(1400, 850)
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: {COLORS['background']};
            }}
            QScrollBar:vertical {{
                background-color: transparent;
                width: 10px;
                margin: 0px;
            }}
            QScrollBar::handle:vertical {{
                background-color: {COLORS['border']};
                border-radius: 5px;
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
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        splitter = QSplitter(Qt.Horizontal)
        splitter.setStyleSheet(f"""
            QSplitter::handle {{
                background-color: {COLORS['border']};
                width: 2px;
            }}
        """)
        
        left_panel = self._create_left_panel()
        splitter.addWidget(left_panel)
        
        middle_panel = self._create_middle_panel()
        splitter.addWidget(middle_panel)
        
        right_panel = self._create_right_panel()
        splitter.addWidget(right_panel)
        
        splitter.setSizes([350, 600, 400])
        
        main_layout.addWidget(splitter)
    
    def _create_left_panel(self) -> QFrame:
        panel = QFrame()
        panel.setMinimumWidth(300)
        panel.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['card_bg']};
                border-right: 1px solid {COLORS['border']};
            }}
        """)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        header = QFrame()
        header.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['primary']};
            }}
        """)
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(20, 20, 20, 20)
        header_layout.setSpacing(12)
        
        title_label = QLabel("📚 考试冲刺计划器")
        title_font = QFont(FONTS["family"], FONTS["size_large"])
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet(f"color: {COLORS['white']};")
        header_layout.addWidget(title_label)
        
        add_exam_btn = QPushButton("+ 新建考试")
        add_exam_btn.setCursor(Qt.PointingHandCursor)
        add_exam_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['white']};
                color: {COLORS['primary']};
                border: none;
                border-radius: 6px;
                padding: 10px 16px;
                font-size: {FONTS['size_normal']}px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {COLORS['light']};
            }}
        """)
        add_exam_btn.clicked.connect(self._on_add_exam)
        header_layout.addWidget(add_exam_btn)
        
        layout.addWidget(header)
        
        exams_header = QFrame()
        exams_header.setStyleSheet(f"background-color: {COLORS['light']};")
        exams_header_layout = QHBoxLayout(exams_header)
        exams_header_layout.setContentsMargins(20, 12, 20, 12)
        
        exams_title = QLabel("我的考试")
        exams_title_font = QFont(FONTS["family"], FONTS["size_medium"])
        exams_title_font.setBold(True)
        exams_title.setFont(exams_title_font)
        exams_title.setStyleSheet(f"color: {COLORS['text']};")
        exams_header_layout.addWidget(exams_title)
        
        self._exams_count_label = QLabel()
        exams_count_font = QFont(FONTS["family"], FONTS["size_small"])
        self._exams_count_label.setFont(exams_count_font)
        self._exams_count_label.setStyleSheet(f"color: {COLORS['text_muted']};")
        exams_header_layout.addWidget(self._exams_count_label)
        
        layout.addWidget(exams_header)
        
        self._exams_scroll = QScrollArea()
        self._exams_scroll.setWidgetResizable(True)
        self._exams_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._exams_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._exams_scroll.setStyleSheet(f"background-color: transparent;")
        
        self._exams_content = QWidget()
        self._exams_layout = QVBoxLayout(self._exams_content)
        self._exams_layout.setContentsMargins(16, 16, 16, 16)
        self._exams_layout.setSpacing(12)
        self._exams_layout.setAlignment(Qt.AlignTop)
        
        self._exams_empty = EmptyStateWidget(
            "📝",
            "暂无考试",
            "点击上方「新建考试」按钮添加你的第一个考试",
            parent=self._exams_content
        )
        self._exams_empty.action_triggered.connect(self._on_add_exam)
        self._exams_layout.addWidget(self._exams_empty)
        
        self._exams_scroll.setWidget(self._exams_content)
        layout.addWidget(self._exams_scroll, 1)
        
        return panel
    
    def _create_middle_panel(self) -> QFrame:
        panel = QFrame()
        panel.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['background']};
            }}
        """)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)
        
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)
        
        self._exam_title_label = QLabel("选择一个考试查看详情")
        title_font = QFont(FONTS["family"], FONTS["size_large"])
        title_font.setBold(True)
        self._exam_title_label.setFont(title_font)
        self._exam_title_label.setStyleSheet(f"color: {COLORS['text']};")
        header_layout.addWidget(self._exam_title_label, 1)
        
        self._add_task_btn = QPushButton("+ 添加任务")
        self._add_task_btn.setCursor(Qt.PointingHandCursor)
        self._add_task_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['primary']};
                color: {COLORS['white']};
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-size: {FONTS['size_normal']}px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #3651d4;
            }}
        """)
        self._add_task_btn.clicked.connect(self._on_add_task)
        header_layout.addWidget(self._add_task_btn)
        
        layout.addLayout(header_layout)
        
        self._content_stack = QStackedWidget()
        
        self._middle_empty = EmptyStateWidget(
            "📋",
            "选择左侧考试开始复习",
            "或点击「新建考试」添加你的第一个考试"
        )
        self._content_stack.addWidget(self._middle_empty)
        
        self._exam_detail_frame = QFrame()
        self._exam_detail_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['card_bg']};
                border: none;
                border-radius: 12px;
            }}
        """)
        
        detail_layout = QVBoxLayout(self._exam_detail_frame)
        detail_layout.setContentsMargins(16, 16, 16, 16)
        detail_layout.setSpacing(12)
        
        info_section = QWidget()
        info_layout = QVBoxLayout(info_section)
        info_layout.setContentsMargins(0, 0, 0, 0)
        info_layout.setSpacing(6)
        
        self._exam_subject_label = QLabel()
        subject_font = QFont(FONTS["family"], FONTS["size_normal"])
        self._exam_subject_label.setFont(subject_font)
        self._exam_subject_label.setStyleSheet(f"color: {COLORS['text_muted']};")
        info_layout.addWidget(self._exam_subject_label)
        
        self._exam_date_label = QLabel()
        date_font = QFont(FONTS["family"], FONTS["size_normal"])
        self._exam_date_label.setFont(date_font)
        info_layout.addWidget(self._exam_date_label)
        
        self._exam_score_label = QLabel()
        score_font = QFont(FONTS["family"], FONTS["size_normal"])
        self._exam_score_label.setFont(score_font)
        self._exam_score_label.setStyleSheet(f"color: {COLORS['primary']};")
        info_layout.addWidget(self._exam_score_label)
        
        self._exam_notes_label = QLabel()
        notes_font = QFont(FONTS["family"], FONTS["size_small"])
        self._exam_notes_label.setFont(notes_font)
        self._exam_notes_label.setStyleSheet(f"color: {COLORS['text_muted']};")
        self._exam_notes_label.setWordWrap(True)
        info_layout.addWidget(self._exam_notes_label)
        
        detail_layout.addWidget(info_section)
        
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setStyleSheet(f"background-color: {COLORS['border']};")
        separator.setFixedHeight(1)
        detail_layout.addWidget(separator)
        
        tasks_header_layout = QHBoxLayout()
        tasks_header_layout.setSpacing(8)
        
        tasks_title = QLabel("复习任务")
        tasks_title_font = QFont(FONTS["family"], FONTS["size_medium"])
        tasks_title_font.setBold(True)
        tasks_title.setFont(tasks_title_font)
        tasks_title.setStyleSheet(f"color: {COLORS['text']};")
        tasks_header_layout.addWidget(tasks_title)
        
        self._tasks_count_label = QLabel()
        tasks_count_font = QFont(FONTS["family"], FONTS["size_small"])
        self._tasks_count_label.setFont(tasks_count_font)
        self._tasks_count_label.setStyleSheet(f"color: {COLORS['text_muted']};")
        tasks_header_layout.addWidget(self._tasks_count_label)
        
        tasks_header_layout.addStretch()
        
        detail_layout.addLayout(tasks_header_layout)
        
        self._tasks_scroll = QScrollArea()
        self._tasks_scroll.setWidgetResizable(True)
        self._tasks_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._tasks_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._tasks_scroll.setStyleSheet(f"background-color: transparent;")
        
        self._tasks_content = QWidget()
        self._tasks_layout = QVBoxLayout(self._tasks_content)
        self._tasks_layout.setContentsMargins(0, 0, 0, 0)
        self._tasks_layout.setSpacing(10)
        self._tasks_layout.setAlignment(Qt.AlignTop)
        
        self._tasks_empty = EmptyStateWidget(
            "✅",
            "暂无任务",
            "点击上方「+ 添加任务」按钮添加复习任务"
        )
        self._tasks_empty.action_triggered.connect(self._on_add_task)
        self._tasks_layout.addWidget(self._tasks_empty)
        
        self._tasks_scroll.setWidget(self._tasks_content)
        detail_layout.addWidget(self._tasks_scroll, 1)
        
        self._content_stack.addWidget(self._exam_detail_frame)
        
        layout.addWidget(self._content_stack, 1)
        
        self._content_stack.setCurrentWidget(self._middle_empty)
        
        return panel
    
    def _create_right_panel(self) -> QFrame:
        panel = QFrame()
        panel.setMinimumWidth(350)
        panel.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['background']};
                border-left: 1px solid {COLORS['border']};
            }}
        """)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)
        
        self._stats_panel = StatsPanel()
        layout.addWidget(self._stats_panel)
        
        self._risk_panel = RiskAlertPanel()
        layout.addWidget(self._risk_panel, 1)
        
        self._today_panel = TodayTasksPanel()
        layout.addWidget(self._today_panel)
        
        return panel
    
    def _setup_connections(self):
        self._data_manager.subscribe(self._on_data_changed)
    
    def _on_data_changed(self, action: str, data_type: str, item):
        self._refresh_all()
    
    def _refresh_all(self):
        self._refresh_exams_list()
        self._refresh_tasks_list()
        self._refresh_statistics()
    
    def _refresh_exams_list(self):
        for widget in self._exam_widgets:
            widget.setParent(None)
            widget.deleteLater()
        self._exam_widgets = []
        
        exams = self._data_manager.get_all_exams()
        
        if not exams:
            self._exams_empty.show()
            self._exams_count_label.setText("0 个考试")
            return
        
        self._exams_empty.hide()
        self._exams_count_label.setText(f"{len(exams)} 个考试")
        
        for exam in exams:
            exam_widget = ExamCard(exam)
            exam_widget.edit_requested.connect(self._on_edit_exam)
            exam_widget.delete_requested.connect(self._on_delete_exam)
            exam_widget.add_task_requested.connect(self._on_add_task_for_exam)
            exam_widget.card_clicked.connect(self._on_exam_selected)
            
            if self._selected_exam_id == exam.id:
                exam_widget.set_selected(True)
            
            self._exam_widgets.append(exam_widget)
            self._exams_layout.addWidget(exam_widget)
    
    def _refresh_tasks_list(self):
        if not self._selected_exam_id:
            self._content_stack.setCurrentWidget(self._middle_empty)
            self._exam_title_label.setText("选择一个考试查看详情")
            return
        
        exam = self._data_manager.get_exam(self._selected_exam_id)
        if not exam:
            self._selected_exam_id = None
            self._refresh_tasks_list()
            return
        
        for widget in self._task_widgets:
            widget.setParent(None)
            widget.deleteLater()
        self._task_widgets = []
        
        tasks = self._data_manager.get_tasks_by_exam(self._selected_exam_id)
        
        self._exam_title_label.setText(exam.name)
        self._content_stack.setCurrentWidget(self._exam_detail_frame)
        
        self._exam_subject_label.setText(f"📚 科目: {exam.subject}")
        
        days_remaining = exam.days_remaining
        if days_remaining is None:
            self._exam_date_label.setText(f"📅 考试日期: 无效")
            self._exam_date_label.setStyleSheet(f"color: {COLORS['text_muted']};")
        elif days_remaining < 0:
            self._exam_date_label.setText(f"📅 考试日期: 已过期 {abs(days_remaining)} 天")
            self._exam_date_label.setStyleSheet(f"color: {COLORS['secondary']};")
        elif days_remaining == 0:
            self._exam_date_label.setText(f"📅 考试日期: 今天!")
            self._exam_date_label.setStyleSheet(f"color: {COLORS['danger']}; font-weight: bold;")
        else:
            self._exam_date_label.setText(f"📅 考试日期: 剩余 {days_remaining} 天")
            if days_remaining <= 3:
                self._exam_date_label.setStyleSheet(f"color: {COLORS['danger']}; font-weight: bold;")
            elif days_remaining <= 7:
                self._exam_date_label.setStyleSheet(f"color: {COLORS['warning']}; font-weight: bold;")
            else:
                self._exam_date_label.setStyleSheet(f"color: {COLORS['text_muted']};")
        
        if exam.target_score > 0:
            self._exam_score_label.setText(f"🎯 目标分数: {exam.target_score} 分")
            self._exam_score_label.show()
        else:
            self._exam_score_label.hide()
        
        if exam.notes:
            self._exam_notes_label.setText(f"📝 {exam.notes}")
            self._exam_notes_label.show()
        else:
            self._exam_notes_label.hide()
        
        if not tasks:
            self._tasks_empty.show()
            self._tasks_count_label.setText("0 个任务")
            self._tasks_empty.set_button_enabled(True)
            return
        
        self._tasks_empty.hide()
        
        total_tasks = len(tasks)
        completed_tasks = sum(1 for t in tasks if t.completed)
        self._tasks_count_label.setText(f"{completed_tasks}/{total_tasks} 已完成")
        
        pending_tasks = [t for t in tasks if not t.completed]
        completed_tasks_list = [t for t in tasks if t.completed]
        
        if pending_tasks:
            pending_header = QLabel("待完成")
            pending_header_font = QFont(FONTS["family"], FONTS["size_medium"])
            pending_header_font.setBold(True)
            pending_header.setFont(pending_header_font)
            pending_header.setStyleSheet(f"color: {COLORS['warning']};")
            self._task_widgets.append(pending_header)
            self._tasks_layout.addWidget(pending_header)
            
            for task in pending_tasks:
                task_widget = TaskCard(task, exam)
                task_widget.edit_requested.connect(self._on_edit_task)
                task_widget.delete_requested.connect(self._on_delete_task)
                task_widget.toggle_completed.connect(self._on_toggle_task)
                self._task_widgets.append(task_widget)
                self._tasks_layout.addWidget(task_widget)
        
        if completed_tasks_list:
            if pending_tasks:
                separator = QFrame()
                separator.setFrameShape(QFrame.Shape.HLine)
                separator.setStyleSheet(f"background-color: {COLORS['border']};")
                self._task_widgets.append(separator)
                self._tasks_layout.addWidget(separator)
            
            completed_header = QLabel("已完成")
            completed_header_font = QFont(FONTS["family"], FONTS["size_medium"])
            completed_header_font.setBold(True)
            completed_header.setFont(completed_header_font)
            completed_header.setStyleSheet(f"color: {COLORS['success']};")
            self._task_widgets.append(completed_header)
            self._tasks_layout.addWidget(completed_header)
            
            for task in completed_tasks_list:
                task_widget = TaskCard(task, exam)
                task_widget.edit_requested.connect(self._on_edit_task)
                task_widget.delete_requested.connect(self._on_delete_task)
                task_widget.toggle_completed.connect(self._on_toggle_task)
                self._task_widgets.append(task_widget)
                self._tasks_layout.addWidget(task_widget)
        
        self._tasks_layout.addStretch()
    
    def _refresh_statistics(self):
        self._stats_panel.refresh()
        self._risk_panel.refresh()
        self._today_panel.refresh()
    
    def _on_add_exam(self):
        dialog = ExamDialog(parent=self)
        exam_data = {}
        
        def on_saved(data):
            exam_data.update(data)
        
        dialog.exam_saved.connect(on_saved)
        
        if dialog.exec():
            if exam_data:
                self._data_manager.create_exam(**exam_data)
    
    def _on_edit_exam(self, exam):
        dialog = ExamDialog(exam, parent=self)
        dialog.exam_saved.connect(lambda data: self._data_manager.update_exam(exam.id, **data))
        dialog.exec()
    
    def _on_delete_exam(self, exam):
        tasks = self._data_manager.get_tasks_by_exam(exam.id)
        task_count = len(tasks)
        
        if task_count > 0:
            message = f"确定要删除考试「{exam.name}」吗？\n\n该考试下有 {task_count} 个关联任务也会被删除。\n\n此操作无法撤销。"
        else:
            message = f"确定要删除考试「{exam.name}」吗？\n\n此操作无法撤销。"
        
        if ConfirmDialog.show_dialog(
            "删除考试",
            message,
            "删除", "取消",
            is_danger=True,
            parent=self
        ):
            self._data_manager.delete_exam(exam.id)
            if self._selected_exam_id == exam.id:
                self._selected_exam_id = None
    
    def _on_add_task(self):
        if not self._selected_exam_id:
            exams = self._data_manager.get_all_exams()
            if not exams:
                QMessageBox.information(
                    self,
                    "提示",
                    "请先创建一个考试，然后才能添加复习任务。\n\n点击左侧「新建考试」按钮开始吧！"
                )
            else:
                QMessageBox.information(
                    self,
                    "提示",
                    "请先在左侧选择一个考试，然后再添加任务。"
                )
            return
        
        exam = self._data_manager.get_exam(self._selected_exam_id)
        if not exam:
            return
        
        dialog = TaskDialog(exam=exam, parent=self)
        dialog.task_saved.connect(lambda data: self._data_manager.create_task(**data))
        dialog.exec()
    
    def _on_add_task_for_exam(self, exam):
        self._selected_exam_id = exam.id
        self._refresh_tasks_list()
        
        dialog = TaskDialog(exam=exam, parent=self)
        dialog.task_saved.connect(lambda data: self._data_manager.create_task(**data))
        dialog.exec()
    
    def _on_edit_task(self, task):
        exam = self._data_manager.get_exam(task.exam_id)
        if not exam:
            return
        
        dialog = TaskDialog(task, exam, parent=self)
        dialog.task_saved.connect(lambda data: self._data_manager.update_task(task.id, **data))
        dialog.exec()
    
    def _on_delete_task(self, task):
        if ConfirmDialog.show_dialog(
            "删除任务",
            f"确定要删除任务「{task.name}」吗？\n\n此操作无法撤销。",
            "删除", "取消",
            is_danger=True,
            parent=self
        ):
            self._data_manager.delete_task(task.id)
    
    def _on_toggle_task(self, task, completed):
        self._data_manager.update_task(task.id, completed=completed)
    
    def _on_exam_selected(self, exam):
        self._selected_exam_id = exam.id
        self._refresh_exams_list()
        self._refresh_tasks_list()
    
    def closeEvent(self, event: QCloseEvent):
        if self._auto_refresh_timer.isActive():
            self._auto_refresh_timer.stop()
        event.accept()

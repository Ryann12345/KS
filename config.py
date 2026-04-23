import os
from datetime import datetime, date
from pathlib import Path

APP_NAME = "考试冲刺计划器"
APP_VERSION = "1.0.0"

DATA_DIR = Path.home() / ".exam_planner"
DATA_FILE = DATA_DIR / "data.json"

DATE_FORMAT = "%Y-%m-%d"
DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"
QT_DATE_FORMAT = "yyyy-MM-dd"

PRIORITY_MAP = {
    1: "低",
    2: "中",
    3: "高",
    4: "紧急"
}

PRIORITY_COLORS = {
    1: "#6c757d",
    2: "#17a2b8",
    3: "#ffc107",
    4: "#dc3545"
}

COLORS = {
    "primary": "#4361ee",
    "primary_light": "#e6eaff",
    "secondary": "#6c757d",
    "success": "#28a745",
    "warning": "#ffc107",
    "danger": "#dc3545",
    "info": "#17a2b8",
    "light": "#f8f9fa",
    "dark": "#343a40",
    "white": "#ffffff",
    "border": "#dee2e6",
    "background": "#f5f7fa",
    "card_bg": "#ffffff",
    "text": "#212529",
    "text_muted": "#6c757d",
    "hover": "#e9ecef",
    "overlay": "rgba(0, 0, 0, 0.5)",
    "exam_card": {
        "normal": "#ffffff",
        "warning": "#fff3cd",
        "danger": "#f8d7da",
        "expired": "#e9ecef"
    }
}

FONTS = {
    "family": "Microsoft YaHei, Segoe UI, Arial, sans-serif",
    "size_small": 11,
    "size_normal": 13,
    "size_medium": 15,
    "size_large": 18,
    "size_xlarge": 24,
    "weight_normal": 400,
    "weight_bold": 600
}

def ensure_data_dir():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

def get_days_remaining(target_date):
    if isinstance(target_date, str):
        try:
            target_date = datetime.strptime(target_date, DATE_FORMAT).date()
        except ValueError:
            return None
    today = date.today()
    delta = target_date - today
    return delta.days

def is_today(target_date):
    if isinstance(target_date, str):
        try:
            target_date = datetime.strptime(target_date, DATE_FORMAT).date()
        except ValueError:
            return False
    return target_date == date.today()

def is_past(target_date):
    days = get_days_remaining(target_date)
    return days is not None and days < 0

def format_date(date_str):
    try:
        dt = datetime.strptime(date_str, DATE_FORMAT)
        return dt.strftime("%Y年%m月%d日")
    except ValueError:
        return date_str

def get_exam_status(days_remaining):
    if days_remaining is None:
        return "unknown"
    if days_remaining < 0:
        return "expired"
    elif days_remaining <= 3:
        return "danger"
    elif days_remaining <= 7:
        return "warning"
    else:
        return "normal"

def get_risk_level(exam, tasks):
    if hasattr(exam, "date"):
        exam_date = exam.date
    else:
        exam_date = exam.get("date")
    days_remaining = get_days_remaining(exam_date)
    if days_remaining is None or days_remaining < 0:
        return "none"
    
    total_tasks = len(tasks)
    if total_tasks == 0:
        return "none"
    
    def is_task_completed(task):
        if hasattr(task, "completed"):
            return task.completed
        return task.get("completed", False)
    
    completed_tasks = sum(1 for t in tasks if is_task_completed(t))
    completion_rate = completed_tasks / total_tasks
    
    if days_remaining <= 3 and completion_rate < 0.3:
        return "high"
    elif days_remaining <= 7 and completion_rate < 0.5:
        return "medium"
    elif days_remaining <= 14 and completion_rate < 0.7:
        return "low"
    else:
        return "none"

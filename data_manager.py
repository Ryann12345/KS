import json
import uuid
from datetime import datetime, date
from pathlib import Path
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, field, asdict
from config import (
    DATA_FILE, ensure_data_dir, DATE_FORMAT, 
    get_days_remaining, is_past, get_risk_level
)


@dataclass
class Exam:
    id: str
    name: str
    subject: str
    date: str
    target_score: float = 0.0
    notes: str = ""
    created_at: str = ""
    updated_at: str = ""
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().strftime(DATE_FORMAT)
        if not self.updated_at:
            self.updated_at = datetime.now().strftime(DATE_FORMAT)
    
    @property
    def days_remaining(self) -> Optional[int]:
        return get_days_remaining(self.date)
    
    @property
    def is_expired(self) -> bool:
        return is_past(self.date)


@dataclass
class Task:
    id: str
    exam_id: str
    name: str
    deadline: str
    priority: int = 2
    estimated_hours: float = 1.0
    completed: bool = False
    notes: str = ""
    created_at: str = ""
    updated_at: str = ""
    
    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now().strftime(DATE_FORMAT)
        if not self.updated_at:
            self.updated_at = datetime.now().strftime(DATE_FORMAT)
    
    @property
    def days_remaining(self) -> Optional[int]:
        return get_days_remaining(self.deadline)
    
    @property
    def is_expired(self) -> bool:
        return is_past(self.deadline) and not self.completed
    
    @property
    def is_today(self) -> bool:
        from config import is_today
        return is_today(self.deadline) and not self.completed


class DataManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self.exams: Dict[str, Exam] = {}
        self.tasks: Dict[str, Task] = {}
        self._callbacks = []
        self._load_data()
        self._initialized = True
    
    def _load_data(self):
        ensure_data_dir()
        if DATA_FILE.exists():
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self._load_from_dict(data)
            except (json.JSONDecodeError, KeyError):
                pass
    
    def _load_from_dict(self, data: Dict):
        exams_data = data.get("exams", [])
        for exam_dict in exams_data:
            exam = Exam(**exam_dict)
            self.exams[exam.id] = exam
        
        tasks_data = data.get("tasks", [])
        for task_dict in tasks_data:
            task = Task(**task_dict)
            self.tasks[task.id] = task
    
    def _save_data(self):
        ensure_data_dir()
        data = {
            "exams": [asdict(exam) for exam in self.exams.values()],
            "tasks": [asdict(task) for task in self.tasks.values()]
        }
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def _notify_callbacks(self, action: str, data_type: str, item: Any = None):
        for callback in self._callbacks:
            callback(action, data_type, item)
    
    def subscribe(self, callback):
        if callback not in self._callbacks:
            self._callbacks.append(callback)
    
    def unsubscribe(self, callback):
        if callback in self._callbacks:
            self._callbacks.remove(callback)
    
    def create_exam(self, name: str, subject: str, date: str, 
                    target_score: float = 0.0, notes: str = "") -> Exam:
        exam_id = str(uuid.uuid4())
        now = datetime.now().strftime(DATE_FORMAT)
        exam = Exam(
            id=exam_id,
            name=name,
            subject=subject,
            date=date,
            target_score=target_score,
            notes=notes,
            created_at=now,
            updated_at=now
        )
        self.exams[exam_id] = exam
        self._save_data()
        self._notify_callbacks("create", "exam", exam)
        return exam
    
    def update_exam(self, exam_id: str, **kwargs) -> Optional[Exam]:
        if exam_id not in self.exams:
            return None
        exam = self.exams[exam_id]
        for key, value in kwargs.items():
            if hasattr(exam, key):
                setattr(exam, key, value)
        exam.updated_at = datetime.now().strftime(DATE_FORMAT)
        self._save_data()
        self._notify_callbacks("update", "exam", exam)
        return exam
    
    def delete_exam(self, exam_id: str) -> bool:
        if exam_id not in self.exams:
            return False
        tasks_to_delete = [tid for tid, task in self.tasks.items() 
                          if task.exam_id == exam_id]
        for tid in tasks_to_delete:
            del self.tasks[tid]
        exam = self.exams.pop(exam_id)
        self._save_data()
        self._notify_callbacks("delete", "exam", exam)
        return True
    
    def get_exam(self, exam_id: str) -> Optional[Exam]:
        return self.exams.get(exam_id)
    
    def get_all_exams(self) -> List[Exam]:
        exams = list(self.exams.values())
        exams.sort(key=lambda x: x.date if x.date else "")
        return exams
    
    def get_active_exams(self) -> List[Exam]:
        return [e for e in self.get_all_exams() if not e.is_expired]
    
    def get_expired_exams(self) -> List[Exam]:
        return [e for e in self.get_all_exams() if e.is_expired]
    
    def create_task(self, exam_id: str, name: str, deadline: str,
                    priority: int = 2, estimated_hours: float = 1.0,
                    notes: str = "") -> Task:
        task_id = str(uuid.uuid4())
        now = datetime.now().strftime(DATE_FORMAT)
        task = Task(
            id=task_id,
            exam_id=exam_id,
            name=name,
            deadline=deadline,
            priority=priority,
            estimated_hours=estimated_hours,
            completed=False,
            notes=notes,
            created_at=now,
            updated_at=now
        )
        self.tasks[task_id] = task
        self._save_data()
        self._notify_callbacks("create", "task", task)
        return task
    
    def update_task(self, task_id: str, **kwargs) -> Optional[Task]:
        if task_id not in self.tasks:
            return None
        task = self.tasks[task_id]
        for key, value in kwargs.items():
            if hasattr(task, key):
                setattr(task, key, value)
        task.updated_at = datetime.now().strftime(DATE_FORMAT)
        self._save_data()
        self._notify_callbacks("update", "task", task)
        return task
    
    def delete_task(self, task_id: str) -> bool:
        if task_id not in self.tasks:
            return False
        task = self.tasks.pop(task_id)
        self._save_data()
        self._notify_callbacks("delete", "task", task)
        return True
    
    def get_task(self, task_id: str) -> Optional[Task]:
        return self.tasks.get(task_id)
    
    def get_tasks_by_exam(self, exam_id: str) -> List[Task]:
        tasks = [t for t in self.tasks.values() if t.exam_id == exam_id]
        tasks.sort(key=lambda x: (x.completed, x.deadline, -x.priority))
        return tasks
    
    def get_all_tasks(self) -> List[Task]:
        tasks = list(self.tasks.values())
        tasks.sort(key=lambda x: (x.completed, x.deadline, -x.priority))
        return tasks
    
    def get_today_tasks(self) -> List[Task]:
        from config import is_today
        return [t for t in self.tasks.values() 
                if is_today(t.deadline) and not t.completed]
    
    def get_expired_tasks(self) -> List[Task]:
        return [t for t in self.tasks.values() if t.is_expired]
    
    def get_pending_tasks(self) -> List[Task]:
        return [t for t in self.tasks.values() if not t.completed]
    
    def get_completed_tasks(self) -> List[Task]:
        return [t for t in self.tasks.values() if t.completed]
    
    def get_statistics(self) -> Dict:
        exams = self.get_all_exams()
        tasks = self.get_all_tasks()
        active_exams = self.get_active_exams()
        
        exam_task_stats = {}
        risk_exams = []
        
        for exam in active_exams:
            exam_tasks = self.get_tasks_by_exam(exam.id)
            total = len(exam_tasks)
            completed = sum(1 for t in exam_tasks if t.completed)
            pending = total - completed
            
            exam_task_stats[exam.id] = {
                "exam": exam,
                "total": total,
                "completed": completed,
                "pending": pending,
                "completion_rate": completed / total if total > 0 else 0
            }
            
            risk_level = get_risk_level(exam, exam_tasks)
            if risk_level in ["high", "medium"]:
                risk_exams.append({
                    "exam": exam,
                    "risk_level": risk_level,
                    "stats": exam_task_stats[exam.id]
                })
        
        max_pending = max((s["pending"] for s in exam_task_stats.values()), default=0)
        exams_with_max_pending = [
            s for s in exam_task_stats.values() if s["pending"] == max_pending and max_pending > 0
        ]
        
        return {
            "total_exams": len(exams),
            "active_exams": len(active_exams),
            "expired_exams": len(self.get_expired_exams()),
            "total_tasks": len(tasks),
            "completed_tasks": len(self.get_completed_tasks()),
            "pending_tasks": len(self.get_pending_tasks()),
            "today_tasks": len(self.get_today_tasks()),
            "expired_tasks": len(self.get_expired_tasks()),
            "exam_task_stats": exam_task_stats,
            "risk_exams": risk_exams,
            "exams_with_most_pending": exams_with_max_pending
        }

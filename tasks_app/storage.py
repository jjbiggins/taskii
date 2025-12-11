"""JSON storage for tasks."""

import json
import os
from pathlib import Path
from typing import List, Optional

from .models import Task


STORAGE_PATH = Path.home() / ".tasks.json"


def ensure_storage_file() -> None:
    """Ensure storage file exists."""
    if not STORAGE_PATH.exists():
        STORAGE_PATH.write_text("[]")


def load_tasks() -> List[Task]:
    """Load all tasks from storage."""
    ensure_storage_file()
    
    try:
        with open(STORAGE_PATH, "r") as f:
            data = json.load(f)
        return [Task.from_dict(task) for task in data]
    except (json.JSONDecodeError, KeyError, TypeError) as e:
        # If file is corrupted, reset it
        STORAGE_PATH.write_text("[]")
        return []


def save_tasks(tasks: List[Task]) -> None:
    """Save tasks to storage."""
    ensure_storage_file()
    
    data = [task.to_dict() for task in tasks]
    with open(STORAGE_PATH, "w") as f:
        json.dump(data, f, indent=2)


def get_next_id() -> int:
    """Get next available task ID."""
    tasks = load_tasks()
    if not tasks:
        return 1
    return max(task.id for task in tasks) + 1


def get_task_by_id(task_id: int) -> Optional[Task]:
    """Get task by ID."""
    tasks = load_tasks()
    for task in tasks:
        if task.id == task_id:
            return task
    return None


def add_task(task: Task) -> None:
    """Add a new task."""
    tasks = load_tasks()
    tasks.append(task)
    save_tasks(tasks)


def update_task(task: Task) -> None:
    """Update an existing task."""
    tasks = load_tasks()
    for i, t in enumerate(tasks):
        if t.id == task.id:
            tasks[i] = task
            save_tasks(tasks)
            return
    raise ValueError(f"Task with ID {task.id} not found")


def delete_task(task_id: int) -> None:
    """Delete a task."""
    tasks = load_tasks()
    tasks = [t for t in tasks if t.id != task_id]
    save_tasks(tasks)


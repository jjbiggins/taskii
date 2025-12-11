"""Task data models."""

from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Optional


@dataclass
class Task:
    """Task model."""
    
    id: int
    name: str
    description: str
    category: str
    due_date: Optional[str]  # YYYY-MM-DD or None
    completed: bool
    created_at: str  # ISO timestamp
    
    def to_dict(self) -> dict:
        """Convert task to dictionary."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """Create task from dictionary."""
        return cls(**data)
    
    def is_overdue(self) -> bool:
        """Check if task is overdue."""
        if not self.due_date or self.completed:
            return False
        
        try:
            due = datetime.strptime(self.due_date, "%Y-%m-%d").date()
            today = datetime.now().date()
            return due < today
        except (ValueError, TypeError):
            return False
    
    def days_until_due(self) -> Optional[int]:
        """Get days until due date."""
        if not self.due_date:
            return None
        
        try:
            due = datetime.strptime(self.due_date, "%Y-%m-%d").date()
            today = datetime.now().date()
            delta = (due - today).days
            return delta
        except (ValueError, TypeError):
            return None


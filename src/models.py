"""Data models for bugs"""

from datetime import datetime
from enum import Enum


class BugStatus(str, Enum):
    """Bug status enumeration"""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    CLOSED = "closed"
    RESOLVED = "resolved"
    REOPENED = "reopened"


class Bug:
    """Bug model"""
    
    def __init__(self, id: int, title: str, description: str, status: BugStatus = BugStatus.OPEN,
                 created_by: int = None, created_at: datetime = None, updated_at: datetime = None):
        self.id = id
        self.title = title
        self.description = description
        self.status = status
        self.created_by = created_by
        self.created_at = created_at or datetime.now()
        self.updated_at = updated_at or datetime.now()
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status.value,
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }
    
    def __repr__(self):
        return f"Bug(id={self.id}, title='{self.title}', status={self.status.value})"
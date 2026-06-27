"""Database management module"""

import os
import sqlite3
from datetime import datetime
from typing import List, Optional
from src.models import Bug, BugStatus


class BugDatabase:
    """Database operations for bugs"""
    
    def __init__(self, db_path: str = "data/bugs.db"):
        self.db_path = db_path
        self._ensure_dir()
        self._init_db()
    
    def _ensure_dir(self):
        """Ensure database directory exists"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
    
    def _init_db(self):
        """Initialize database schema"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS bugs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'open',
                    created_by INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()
    
    def create_bug(self, title: str, description: str, created_by: int = None) -> Bug:
        """Create a new bug"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO bugs (title, description, created_by, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (title, description, created_by, datetime.now(), datetime.now()))
            conn.commit()
            bug_id = cursor.lastrowid
        
        return Bug(bug_id, title, description, BugStatus.OPEN, created_by)
    
    def get_bug(self, bug_id: int) -> Optional[Bug]:
        """Get bug by ID"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM bugs WHERE id = ?', (bug_id,))
            row = cursor.fetchone()
        
        if not row:
            return None
        
        return self._row_to_bug(row)
    
    def get_all_bugs(self, status: Optional[BugStatus] = None) -> List[Bug]:
        """Get all bugs, optionally filtered by status"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            if status:
                cursor.execute('SELECT * FROM bugs WHERE status = ? ORDER BY created_at DESC', 
                             (status.value,))
            else:
                cursor.execute('SELECT * FROM bugs ORDER BY created_at DESC')
            rows = cursor.fetchall()
        
        return [self._row_to_bug(row) for row in rows]
    
    def update_bug_status(self, bug_id: int, status: BugStatus) -> bool:
        """Update bug status"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE bugs
                SET status = ?, updated_at = ?
                WHERE id = ?
            ''', (status.value, datetime.now(), bug_id))
            conn.commit()
            return cursor.rowcount > 0
    
    def delete_bug(self, bug_id: int) -> bool:
        """Delete a bug"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM bugs WHERE id = ?', (bug_id,))
            conn.commit()
            return cursor.rowcount > 0
    
    def _row_to_bug(self, row) -> Bug:
        """Convert database row to Bug object"""
        return Bug(
            id=row[0],
            title=row[1],
            description=row[2],
            status=BugStatus(row[3]),
            created_by=row[4],
            created_at=datetime.fromisoformat(row[5]),
            updated_at=datetime.fromisoformat(row[6])
        )
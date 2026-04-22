import sqlite3
import os
from datetime import datetime

class Database:
    def __init__(self, db_path):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS downloads (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    url TEXT NOT NULL,
                    filename TEXT,
                    total_size INTEGER,
                    status TEXT DEFAULT 'pending',
                    progress REAL DEFAULT 0,
                    speed REAL DEFAULT 0,
                    segments INTEGER,
                    created_at TIMESTAMP,
                    completed_at TIMESTAMP,
                    error_message TEXT
                )
            ''')
    
    def add_download(self, url, filename, total_size, segments):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                '''INSERT INTO downloads 
                   (url, filename, total_size, status, segments, created_at)
                   VALUES (?, ?, ?, ?, ?, ?)''',
                (url, filename, total_size, 'pending', segments, datetime.now())
            )
            return cursor.lastrowid
    
    def update_progress(self, download_id, progress, speed):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                'UPDATE downloads SET progress=?, speed=? WHERE id=?',
                (progress, speed, download_id)
            )
    
    def update_status(self, download_id, status, error=None):
        with sqlite3.connect(self.db_path) as conn:
            if status == 'completed':
                conn.execute(
                    'UPDATE downloads SET status=?, completed_at=? WHERE id=?',
                    (status, datetime.now(), download_id)
                )
            else:
                conn.execute(
                    'UPDATE downloads SET status=?, error_message=? WHERE id=?',
                    (status, error, download_id)
                )
    
    def get_history(self):
        with sqlite3.connect(self.db_path) as conn:
            return conn.execute(
                'SELECT * FROM downloads ORDER BY created_at DESC'
            ).fetchall()

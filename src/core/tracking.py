"""
Status-Tracking für GRAND AGENCY OS

Tracking für laufende 'process'-Workflows und Batch-Jobs.
Notwendig für 'orchestration' und 'production-ready'.
"""

import sqlite3
from pathlib import Path
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any
import json


class JobStatus(str, Enum):
    """Status für Batch-Jobs"""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"


class JobTracker:
    """Tracking für Batch-Jobs und Workflows"""

    def __init__(self, db_path: Path):
        """
        Initialisiert den Job-Tracker.

        Args:
            db_path: Pfad zur SQLite-Datenbank
        """
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self):
        """Erstellt die Tracking-Tabellen"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS job_tracking (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id TEXT NOT NULL UNIQUE,
                    job_type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    started_at TEXT NOT NULL,
                    completed_at TEXT,
                    error_message TEXT,
                    metadata TEXT,
                    progress INTEGER DEFAULT 0
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS job_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    level TEXT NOT NULL,
                    message TEXT NOT NULL,
                    FOREIGN KEY (job_id) REFERENCES job_tracking(job_id)
                )
            """)

            conn.commit()

    def start_job(self, job_id: str, job_type: str, metadata: Optional[Dict[str, Any]] = None):
        """
        Startet ein neues Job-Tracking.

        Args:
            job_id: Eindeutige Job-ID
            job_type: Typ des Jobs (z.B. "batch_import", "workflow")
            metadata: Zusätzliche Metadaten
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO job_tracking (job_id, job_type, status, started_at, metadata, progress)
                VALUES (?, ?, ?, ?, ?, 0)
            """, (
                job_id,
                job_type,
                JobStatus.RUNNING.value,
                datetime.now().isoformat(),
                json.dumps(metadata or {})
            ))
            conn.commit()

    def mark_job_success(self, job_id: str):
        """
        Markiert einen Job als erfolgreich abgeschlossen.

        Args:
            job_id: Job-ID
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE job_tracking
                SET status = ?, completed_at = ?, progress = 100
                WHERE job_id = ?
            """, (JobStatus.SUCCESS.value, datetime.now().isoformat(), job_id))
            conn.commit()

    def mark_job_failed(self, job_id: str, error_message: str):
        """
        Markiert einen Job als fehlgeschlagen.

        Args:
            job_id: Job-ID
            error_message: Fehlermeldung
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE job_tracking
                SET status = ?, completed_at = ?, error_message = ?
                WHERE job_id = ?
            """, (JobStatus.FAILED.value, datetime.now().isoformat(), error_message, job_id))
            conn.commit()

    def update_progress(self, job_id: str, progress: int):
        """
        Aktualisiert den Fortschritt eines Jobs (0-100).

        Args:
            job_id: Job-ID
            progress: Fortschritt in Prozent
        """
        if not 0 <= progress <= 100:
            raise ValueError("Progress must be between 0 and 100")

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE job_tracking
                SET progress = ?
                WHERE job_id = ?
            """, (progress, job_id))
            conn.commit()

    def log_info(self, job_id: str, message: str):
        """Loggt eine Info-Nachricht"""
        self._log(job_id, "INFO", message)

    def log_warning(self, job_id: str, message: str):
        """Loggt eine Warning-Nachricht"""
        self._log(job_id, "WARNING", message)

    def log_error(self, job_id: str, message: str):
        """Loggt eine Error-Nachricht"""
        self._log(job_id, "ERROR", message)

    def _log(self, job_id: str, level: str, message: str):
        """Internes Logging"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO job_logs (job_id, timestamp, level, message)
                VALUES (?, ?, ?, ?)
            """, (job_id, datetime.now().isoformat(), level, message))
            conn.commit()

    def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """
        Gibt den aktuellen Status eines Jobs zurück.

        Args:
            job_id: Job-ID

        Returns:
            Dictionary mit Job-Status oder None
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM job_tracking WHERE job_id = ?
            """, (job_id,))
            row = cursor.fetchone()

            if not row:
                return None

            return dict(row)

    def get_job_logs(self, job_id: str) -> List[Dict[str, Any]]:
        """
        Gibt alle Logs für einen Job zurück.

        Args:
            job_id: Job-ID

        Returns:
            Liste von Log-Einträgen
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM job_logs
                WHERE job_id = ?
                ORDER BY timestamp ASC
            """, (job_id,))
            rows = cursor.fetchall()

            return [dict(row) for row in rows]

    def get_recent_jobs(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Gibt die letzten N Jobs zurück.

        Args:
            limit: Anzahl der Jobs

        Returns:
            Liste von Job-Einträgen
        """
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM job_tracking
                ORDER BY started_at DESC
                LIMIT ?
            """, (limit,))
            rows = cursor.fetchall()

            return [dict(row) for row in rows]

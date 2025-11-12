"""
Lokale DB (SQLite) für GRAND AGENCY OS

Speichert Projekte, Clients und Job-Historie.
Notwendig für 'production-ready' und Tracking von Workflows.
"""

import sqlite3
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

from .entity import Client, Projekt, ClientStatus, ProjektStatus, ModulInstance
from .schema import ArchetypID, TemplateID, ModulStatus


class Storage:
    """SQLite Storage für das GRAND AGENCY OS"""

    def __init__(self, db_path: Path):
        """
        Initialisiert die Storage-Schicht.

        Args:
            db_path: Pfad zur SQLite-Datenbank
        """
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self):
        """Erstellt die Datenbank-Tabellen"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            # Clients Tabelle
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS clients (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    branche TEXT NOT NULL,
                    standort TEXT NOT NULL,
                    mitarbeiter_anzahl INTEGER,
                    website TEXT,
                    jahresumsatz REAL,
                    status TEXT NOT NULL,
                    archetyp_id TEXT,
                    metadata TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)

            # Projekte Tabelle
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS projekte (
                    id TEXT PRIMARY KEY,
                    client_id TEXT NOT NULL,
                    template_id TEXT NOT NULL,
                    name TEXT NOT NULL,
                    status TEXT NOT NULL,
                    budget REAL,
                    start_date TEXT,
                    end_date TEXT,
                    metadata TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY (client_id) REFERENCES clients(id)
                )
            """)

            # Module Tabelle (für Projekt-Module)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS projekt_module (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    projekt_id TEXT NOT NULL,
                    modul_id INTEGER NOT NULL,
                    titel TEXT NOT NULL,
                    status TEXT NOT NULL,
                    assigned_to TEXT,
                    started_at TEXT,
                    completed_at TEXT,
                    notes TEXT,
                    FOREIGN KEY (projekt_id) REFERENCES projekte(id)
                )
            """)

            # Job History Tabelle
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS job_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id TEXT NOT NULL,
                    job_type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    started_at TEXT NOT NULL,
                    completed_at TEXT,
                    error_message TEXT,
                    metadata TEXT
                )
            """)

            conn.commit()

    def save_client(self, client: Client):
        """Speichert oder aktualisiert einen Client"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO clients
                (id, name, branche, standort, mitarbeiter_anzahl, website, jahresumsatz,
                 status, archetyp_id, metadata, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                client.id,
                client.name,
                client.branche,
                client.standort,
                client.mitarbeiter_anzahl,
                client.website,
                client.jahresumsatz,
                client.status.value,
                client.archetyp_id.value if client.archetyp_id else None,
                json.dumps(client.metadata),
                client.created_at.isoformat(),
                client.updated_at.isoformat()
            ))
            conn.commit()

    def get_client(self, client_id: str) -> Optional[Client]:
        """Lädt einen Client nach ID"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM clients WHERE id = ?", (client_id,))
            row = cursor.fetchone()

            if not row:
                return None

            return Client(
                id=row['id'],
                name=row['name'],
                branche=row['branche'],
                standort=row['standort'],
                mitarbeiter_anzahl=row['mitarbeiter_anzahl'],
                website=row['website'],
                jahresumsatz=row['jahresumsatz'],
                status=ClientStatus(row['status']),
                archetyp_id=ArchetypID(row['archetyp_id']) if row['archetyp_id'] else None,
                metadata=json.loads(row['metadata']) if row['metadata'] else {},
                created_at=datetime.fromisoformat(row['created_at']),
                updated_at=datetime.fromisoformat(row['updated_at'])
            )

    def save_projekt(self, projekt: Projekt):
        """Speichert oder aktualisiert ein Projekt"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            # Speichere Projekt
            cursor.execute("""
                INSERT OR REPLACE INTO projekte
                (id, client_id, template_id, name, status, budget, start_date, end_date,
                 metadata, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                projekt.id,
                projekt.client_id,
                projekt.template_id.value,
                projekt.name,
                projekt.status.value,
                projekt.budget,
                projekt.start_date.isoformat() if projekt.start_date else None,
                projekt.end_date.isoformat() if projekt.end_date else None,
                json.dumps(projekt.metadata),
                projekt.created_at.isoformat(),
                projekt.updated_at.isoformat()
            ))

            # Lösche alte Module
            cursor.execute("DELETE FROM projekt_module WHERE projekt_id = ?", (projekt.id,))

            # Speichere Module
            for module in projekt.selected_modules:
                cursor.execute("""
                    INSERT INTO projekt_module
                    (projekt_id, modul_id, titel, status, assigned_to, started_at, completed_at, notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    projekt.id,
                    module.modul_id,
                    module.titel,
                    module.status.value,
                    module.assigned_to,
                    module.started_at.isoformat() if module.started_at else None,
                    module.completed_at.isoformat() if module.completed_at else None,
                    module.notes
                ))

            conn.commit()

    def get_projekt(self, projekt_id: str) -> Optional[Projekt]:
        """Lädt ein Projekt nach ID"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()

            # Lade Projekt
            cursor.execute("SELECT * FROM projekte WHERE id = ?", (projekt_id,))
            row = cursor.fetchone()

            if not row:
                return None

            # Lade Module
            cursor.execute("SELECT * FROM projekt_module WHERE projekt_id = ?", (projekt_id,))
            module_rows = cursor.fetchall()

            modules = [
                ModulInstance(
                    modul_id=m['modul_id'],
                    titel=m['titel'],
                    status=ModulStatus(m['status']),
                    assigned_to=m['assigned_to'],
                    started_at=datetime.fromisoformat(m['started_at']) if m['started_at'] else None,
                    completed_at=datetime.fromisoformat(m['completed_at']) if m['completed_at'] else None,
                    notes=m['notes'] or ""
                )
                for m in module_rows
            ]

            return Projekt(
                id=row['id'],
                client_id=row['client_id'],
                template_id=TemplateID(row['template_id']),
                name=row['name'],
                status=ProjektStatus(row['status']),
                selected_modules=modules,
                budget=row['budget'],
                start_date=datetime.fromisoformat(row['start_date']) if row['start_date'] else None,
                end_date=datetime.fromisoformat(row['end_date']) if row['end_date'] else None,
                metadata=json.loads(row['metadata']) if row['metadata'] else {},
                created_at=datetime.fromisoformat(row['created_at']),
                updated_at=datetime.fromisoformat(row['updated_at'])
            )

    def get_client_history(self, client_id: str) -> List[Dict[str, Any]]:
        """Gibt die Projekt-Historie für einen Client zurück"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM projekte
                WHERE client_id = ?
                ORDER BY created_at DESC
            """, (client_id,))

            rows = cursor.fetchall()
            return [dict(row) for row in rows]

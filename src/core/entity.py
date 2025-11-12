"""
Business-Logik-Objekte für GRAND AGENCY OS

Kapselt die Logik, wie ein Client einem Archetyp zugeordnet wird.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Dict, Any, Optional
from enum import Enum

from .schema import ArchetypID, TemplateID, ModulStatus


class ClientStatus(str, Enum):
    """Status eines Clients im System"""
    LEAD = "lead"
    ACTIVE = "active"
    INACTIVE = "inactive"
    ARCHIVED = "archived"


class ProjektStatus(str, Enum):
    """Status eines Projekts"""
    PLANNING = "planning"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ON_HOLD = "on_hold"
    CANCELLED = "cancelled"


@dataclass
class Client:
    """
    Repräsentiert einen Kunden im GRAND AGENCY OS
    """
    id: str
    name: str
    branche: str
    standort: str
    mitarbeiter_anzahl: Optional[int] = None
    website: Optional[str] = None
    jahresumsatz: Optional[float] = None
    status: ClientStatus = ClientStatus.LEAD
    archetyp_id: Optional[ArchetypID] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        """Validierung der Client-Daten"""
        if not self.name.strip():
            raise ValueError("Client name cannot be empty")
        if not self.branche.strip():
            raise ValueError("Client branche cannot be empty")

    def is_kmu(self) -> bool:
        """Prüft, ob der Client ein KMU ist (< 250 Mitarbeiter)"""
        if self.mitarbeiter_anzahl is None:
            return None
        return self.mitarbeiter_anzahl < 250

    def is_local(self) -> bool:
        """Prüft, ob der Client lokal verwurzelt ist"""
        # Vereinfachte Heuristik: Wenn Standort angegeben und MA < 50
        if not self.standort or self.mitarbeiter_anzahl is None:
            return False
        return self.mitarbeiter_anzahl < 50


@dataclass
class ModulInstance:
    """Eine Instanz eines Template-Moduls in einem konkreten Projekt"""
    modul_id: int
    titel: str
    status: ModulStatus = ModulStatus.PENDING
    assigned_to: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    notes: str = ""


@dataclass
class Projekt:
    """
    Ein konkretes Projekt für einen Client basierend auf einem Template
    """
    id: str
    client_id: str
    template_id: TemplateID
    name: str
    status: ProjektStatus = ProjektStatus.PLANNING
    selected_modules: List[ModulInstance] = field(default_factory=list)
    budget: Optional[float] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        """Validierung der Projekt-Daten"""
        if not self.name.strip():
            raise ValueError("Projekt name cannot be empty")

    def get_module_status(self, modul_id: int) -> Optional[ModulStatus]:
        """Gibt den Status eines Moduls zurück"""
        for module in self.selected_modules:
            if module.modul_id == modul_id:
                return module.status
        return None

    def update_module_status(self, modul_id: int, status: ModulStatus) -> bool:
        """Aktualisiert den Status eines Moduls"""
        for module in self.selected_modules:
            if module.modul_id == modul_id:
                module.status = status
                if status == ModulStatus.IN_PROGRESS and not module.started_at:
                    module.started_at = datetime.now()
                elif status == ModulStatus.COMPLETED:
                    module.completed_at = datetime.now()
                self.updated_at = datetime.now()
                return True
        return False

    def get_completion_percentage(self) -> float:
        """Berechnet den Fertigstellungsgrad in Prozent"""
        if not self.selected_modules:
            return 0.0

        completed = sum(
            1 for m in self.selected_modules
            if m.status == ModulStatus.COMPLETED
        )
        return (completed / len(self.selected_modules)) * 100


def match_archetyp(client: Client) -> ArchetypID:
    """
    Ordnet einen Client einem Archetyp zu basierend auf Merkmalen.

    Diese Funktion implementiert die Logik aus Teil 4.1, Schritt 2
    des YAML-Dokuments: "Archetyp-Zuweisung"
    """
    branche = client.branche.lower()
    ma = client.mitarbeiter_anzahl or 0

    # Archetyp VI: Global Brand
    # Großkonzerne mit > 1000 MA oder Jahresumsatz > 100M
    if ma > 1000 or (client.jahresumsatz and client.jahresumsatz > 100_000_000):
        return ArchetypID.VI

    # Archetyp V: Öffentliche Stimme
    # Keywords: Kommune, Stadt, Gemeinde, Verein, NGO, Verband
    oeffentlich_keywords = ["kommun", "stadt", "gemeinde", "verein", "ngo", "verband", "öffentlich"]
    if any(kw in branche for kw in oeffentlich_keywords):
        return ArchetypID.V

    # Archetyp III: Industrie-Partner
    # B2B, Hersteller, Logistik mit 50-1000 MA
    b2b_keywords = ["b2b", "industrie", "hersteller", "logistik", "maschinenbau", "chemie"]
    if any(kw in branche for kw in b2b_keywords) and ma >= 50:
        return ArchetypID.III

    # Archetyp IV: Frequenzbringer
    # Einzelhandel, Retail
    retail_keywords = ["einzelhandel", "retail", "shop", "laden", "geschäft"]
    if any(kw in branche for kw in retail_keywords):
        return ArchetypID.IV

    # Archetyp II: Erlebnis-Anbieter
    # Tourismus, Hotel, Gastronomie
    tourismus_keywords = ["hotel", "tourismus", "gastro", "restaurant", "pension", "ferienwohnung"]
    if any(kw in branche for kw in tourismus_keywords):
        return ArchetypID.II

    # Archetyp I: Hyper-Lokale (Default für kleine lokale Betriebe)
    # Handwerk, KMU mit < 50 MA
    return ArchetypID.I

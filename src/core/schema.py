"""
Core Data Schema für GRAND AGENCY OS

Definiert die Kern-Datenstrukturen: ClientArchetyp (I-VI) und LoesungsTemplate (A1-D1).
Basis-Datenmodell für das gesamte OS.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum


class ArchetypID(str, Enum):
    """Client-Archetyp Identifiers (I-VI)"""
    I = "I"      # Hyper-Lokale
    II = "II"    # Erlebnis-Anbieter
    III = "III"  # Industrie-Partner
    IV = "IV"    # Frequenzbringer
    V = "V"      # Öffentliche Stimme
    VI = "VI"    # Global Brand


class TemplateID(str, Enum):
    """Lösungs-Template Identifiers (A1-D1)"""
    A1 = "A1"  # Lokale Dominanz
    A2 = "A2"  # Direktbuchung & Erlebnis
    B1 = "B1"  # B2B Lead-Maschine
    C1 = "C1"  # Frequenz & Standort
    C2 = "C2"  # Bürger & Mitglieder
    D1 = "D1"  # Global Brand Compliance


class ModulStatus(str, Enum):
    """Status für Template-Module"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    SKIPPED = "skipped"


@dataclass
class TemplateModule:
    """Ein Workflow-Modul innerhalb eines Lösungs-Templates"""
    modul_id: int
    titel: str
    beschreibung: str
    optional: bool = False
    estimated_hours: Optional[int] = None
    dependencies: List[int] = field(default_factory=list)

    def __post_init__(self):
        """Validierung der Modul-Daten"""
        if self.modul_id < 1:
            raise ValueError(f"modul_id must be >= 1, got {self.modul_id}")
        if not self.titel.strip():
            raise ValueError("titel cannot be empty")


@dataclass
class LoesungsTemplate:
    """
    Ein Lösungs-Template definiert den Workflow für einen spezifischen Archetyp.
    Templates sind modular aufgebaut (Module 1-N).
    """
    id: TemplateID
    name: str
    fuer_archetyp: ArchetypID
    pains_basis: List[str]
    ziele_basis: List[str]
    workflow_module: List[TemplateModule]
    typische_kpis: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        """Validierung der Template-Daten"""
        if not self.workflow_module:
            raise ValueError(f"Template {self.id} must have at least one module")
        if not self.name.strip():
            raise ValueError(f"Template {self.id} name cannot be empty")

    def get_module_by_id(self, modul_id: int) -> Optional[TemplateModule]:
        """Findet ein Modul nach ID"""
        for module in self.workflow_module:
            if module.modul_id == modul_id:
                return module
        return None

    def get_ordered_modules(self) -> List[TemplateModule]:
        """Gibt Module in der richtigen Reihenfolge zurück (nach Dependencies)"""
        return sorted(self.workflow_module, key=lambda m: m.modul_id)


@dataclass
class ClientArchetyp:
    """
    Ein Client-Archetyp beschreibt eine Kategorie von Kunden mit ähnlichen
    Merkmalen, Pain Points und Marketing-Zielen.
    """
    id: ArchetypID
    name: str
    datengrundlage: str
    merkmale: str
    typische_pain_points: List[str]
    recommended_template: TemplateID
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        """Validierung der Archetyp-Daten"""
        if not self.name.strip():
            raise ValueError(f"Archetyp {self.id} name cannot be empty")
        if not self.typische_pain_points:
            raise ValueError(f"Archetyp {self.id} must have at least one pain point")

    def matches_keywords(self, keywords: List[str]) -> int:
        """
        Prüft, wie viele Keywords in den Merkmalen/Pain-Points vorkommen.
        Returns: Anzahl der Matches
        """
        searchable_text = (
            f"{self.name} {self.merkmale} {' '.join(self.typische_pain_points)}"
        ).lower()

        matches = 0
        for keyword in keywords:
            if keyword.lower() in searchable_text:
                matches += 1

        return matches


@dataclass
class JobConfig:
    """Konfiguration für einen Batch-Job"""
    job_id: str
    input_format: str  # csv, json, yaml
    output_format: str  # pdf, json, html
    batch_size: int = 10
    parallel: bool = False
    retry_on_error: bool = True
    max_retries: int = 3

    def __post_init__(self):
        """Validierung der Job-Config"""
        if self.batch_size < 1:
            raise ValueError("batch_size must be >= 1")
        if self.max_retries < 0:
            raise ValueError("max_retries must be >= 0")

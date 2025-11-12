"""
GRAND AGENCY OS - Core Modules

Production-ready Betriebssystem für Agentur-Workflows.
"""

__version__ = "1.0.0"

from .schema import (
    ClientArchetyp,
    LoesungsTemplate,
    TemplateModule,
    ArchetypID,
    TemplateID,
    ModulStatus,
)
from .entity import Client, Projekt, match_archetyp
from .preset_loader import load_archetyp, load_template, get_all_archetypes, get_all_templates

__all__ = [
    "ClientArchetyp",
    "LoesungsTemplate",
    "TemplateModule",
    "ArchetypID",
    "TemplateID",
    "ModulStatus",
    "Client",
    "Projekt",
    "match_archetyp",
    "load_archetyp",
    "load_template",
    "get_all_archetypes",
    "get_all_templates",
]

"""
Preset Loader für GRAND AGENCY OS

Lädt und validiert die 'Registry' (Archetypen/Templates) aus YAML-Dateien.
Der Lade-Mechanismus für das 'GRAND AGENCY' OS.
"""

import yaml
from pathlib import Path
from typing import Dict, List, Optional

from .schema import (
    ClientArchetyp,
    LoesungsTemplate,
    TemplateModule,
    ArchetypID,
    TemplateID
)


class PresetLoader:
    """Lädt Archetypen und Templates aus YAML-Dateien"""

    def __init__(self, registry_path: Path):
        """
        Initialisiert den Preset Loader.

        Args:
            registry_path: Pfad zum registry/ Verzeichnis
        """
        self.registry_path = registry_path
        self.archetypes_path = registry_path / "archetypes"
        self.templates_path = registry_path / "templates"

        # Caches
        self._archetypes_cache: Dict[str, ClientArchetyp] = {}
        self._templates_cache: Dict[str, LoesungsTemplate] = {}

    def load_archetyp(self, archetyp_id: str) -> ClientArchetyp:
        """
        Lädt einen Archetyp aus YAML.

        Args:
            archetyp_id: ID des Archetyps (I-VI)

        Returns:
            ClientArchetyp-Objekt

        Raises:
            FileNotFoundError: Wenn Archetyp-Datei nicht existiert
            ValueError: Bei ungültigen Daten
        """
        # Check cache
        if archetyp_id in self._archetypes_cache:
            return self._archetypes_cache[archetyp_id]

        # Find YAML file
        yaml_files = list(self.archetypes_path.glob(f"*{archetyp_id.lower()}*.yaml"))
        if not yaml_files:
            raise FileNotFoundError(f"Archetyp {archetyp_id} not found in {self.archetypes_path}")

        yaml_file = yaml_files[0]

        # Load YAML
        with open(yaml_file, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)

        # Parse archetyp
        archetyp = ClientArchetyp(
            id=ArchetypID(data['id']),
            name=data['name'],
            datengrundlage=data.get('datengrundlage', ''),
            merkmale=data.get('merkmale', ''),
            typische_pain_points=data.get('typische_pain_points', []),
            recommended_template=TemplateID(data['recommended_template']),
            metadata=data.get('metadata', {})
        )

        # Cache
        self._archetypes_cache[archetyp_id] = archetyp

        return archetyp

    def load_template(self, template_id: str) -> LoesungsTemplate:
        """
        Lädt ein Lösungs-Template aus YAML.

        Args:
            template_id: ID des Templates (A1-D1)

        Returns:
            LoesungsTemplate-Objekt

        Raises:
            FileNotFoundError: Wenn Template-Datei nicht existiert
            ValueError: Bei ungültigen Daten
        """
        # Check cache
        if template_id in self._templates_cache:
            return self._templates_cache[template_id]

        # Find YAML file
        yaml_files = list(self.templates_path.glob(f"*{template_id.lower()}*.yaml"))
        if not yaml_files:
            raise FileNotFoundError(f"Template {template_id} not found in {self.templates_path}")

        yaml_file = yaml_files[0]

        # Load YAML
        with open(yaml_file, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)

        # Parse modules
        modules = []
        for module_data in data.get('workflow_module', []):
            module = TemplateModule(
                modul_id=module_data['modul_id'],
                titel=module_data['titel'],
                beschreibung=module_data.get('beschreibung', ''),
                optional=module_data.get('optional', False),
                estimated_hours=module_data.get('estimated_hours'),
                dependencies=module_data.get('dependencies', [])
            )
            modules.append(module)

        # Parse template
        template = LoesungsTemplate(
            id=TemplateID(data['id']),
            name=data['name'],
            fuer_archetyp=ArchetypID(data['fuer_archetyp']),
            pains_basis=data.get('pains_basis', []),
            ziele_basis=data.get('ziele_basis', []),
            workflow_module=modules,
            typische_kpis=data.get('typische_kpis', []),
            metadata=data.get('metadata', {})
        )

        # Cache
        self._templates_cache[template_id] = template

        return template

    def get_all_archetypes(self) -> List[ClientArchetyp]:
        """
        Lädt alle verfügbaren Archetypen.

        Returns:
            Liste von ClientArchetyp-Objekten
        """
        archetypes = []

        if not self.archetypes_path.exists():
            return archetypes

        for yaml_file in self.archetypes_path.glob("*.yaml"):
            try:
                with open(yaml_file, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f)
                    archetyp_id = data.get('id')
                    if archetyp_id:
                        archetypes.append(self.load_archetyp(archetyp_id))
            except Exception as e:
                print(f"Warning: Could not load {yaml_file}: {e}")

        return archetypes

    def get_all_templates(self) -> List[LoesungsTemplate]:
        """
        Lädt alle verfügbaren Templates.

        Returns:
            Liste von LoesungsTemplate-Objekten
        """
        templates = []

        if not self.templates_path.exists():
            return templates

        for yaml_file in self.templates_path.glob("*.yaml"):
            try:
                with open(yaml_file, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f)
                    template_id = data.get('id')
                    if template_id:
                        templates.append(self.load_template(template_id))
            except Exception as e:
                print(f"Warning: Could not load {yaml_file}: {e}")

        return templates


# Global loader instance (lazy initialization)
_loader: Optional[PresetLoader] = None


def init_loader(registry_path: Path):
    """Initialisiert den globalen Loader"""
    global _loader
    _loader = PresetLoader(registry_path)


def get_loader() -> PresetLoader:
    """Gibt den globalen Loader zurück"""
    if _loader is None:
        raise RuntimeError("PresetLoader not initialized. Call init_loader() first.")
    return _loader


# Convenience functions
def load_archetyp(archetyp_id: str) -> ClientArchetyp:
    """Lädt einen Archetyp"""
    return get_loader().load_archetyp(archetyp_id)


def load_template(template_id: str) -> LoesungsTemplate:
    """Lädt ein Template"""
    return get_loader().load_template(template_id)


def get_all_archetypes() -> List[ClientArchetyp]:
    """Lädt alle Archetypen"""
    return get_loader().get_all_archetypes()


def get_all_templates() -> List[LoesungsTemplate]:
    """Lädt alle Templates"""
    return get_loader().get_all_templates()

"""
Workflow Process für GRAND AGENCY OS

Implementiert den 5-Schritte 'GRAND AGENCY' OS Workflow (Teil 4.1).
Das Herzstück des Betriebssystems; orchestriert den gesamten Prozess.
"""

from typing import Dict, Any, List, Optional
from pathlib import Path
from datetime import datetime
import uuid

from .schema import ArchetypID, TemplateID, LoesungsTemplate, ClientArchetyp
from .entity import Client, Projekt, ProjektStatus, ModulInstance, match_archetyp
from .preset_loader import PresetLoader
from .storage import Storage
from .tracking import JobTracker
from .validation import validate_input, check_template_config


class OS_Workflow:
    """
    Das 'GRAND AGENCY' Betriebssystem Workflow-Engine.

    Implementiert den 5-Schritte Prozess:
    1. Client Onboarding
    2. Archetyp-Zuweisung
    3. Template-Auswahl
    4. Modul-Konfiguration & Angebotserstellung
    5. Workflow-Start
    """

    def __init__(self, registry_path: Path, db_path: Path):
        """
        Initialisiert das OS Workflow-System.

        Args:
            registry_path: Pfad zum registry/ Verzeichnis
            db_path: Pfad zur SQLite-Datenbank
        """
        self.preset_loader = PresetLoader(registry_path)
        self.storage = Storage(db_path)
        self.tracker = JobTracker(db_path)

    # =================================================================
    # SCHRITT 1: Client Onboarding
    # =================================================================

    def step_1_onboard_client(self, client_data: Dict[str, Any]) -> Client:
        """
        Schritt 1: Client Onboarding

        Die Agentur gibt die Stammdaten eines neuen Kunden oder Leads ein.

        Args:
            client_data: Dictionary mit Client-Daten
                - name (required)
                - branche (required)
                - standort (required)
                - mitarbeiter_anzahl (optional)
                - website (optional)
                - jahresumsatz (optional)

        Returns:
            Client-Objekt

        Raises:
            ValueError: Bei ungültigen Daten
        """
        # Validate input
        rules = {
            'name': {'required': True, 'type': 'str'},
            'branche': {'required': True, 'type': 'str'},
            'standort': {'required': True, 'type': 'str'},
            'mitarbeiter_anzahl': {'type': 'int', 'min': 0},
            'jahresumsatz': {'type': 'float', 'min': 0}
        }

        is_valid, errors = validate_input(client_data, rules)
        if not is_valid:
            raise ValueError(f"Invalid client data: {', '.join(errors)}")

        # Create Client
        client = Client(
            id=client_data.get('id', str(uuid.uuid4())),
            name=client_data['name'],
            branche=client_data['branche'],
            standort=client_data['standort'],
            mitarbeiter_anzahl=client_data.get('mitarbeiter_anzahl'),
            website=client_data.get('website'),
            jahresumsatz=client_data.get('jahresumsatz'),
            metadata=client_data.get('metadata', {})
        )

        # Save to storage
        self.storage.save_client(client)

        return client

    # =================================================================
    # SCHRITT 2: Archetyp-Zuweisung
    # =================================================================

    def step_2_assign_archetyp(self, client: Client) -> ArchetypID:
        """
        Schritt 2: Archetyp-Zuweisung

        Das OS analysiert die Eingaben und schlägt einen Archetyp vor.
        Beispiel: 'Spenglerei', 'Bad Reichenhall', '15 Mitarbeiter'
                  -> Vorschlag: 'Archetyp I: Der Hyper-Lokale'

        Args:
            client: Client-Objekt

        Returns:
            ArchetypID (I-VI)
        """
        # Use matching algorithm from entity module
        archetyp_id = match_archetyp(client)

        # Update client with assigned archetyp
        client.archetyp_id = archetyp_id
        client.updated_at = datetime.now()
        self.storage.save_client(client)

        return archetyp_id

    def get_archetyp_details(self, archetyp_id: ArchetypID) -> ClientArchetyp:
        """
        Lädt die Details eines Archetyps aus der Registry.

        Args:
            archetyp_id: Archetyp-ID

        Returns:
            ClientArchetyp mit allen Details
        """
        return self.preset_loader.load_archetyp(archetyp_id.value)

    # =================================================================
    # SCHRITT 3: Template-Auswahl
    # =================================================================

    def step_3_select_template(self, archetyp_id: ArchetypID) -> LoesungsTemplate:
        """
        Schritt 3: Template-Auswahl

        Basierend auf dem Archetyp lädt das OS das passende Lösungs-Template.
        Beispiel: Archetyp I -> Template A1: Lokale Dominanz

        Args:
            archetyp_id: Archetyp-ID

        Returns:
            LoesungsTemplate
        """
        # Load archetyp to get recommended template
        archetyp = self.preset_loader.load_archetyp(archetyp_id.value)
        template_id = archetyp.recommended_template

        # Load template
        template = self.preset_loader.load_template(template_id.value)

        return template

    # =================================================================
    # SCHRITT 4: Modul-Konfiguration & Angebotserstellung
    # =================================================================

    def step_4_configure_modules(
        self,
        client: Client,
        template: LoesungsTemplate,
        selected_module_ids: List[int],
        budget: Optional[float] = None
    ) -> Projekt:
        """
        Schritt 4: Modul-Konfiguration & Angebotserstellung

        Die Agentur konfiguriert das Template und wählt Module aus.
        Beispiel:
        - Modul 1 (CD) wird übersprungen (da vorhanden)
        - Modul 2 (Website Relaunch) wird ausgewählt
        - Modul 3 (Local SEO) wird ausgewählt

        Args:
            client: Client-Objekt
            template: Lösungs-Template
            selected_module_ids: Liste der ausgewählten Modul-IDs
            budget: Optional, Projektbudget

        Returns:
            Projekt-Objekt

        Raises:
            ValueError: Bei ungültiger Konfiguration
        """
        # Validate config
        config = {
            'template_id': template.id.value,
            'selected_modules': selected_module_ids
        }
        is_valid, errors = check_template_config(config)
        if not is_valid:
            raise ValueError(f"Invalid template config: {', '.join(errors)}")

        # Create module instances
        module_instances = []
        for module_id in selected_module_ids:
            template_module = template.get_module_by_id(module_id)
            if not template_module:
                raise ValueError(f"Module {module_id} not found in template {template.id}")

            module_instance = ModulInstance(
                modul_id=template_module.modul_id,
                titel=template_module.titel
            )
            module_instances.append(module_instance)

        # Create project
        projekt = Projekt(
            id=str(uuid.uuid4()),
            client_id=client.id,
            template_id=template.id,
            name=f"{template.name} für {client.name}",
            selected_modules=module_instances,
            budget=budget,
            status=ProjektStatus.PLANNING
        )

        # Save to storage
        self.storage.save_projekt(projekt)

        return projekt

    # =================================================================
    # SCHRITT 5: Workflow-Start
    # =================================================================

    def step_5_start_workflow(self, projekt: Projekt) -> str:
        """
        Schritt 5: Workflow-Start

        Das OS generiert automatisch die Projektphasen, Checklisten,
        Aufgaben und Zeitpläne basierend auf den ausgewählten Modulen.

        Args:
            projekt: Projekt-Objekt

        Returns:
            Job-ID für das Tracking
        """
        job_id = f"workflow_{projekt.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        # Start job tracking
        self.tracker.start_job(
            job_id=job_id,
            job_type="workflow_execution",
            metadata={
                'projekt_id': projekt.id,
                'client_id': projekt.client_id,
                'template_id': projekt.template_id.value,
                'module_count': len(projekt.selected_modules)
            }
        )

        # Update projekt status
        projekt.status = ProjektStatus.IN_PROGRESS
        projekt.start_date = datetime.now()
        projekt.updated_at = datetime.now()
        self.storage.save_projekt(projekt)

        # Log start
        self.tracker.log_info(job_id, f"Workflow gestartet für Projekt: {projekt.name}")
        self.tracker.log_info(job_id, f"Anzahl Module: {len(projekt.selected_modules)}")

        return job_id

    # =================================================================
    # Kompletter End-to-End Workflow
    # =================================================================

    def run_full_workflow(
        self,
        client_data: Dict[str, Any],
        selected_module_ids: Optional[List[int]] = None,
        budget: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Führt den kompletten 5-Schritte Workflow aus.

        Args:
            client_data: Client-Daten für Onboarding
            selected_module_ids: Optional, spezifische Module (sonst: alle)
            budget: Optional, Projektbudget

        Returns:
            Dictionary mit Workflow-Ergebnissen
        """
        job_id = f"full_workflow_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.tracker.start_job(job_id, "full_workflow", metadata=client_data)

        try:
            # Schritt 1: Onboarding
            self.tracker.log_info(job_id, "Schritt 1: Client Onboarding")
            client = self.step_1_onboard_client(client_data)
            self.tracker.update_progress(job_id, 20)

            # Schritt 2: Archetyp-Zuweisung
            self.tracker.log_info(job_id, "Schritt 2: Archetyp-Zuweisung")
            archetyp_id = self.step_2_assign_archetyp(client)
            archetyp = self.get_archetyp_details(archetyp_id)
            self.tracker.log_info(job_id, f"Archetyp zugewiesen: {archetyp.name}")
            self.tracker.update_progress(job_id, 40)

            # Schritt 3: Template-Auswahl
            self.tracker.log_info(job_id, "Schritt 3: Template-Auswahl")
            template = self.step_3_select_template(archetyp_id)
            self.tracker.log_info(job_id, f"Template ausgewählt: {template.name}")
            self.tracker.update_progress(job_id, 60)

            # Schritt 4: Modul-Konfiguration
            self.tracker.log_info(job_id, "Schritt 4: Modul-Konfiguration")
            if selected_module_ids is None:
                # Select all modules by default
                selected_module_ids = [m.modul_id for m in template.workflow_module]

            projekt = self.step_4_configure_modules(
                client=client,
                template=template,
                selected_module_ids=selected_module_ids,
                budget=budget
            )
            self.tracker.log_info(job_id, f"Projekt erstellt: {projekt.name}")
            self.tracker.update_progress(job_id, 80)

            # Schritt 5: Workflow-Start
            self.tracker.log_info(job_id, "Schritt 5: Workflow-Start")
            workflow_job_id = self.step_5_start_workflow(projekt)
            self.tracker.update_progress(job_id, 100)

            # Mark as success
            self.tracker.mark_job_success(job_id)

            return {
                'success': True,
                'job_id': job_id,
                'client': {
                    'id': client.id,
                    'name': client.name,
                    'archetyp': archetyp.name
                },
                'projekt': {
                    'id': projekt.id,
                    'name': projekt.name,
                    'template': template.name,
                    'modules': [m.titel for m in projekt.selected_modules]
                },
                'workflow_job_id': workflow_job_id
            }

        except Exception as e:
            self.tracker.log_error(job_id, str(e))
            self.tracker.mark_job_failed(job_id, str(e))
            return {
                'success': False,
                'error': str(e),
                'job_id': job_id
            }

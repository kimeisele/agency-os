#!/usr/bin/env python3
"""
GRAND AGENCY OS - CLI Tool

Production-ready CLI für Agentur-Workflows und Batch-Processing.
"""

import click
import sys
from pathlib import Path
from typing import Optional
import json

from .core.process import OS_Workflow
from .core.preset_loader import init_loader
from .core.io import read_csv, write_json
from .core.transform import map_csv_to_client
from .core.schema import TemplateID


# Default paths
DEFAULT_REGISTRY_PATH = Path(__file__).parent.parent / "registry"
DEFAULT_DB_PATH = Path(__file__).parent.parent / "data" / "agency_os.db"
DEFAULT_OUTPUT_PATH = Path(__file__).parent.parent / "output"


@click.group()
@click.version_option(version="1.0.0")
@click.option('--registry', type=click.Path(exists=True), default=str(DEFAULT_REGISTRY_PATH),
              help='Pfad zum Registry-Verzeichnis')
@click.option('--db', type=click.Path(), default=str(DEFAULT_DB_PATH),
              help='Pfad zur SQLite-Datenbank')
@click.pass_context
def cli(ctx, registry, db):
    """
    GRAND AGENCY OS - Production-ready Betriebssystem für Agentur-Workflows.

    Implementiert den 5-Schritte Workflow:
    1. Client Onboarding
    2. Archetyp-Zuweisung
    3. Template-Auswahl
    4. Modul-Konfiguration
    5. Workflow-Start
    """
    ctx.ensure_object(dict)
    ctx.obj['REGISTRY_PATH'] = Path(registry)
    ctx.obj['DB_PATH'] = Path(db)

    # Initialize preset loader
    init_loader(Path(registry))


@cli.command()
@click.option('--name', required=True, help='Client-Name')
@click.option('--branche', required=True, help='Branche')
@click.option('--standort', required=True, help='Standort')
@click.option('--mitarbeiter', type=int, help='Anzahl Mitarbeiter')
@click.option('--website', help='Website-URL')
@click.option('--jahresumsatz', type=float, help='Jahresumsatz in EUR')
@click.pass_context
def onboard(ctx, name, branche, standort, mitarbeiter, website, jahresumsatz):
    """
    Schritt 1: Onboarding eines neuen Clients.

    Beispiel:
        agency-os onboard --name "Spenglerei Müller" --branche "Handwerk" --standort "Bad Reichenhall" --mitarbeiter 15
    """
    workflow = OS_Workflow(ctx.obj['REGISTRY_PATH'], ctx.obj['DB_PATH'])

    client_data = {
        'name': name,
        'branche': branche,
        'standort': standort,
        'mitarbeiter_anzahl': mitarbeiter,
        'website': website,
        'jahresumsatz': jahresumsatz
    }

    try:
        client = workflow.step_1_onboard_client(client_data)
        click.echo(f"✓ Client erfolgreich angelegt: {client.name} (ID: {client.id})")

        # Automatically assign archetyp
        archetyp_id = workflow.step_2_assign_archetyp(client)
        archetyp = workflow.get_archetyp_details(archetyp_id)
        click.echo(f"✓ Archetyp zugewiesen: {archetyp.name}")

        # Show recommended template
        template = workflow.step_3_select_template(archetyp_id)
        click.echo(f"✓ Empfohlenes Template: {template.name}")
        click.echo(f"\nVerfügbare Module:")
        for module in template.workflow_module:
            optional_tag = " (optional)" if module.optional else ""
            click.echo(f"  {module.modul_id}. {module.titel}{optional_tag}")

        click.echo(f"\nClient-ID: {client.id}")
        click.echo("Nächster Schritt: 'agency-os workflow --client-id {client.id}'")

    except Exception as e:
        click.echo(f"✗ Fehler: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--client-id', required=True, help='Client-ID')
@click.option('--modules', help='Komma-getrennte Modul-IDs (z.B. "2,3,4")')
@click.option('--budget', type=float, help='Projektbudget in EUR')
@click.pass_context
def workflow(ctx, client_id, modules, budget):
    """
    Kompletter Workflow: Erstellt Projekt und startet Workflow.

    Beispiel:
        agency-os workflow --client-id abc123 --modules "2,3,4" --budget 5000
    """
    workflow_engine = OS_Workflow(ctx.obj['REGISTRY_PATH'], ctx.obj['DB_PATH'])

    try:
        # Load client
        client = workflow_engine.storage.get_client(client_id)
        if not client:
            click.echo(f"✗ Client mit ID {client_id} nicht gefunden", err=True)
            sys.exit(1)

        click.echo(f"Client: {client.name}")
        click.echo(f"Archetyp: {client.archetyp_id.value if client.archetyp_id else 'Nicht zugewiesen'}")

        # Get template
        if not client.archetyp_id:
            click.echo("✗ Client hat keinen Archetyp. Bitte zuerst onboarden.", err=True)
            sys.exit(1)

        template = workflow_engine.step_3_select_template(client.archetyp_id)
        click.echo(f"Template: {template.name}")

        # Parse modules
        if modules:
            selected_modules = [int(m.strip()) for m in modules.split(',')]
        else:
            # Select all non-optional modules by default
            selected_modules = [m.modul_id for m in template.workflow_module if not m.optional]

        click.echo(f"Ausgewählte Module: {selected_modules}")

        # Create projekt
        projekt = workflow_engine.step_4_configure_modules(
            client=client,
            template=template,
            selected_module_ids=selected_modules,
            budget=budget
        )

        click.echo(f"✓ Projekt erstellt: {projekt.name} (ID: {projekt.id})")

        # Start workflow
        job_id = workflow_engine.step_5_start_workflow(projekt)
        click.echo(f"✓ Workflow gestartet (Job-ID: {job_id})")
        click.echo(f"\nProjekt-Status: {projekt.status.value}")
        click.echo(f"Anzahl Module: {len(projekt.selected_modules)}")

    except Exception as e:
        click.echo(f"✗ Fehler: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--csv', 'csv_file', required=True, type=click.Path(exists=True), help='CSV-Datei mit Client-Daten')
@click.option('--output', type=click.Path(), default=str(DEFAULT_OUTPUT_PATH), help='Output-Verzeichnis')
@click.pass_context
def batch(ctx, csv_file, output):
    """
    Batch-Import von Clients aus CSV.

    CSV-Format: id, name, branche, standort, mitarbeiter_anzahl, website, jahresumsatz

    Beispiel:
        agency-os batch --csv clients.csv --output ./results
    """
    workflow = OS_Workflow(ctx.obj['REGISTRY_PATH'], ctx.obj['DB_PATH'])
    output_path = Path(output)
    output_path.mkdir(parents=True, exist_ok=True)

    try:
        # Read CSV
        rows = read_csv(Path(csv_file))
        click.echo(f"Gefundene Clients: {len(rows)}")

        results = []

        for i, row in enumerate(rows, 1):
            click.echo(f"\n[{i}/{len(rows)}] Verarbeite: {row.get('name', 'Unknown')}")

            try:
                # Transform and onboard
                client = map_csv_to_client(row)
                workflow.storage.save_client(client)

                # Assign archetyp
                archetyp_id = workflow.step_2_assign_archetyp(client)
                archetyp = workflow.get_archetyp_details(archetyp_id)

                click.echo(f"  ✓ Archetyp: {archetyp.name}")

                results.append({
                    'client_id': client.id,
                    'name': client.name,
                    'archetyp': archetyp.name,
                    'status': 'success'
                })

            except Exception as e:
                click.echo(f"  ✗ Fehler: {e}")
                results.append({
                    'name': row.get('name', 'Unknown'),
                    'status': 'error',
                    'error': str(e)
                })

        # Save results
        results_file = output_path / 'batch_results.json'
        write_json(results_file, {'total': len(rows), 'results': results})

        click.echo(f"\n✓ Batch-Import abgeschlossen")
        click.echo(f"Erfolgreich: {sum(1 for r in results if r['status'] == 'success')}/{len(rows)}")
        click.echo(f"Ergebnisse gespeichert: {results_file}")

    except Exception as e:
        click.echo(f"✗ Fehler beim Batch-Import: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.pass_context
def list_archetypes(ctx):
    """Zeigt alle verfügbaren Archetypen an."""
    from .core.preset_loader import get_all_archetypes

    try:
        archetypes = get_all_archetypes()

        click.echo("\nVerfügbare Client-Archetypen:\n")
        for archetyp in archetypes:
            click.echo(f"{archetyp.id.value}. {archetyp.name}")
            click.echo(f"   Empfohlenes Template: {archetyp.recommended_template.value}")
            click.echo(f"   Pain Points: {', '.join(archetyp.typische_pain_points[:2])}")
            click.echo()

    except Exception as e:
        click.echo(f"✗ Fehler: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.pass_context
def list_templates(ctx):
    """Zeigt alle verfügbaren Lösungs-Templates an."""
    from .core.preset_loader import get_all_templates

    try:
        templates = get_all_templates()

        click.echo("\nVerfügbare Lösungs-Templates:\n")
        for template in templates:
            click.echo(f"{template.id.value}. {template.name}")
            click.echo(f"   Für Archetyp: {template.fuer_archetyp.value}")
            click.echo(f"   Module: {len(template.workflow_module)}")
            for module in template.workflow_module:
                optional_tag = " (optional)" if module.optional else ""
                click.echo(f"     - {module.modul_id}. {module.titel}{optional_tag}")
            click.echo()

    except Exception as e:
        click.echo(f"✗ Fehler: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--job-id', help='Job-ID für Status-Abfrage')
@click.option('--recent', type=int, default=10, help='Anzahl der letzten Jobs')
@click.pass_context
def status(ctx, job_id, recent):
    """Zeigt Job-Status und Historie an."""
    workflow = OS_Workflow(ctx.obj['REGISTRY_PATH'], ctx.obj['DB_PATH'])

    try:
        if job_id:
            # Show specific job
            job_status = workflow.tracker.get_job_status(job_id)
            if not job_status:
                click.echo(f"✗ Job {job_id} nicht gefunden", err=True)
                sys.exit(1)

            click.echo(f"\nJob: {job_id}")
            click.echo(f"Typ: {job_status['job_type']}")
            click.echo(f"Status: {job_status['status']}")
            click.echo(f"Gestartet: {job_status['started_at']}")
            if job_status['completed_at']:
                click.echo(f"Abgeschlossen: {job_status['completed_at']}")
            click.echo(f"Fortschritt: {job_status['progress']}%")

            if job_status['error_message']:
                click.echo(f"\nFehler: {job_status['error_message']}")

            # Show logs
            logs = workflow.tracker.get_job_logs(job_id)
            if logs:
                click.echo(f"\nLogs:")
                for log in logs:
                    click.echo(f"  [{log['level']}] {log['message']}")

        else:
            # Show recent jobs
            jobs = workflow.tracker.get_recent_jobs(recent)
            click.echo(f"\nLetzte {len(jobs)} Jobs:\n")
            for job in jobs:
                status_icon = "✓" if job['status'] == 'success' else ("✗" if job['status'] == 'failed' else "⋯")
                click.echo(f"{status_icon} {job['job_id']} - {job['job_type']} - {job['status']} ({job['progress']}%)")

    except Exception as e:
        click.echo(f"✗ Fehler: {e}", err=True)
        sys.exit(1)


def main():
    """Entry point for CLI"""
    cli(obj={})


if __name__ == '__main__':
    main()

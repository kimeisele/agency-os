"""
Daten-Mapping für GRAND AGENCY OS

Mapping von Rohdaten (CSV-Zeilen) zu Input für Template-Module.
Entkoppelt Rohdaten von der Logik der Template-Module.
"""

from typing import Dict, Any, List, Optional
from .entity import Client
from .schema import ArchetypID, TemplateID


def map_csv_to_client(row: Dict[str, str]) -> Client:
    """
    Mappt eine CSV-Zeile zu einem Client-Objekt.

    Erwartete CSV-Spalten:
    - id, name, branche, standort
    - mitarbeiter_anzahl (optional)
    - website (optional)
    - jahresumsatz (optional)

    Args:
        row: Dictionary mit CSV-Daten

    Returns:
        Client-Objekt

    Raises:
        ValueError: Bei fehlenden Pflichtfeldern
    """
    required_fields = ['id', 'name', 'branche', 'standort']
    for field in required_fields:
        if field not in row or not row[field]:
            raise ValueError(f"Missing required field: {field}")

    # Parse optional numeric fields
    mitarbeiter_anzahl = None
    if 'mitarbeiter_anzahl' in row and row['mitarbeiter_anzahl']:
        try:
            mitarbeiter_anzahl = int(row['mitarbeiter_anzahl'])
        except ValueError:
            pass

    jahresumsatz = None
    if 'jahresumsatz' in row and row['jahresumsatz']:
        try:
            jahresumsatz = float(row['jahresumsatz'])
        except ValueError:
            pass

    return Client(
        id=row['id'],
        name=row['name'],
        branche=row['branche'],
        standort=row['standort'],
        mitarbeiter_anzahl=mitarbeiter_anzahl,
        website=row.get('website'),
        jahresumsatz=jahresumsatz
    )


def map_csv_to_social_campaign(row: Dict[str, str]) -> Dict[str, Any]:
    """
    Mappt CSV-Daten zu Social Media Kampagnen-Input.

    Erwartete Felder:
    - campaign_name
    - target_audience
    - budget
    - duration_days

    Args:
        row: Dictionary mit CSV-Daten

    Returns:
        Dictionary mit Kampagnen-Daten
    """
    return {
        'campaign_name': row.get('campaign_name', ''),
        'target_audience': row.get('target_audience', ''),
        'budget': float(row['budget']) if row.get('budget') else 0.0,
        'duration_days': int(row['duration_days']) if row.get('duration_days') else 30,
        'platform': row.get('platform', 'Meta'),  # Default: Meta Ads
        'objective': row.get('objective', 'REACH')
    }


def map_data_to_briefing(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Mappt generische Daten zu einem Projekt-Briefing.

    Args:
        data: Dictionary mit Projekt-Daten

    Returns:
        Strukturiertes Briefing-Dictionary
    """
    return {
        'projekt_name': data.get('name', 'Unbenanntes Projekt'),
        'client_name': data.get('client_name', ''),
        'ziele': data.get('ziele', []),
        'zielgruppe': data.get('zielgruppe', ''),
        'budget': data.get('budget', 0.0),
        'timeline': data.get('timeline', ''),
        'besonderheiten': data.get('besonderheiten', ''),
        'deliverables': data.get('deliverables', [])
    }


def map_client_to_template_input(client: Client, template_id: TemplateID) -> Dict[str, Any]:
    """
    Mappt Client-Daten zu Template-spezifischem Input.

    Args:
        client: Client-Objekt
        template_id: ID des zu verwendenden Templates

    Returns:
        Dictionary mit Template-spezifischen Daten
    """
    base_data = {
        'client_id': client.id,
        'client_name': client.name,
        'branche': client.branche,
        'standort': client.standort,
        'mitarbeiter_anzahl': client.mitarbeiter_anzahl,
        'website': client.website,
    }

    # Template-spezifische Anpassungen
    if template_id == TemplateID.A1:  # Lokale Dominanz
        base_data.update({
            'fokus': 'local_seo_recruiting',
            'priority_module': 4,  # Social Recruiting
            'gmb_required': True
        })
    elif template_id == TemplateID.A2:  # Direktbuchung
        base_data.update({
            'fokus': 'booking_engine',
            'ota_check': True,
            'content_production': True
        })
    elif template_id == TemplateID.B1:  # B2B Lead-Maschine
        base_data.update({
            'fokus': 'lead_generation',
            'content_strategy': True,
            'lead_magnets': ['whitepaper', 'case_study']
        })

    return base_data

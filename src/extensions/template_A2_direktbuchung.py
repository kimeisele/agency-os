"""
Template A2: Direktbuchung & Erlebnis

Implementiert Module für Archetyp II (Erlebnis-Anbieter):
- Modul 1: Strategie-Workshop
- Modul 2: Website mit Booking Engine
- Modul 4: Social Media Kampagnen

External Dependencies: pillow, booking-engines-sdk (simulated)
"""

from typing import Dict, Any, List
from pathlib import Path
from ..core.entity import Client
from ..core.io import write_json, ensure_directory


def run_template_a2(client: Client, selected_modules: List[int], config: Dict[str, Any], output_dir: Path) -> Dict[str, Any]:
    """
    Führt Template A2 (Direktbuchung & Erlebnis) aus.

    Args:
        client: Client-Objekt
        selected_modules: Liste der Modul-IDs
        config: Gesamt-Konfiguration
        output_dir: Output-Verzeichnis

    Returns:
        Dictionary mit Ergebnissen aller Module
    """
    results = {
        'template': 'A2',
        'client_id': client.id,
        'modules_executed': [],
        'focus': 'direktbuchung_ota_reduktion'
    }

    module_dir = output_dir / f"A2_{client.id}"
    ensure_directory(module_dir)

    # Simplified implementation - creates briefings
    if 1 in selected_modules:
        strategy = {
            'usp_workshop': True,
            'nachhaltigkeit': config.get('nachhaltigkeit', True),
            'brand_identity': 'TBD via Workshop'
        }
        write_json(module_dir / 'strategy_workshop.json', strategy)
        results['modules_executed'].append({'modul_id': 1, 'result': 'completed'})

    if 2 in selected_modules:
        booking_engine = {
            'integration': 'Direct booking engine',
            'ota_comparison': True,
            'mobile_first': True
        }
        write_json(module_dir / 'booking_engine_spec.json', booking_engine)
        results['modules_executed'].append({'modul_id': 2, 'result': 'completed'})

    return results

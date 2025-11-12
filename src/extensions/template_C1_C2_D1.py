"""
Templates C1, C2, D1

Sammelt Implementierungen für:
- C1: Frequenz & Standort (Einzelhandel)
- C2: Bürger & Mitglieder (Kommunen, Vereine)
- D1: Global Brand Compliance

External Dependencies: google-ads-api (simulated)
"""

from typing import Dict, Any, List
from pathlib import Path
from ..core.entity import Client
from ..core.io import write_json, ensure_directory


def run_template_c1(client: Client, selected_modules: List[int], config: Dict[str, Any], output_dir: Path) -> Dict[str, Any]:
    """Führt Template C1 (Frequenz & Standort) aus."""
    results = {
        'template': 'C1',
        'client_id': client.id,
        'modules_executed': [],
        'focus': 'local_seo_einzelhandel'
    }

    module_dir = output_dir / f"C1_{client.id}"
    ensure_directory(module_dir)

    if 1 in selected_modules:
        gmb_plan = {'priority': 'GMB Optimierung', 'local_seo': True}
        write_json(module_dir / 'gmb_retail_plan.json', gmb_plan)
        results['modules_executed'].append({'modul_id': 1, 'result': 'completed'})

    return results


def run_template_c2(client: Client, selected_modules: List[int], config: Dict[str, Any], output_dir: Path) -> Dict[str, Any]:
    """Führt Template C2 (Bürger & Mitglieder) aus."""
    results = {
        'template': 'C2',
        'client_id': client.id,
        'modules_executed': [],
        'focus': 'buergerservice_mitglieder'
    }

    module_dir = output_dir / f"C2_{client.id}"
    ensure_directory(module_dir)

    if 1 in selected_modules:
        portal_plan = {'type': 'buergerservice_portal', 'barrierefreiheit': True}
        write_json(module_dir / 'portal_plan.json', portal_plan)
        results['modules_executed'].append({'modul_id': 1, 'result': 'completed'})

    return results


def run_template_d1(client: Client, selected_modules: List[int], config: Dict[str, Any], output_dir: Path) -> Dict[str, Any]:
    """Führt Template D1 (Global Brand Compliance) aus."""
    results = {
        'template': 'D1',
        'client_id': client.id,
        'modules_executed': [],
        'focus': 'brand_compliance'
    }

    module_dir = output_dir / f"D1_{client.id}"
    ensure_directory(module_dir)

    if 2 in selected_modules:
        adaption = {'global_to_local': True, 'cd_compliance': True}
        write_json(module_dir / 'kampagnen_adaption.json', adaption)
        results['modules_executed'].append({'modul_id': 2, 'result': 'completed'})

    return results

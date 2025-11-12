"""
Template A1: Lokale Dominanz

Implementiert Module für Archetyp I (Hyper-Lokale):
- Modul 2: Website Relaunch
- Modul 3: Local SEO / GMB
- Modul 4: Social Recruiting Kampagne

External Dependencies: pillow, meta-ads-sdk (simulated), google-my-business-api (simulated)
"""

from typing import Dict, Any, List
from pathlib import Path
from ..core.entity import Client
from ..core.io import write_json, ensure_directory


class ModulA1_2_WebsiteRelaunch:
    """Modul 2: Website Relaunch (Fokus: Vertrauen & Portfolio)"""

    def run(self, client: Client, config: Dict[str, Any], output_dir: Path) -> Dict[str, Any]:
        """
        Erstellt Website-Struktur und Briefing für einen lokalen Handwerksbetrieb.

        Args:
            client: Client-Objekt
            config: Modul-Konfiguration
            output_dir: Output-Verzeichnis

        Returns:
            Dictionary mit Ergebnissen
        """
        ensure_directory(output_dir)

        website_briefing = {
            'client_name': client.name,
            'branche': client.branche,
            'standort': client.standort,
            'website_typ': 'Handwerksbetrieb',
            'fokus': 'Vertrauen & Portfolio',
            'seiten': [
                {
                    'name': 'Startseite',
                    'elemente': ['Hero mit USP', 'Leistungsübersicht', 'Referenzen-Slider', 'Kontakt-CTA']
                },
                {
                    'name': 'Über Uns',
                    'elemente': ['Team-Fotos', 'Geschichte', 'Werte', 'Zertifikate']
                },
                {
                    'name': 'Leistungen',
                    'elemente': ['Detail-Beschreibungen', 'Preisindikationen', 'Prozess-Ablauf']
                },
                {
                    'name': 'Referenzen',
                    'elemente': ['Projekt-Galerie', 'Kundenstimmen', 'Vorher-Nachher']
                },
                {
                    'name': 'Kontakt',
                    'elemente': ['Kontaktformular', 'Telefon prominent', 'Anfahrt/Maps', 'Öffnungszeiten']
                }
            ],
            'technische_anforderungen': [
                'Responsive Design (Mobile First)',
                'DSGVO-konform',
                'Barrierefreiheit (WCAG 2.1)',
                'Ladezeit < 3 Sekunden'
            ],
            'deliverables': [
                'Wireframes',
                'Design-Mockups',
                'Entwickelte Website',
                'Content-Erstellung'
            ]
        }

        # Save briefing
        output_file = output_dir / f"website_briefing_{client.id}.json"
        write_json(output_file, website_briefing)

        return {
            'status': 'completed',
            'output_file': str(output_file),
            'seiten_anzahl': len(website_briefing['seiten'])
        }


class ModulA1_3_LocalSEO:
    """Modul 3: Lokale Sichtbarkeit (Local SEO / GMB)"""

    def run(self, client: Client, config: Dict[str, Any], output_dir: Path) -> Dict[str, Any]:
        """
        Erstellt GMB-Optimierungs-Plan und Local SEO Checkliste.

        Args:
            client: Client-Objekt
            config: Modul-Konfiguration
            output_dir: Output-Verzeichnis

        Returns:
            Dictionary mit Ergebnissen
        """
        ensure_directory(output_dir)

        gmb_plan = {
            'client_name': client.name,
            'business_category': client.branche,
            'standort': client.standort,
            'gmb_setup': {
                'business_name': client.name,
                'address': config.get('address', client.standort),
                'phone': config.get('phone', 'TBD'),
                'website': client.website or 'TBD',
                'categories': self._suggest_categories(client.branche),
                'opening_hours': config.get('opening_hours', 'Mo-Fr 8-17 Uhr')
            },
            'content_plan': {
                'photos': [
                    'Außenansicht des Betriebs',
                    'Team-Fotos',
                    'Arbeitsbeispiele (mind. 10)',
                    'Werkstatt/Fahrzeuge'
                ],
                'posts_schedule': 'Wöchentlich: Projekt-Updates, Tipps, Angebote',
                'reviews_management': 'Aktive Bewertungs-Anfragen nach Projektabschluss'
            },
            'local_citations': [
                'Gelbe Seiten',
                'Branchenbuch Deutschland',
                'Yelp',
                'Local.ch (wenn grenznahe Region)',
                'Branchenspezifische Verzeichnisse'
            ],
            'kpis': [
                'GMB Views (Ziel: +50% in 3 Monaten)',
                'Anrufe über GMB (Ziel: 20+/Monat)',
                'Route-Anfragen',
                'Website-Klicks von GMB'
            ]
        }

        # Save GMB plan
        output_file = output_dir / f"gmb_plan_{client.id}.json"
        write_json(output_file, gmb_plan)

        return {
            'status': 'completed',
            'output_file': str(output_file),
            'citations_count': len(gmb_plan['local_citations'])
        }

    def _suggest_categories(self, branche: str) -> List[str]:
        """Schlägt GMB-Kategorien basierend auf Branche vor"""
        branche_lower = branche.lower()
        if 'spengl' in branche_lower or 'dach' in branche_lower:
            return ['Dachdecker', 'Spenglerei', 'Dachdeckerbedarf']
        elif 'schreiner' in branche_lower or 'tischler' in branche_lower:
            return ['Tischlerei', 'Schreinerei', 'Möbelgeschäft']
        elif 'elektr' in branche_lower:
            return ['Elektriker', 'Elektroinstallation']
        elif 'maler' in branche_lower:
            return ['Malerbetrieb', 'Malergeschäft']
        else:
            return ['Handwerk', 'Dienstleister']


class ModulA1_4_SocialRecruiting:
    """Modul 4: Social Recruiting Kampagne (Kritisches Upsell)"""

    def run(self, client: Client, config: Dict[str, Any], output_dir: Path) -> Dict[str, Any]:
        """
        Erstellt Social Recruiting Kampagnen-Plan für Fachkräftegewinnung.

        Args:
            client: Client-Objekt
            config: Modul-Konfiguration
            output_dir: Output-Verzeichnis

        Returns:
            Dictionary mit Ergebnissen
        """
        ensure_directory(output_dir)

        recruiting_plan = {
            'client_name': client.name,
            'ziel': 'Fachkräfte und Auszubildende gewinnen',
            'budget': config.get('budget', 500),  # EUR
            'duration_days': config.get('duration', 30),
            'landingpage': {
                'url': f"{client.website or 'TBD'}/karriere",
                'sections': [
                    'Header: "Wir stellen ein!"',
                    'Über uns als Arbeitgeber',
                    'Offene Stellen',
                    'Team-Einblicke (Fotos/Videos)',
                    'Benefits (Weiterbildung, Gehalt, Firmenfahrzeug)',
                    'Bewerbungsformular (einfach!)'
                ]
            },
            'video_content': {
                'format': 'Authentische Einblicke',
                'dauer': '30-60 Sekunden',
                'themen': [
                    'Tag im Leben eines Mitarbeiters',
                    'Interview mit Geschäftsführer',
                    'Projekt-Highlight',
                    'Team-Vorstellung'
                ]
            },
            'meta_ads_kampagne': {
                'plattformen': ['Facebook', 'Instagram'],
                'zielgruppe': {
                    'alter': '18-35',
                    'region': f'{client.standort} + 50km Umkreis',
                    'interessen': ['Handwerk', 'Jobs', 'Ausbildung'],
                    'custom_audience': 'Lookalike von bestehenden Mitarbeitern'
                },
                'ad_creative': [
                    'Carousel: Team-Fotos + Benefits',
                    'Video: Einblick in Arbeitsalltag',
                    'Single Image: Stellenanzeige mit klarem CTA'
                ],
                'cta': 'Jetzt bewerben',
                'budget_allocation': {
                    'facebook': '60%',
                    'instagram': '40%'
                }
            },
            'success_metrics': {
                'erwartete_bewerbungen': '15-30',
                'cost_per_application': '15-30 EUR',
                'landingpage_conversion_rate': '5-10%'
            },
            'benchmark': 'Fallstudie Timo Wendler: 450€ → 29 Bewerbungen'
        }

        # Save recruiting plan
        output_file = output_dir / f"recruiting_plan_{client.id}.json"
        write_json(output_file, recruiting_plan)

        return {
            'status': 'completed',
            'output_file': str(output_file),
            'estimated_applications': recruiting_plan['success_metrics']['erwartete_bewerbungen']
        }


def run_template_a1(client: Client, selected_modules: List[int], config: Dict[str, Any], output_dir: Path) -> Dict[str, Any]:
    """
    Führt Template A1 (Lokale Dominanz) aus.

    Args:
        client: Client-Objekt
        selected_modules: Liste der Modul-IDs
        config: Gesamt-Konfiguration
        output_dir: Output-Verzeichnis

    Returns:
        Dictionary mit Ergebnissen aller Module
    """
    results = {
        'template': 'A1',
        'client_id': client.id,
        'modules_executed': []
    }

    module_dir = output_dir / f"A1_{client.id}"
    ensure_directory(module_dir)

    # Execute selected modules
    if 2 in selected_modules:
        mod2 = ModulA1_2_WebsiteRelaunch()
        result = mod2.run(client, config.get('modul_2', {}), module_dir)
        results['modules_executed'].append({'modul_id': 2, 'result': result})

    if 3 in selected_modules:
        mod3 = ModulA1_3_LocalSEO()
        result = mod3.run(client, config.get('modul_3', {}), module_dir)
        results['modules_executed'].append({'modul_id': 3, 'result': result})

    if 4 in selected_modules:
        mod4 = ModulA1_4_SocialRecruiting()
        result = mod4.run(client, config.get('modul_4', {}), module_dir)
        results['modules_executed'].append({'modul_id': 4, 'result': result})

    return results

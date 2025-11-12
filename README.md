# GRAND AGENCY OS

**Production-ready Betriebssystem für Agentur-Workflows**

Ein modulares, CLI-basiertes Framework für orchestrierte Marketing-Workflows, das von Archetyp I (Hyper-Lokal) bis VI (Global Brand) skaliert.

## Features

- **6 Client-Archetypen** (I-VI): Von Handwerksbetrieben bis Globalkonzernen
- **6 Lösungs-Templates** (A1-D1): Vordefinierte Workflow-Module
- **5-Schritte Workflow**: Client Onboarding → Archetyp-Zuweisung → Template-Auswahl → Modul-Konfiguration → Workflow-Start
- **Batch Processing**: CSV-Import für Massen-Onboarding
- **SQLite Storage**: Lokale Datenbank für Clients, Projekte und Job-Historie
- **Job Tracking**: Status-Tracking für laufende Workflows
- **YAML Registry**: Konfigurierbare Archetypen und Templates ohne Hardcoding

## Architecture

### Core Modules (9 Module, nur stdlib außer pyyaml)

- `schema`: Datenstrukturen (ClientArchetyp, LoesungsTemplate)
- `entity`: Business-Logik (Client, Projekt, Archetyp-Matching)
- `io`: File I/O (CSV, JSON, PDF)
- `storage`: SQLite-DB für Persistenz
- `transform`: Daten-Mapping (CSV → Client)
- `process`: 5-Schritte Workflow-Orchestrierung
- `validation`: Input- und Config-Validierung
- `tracking`: Job- und Status-Tracking
- `preset_loader`: YAML-Registry Loader

### Extension Modules (Template-spezifisch)

- `template_A1_lokale_dominanz`: Website, Local SEO, Social Recruiting
- `template_A2_direktbuchung`: Strategie, Booking Engine, Social Media
- `template_B1_b2b_lead_maschine`: Content-Strategie, Lead Magnets
- `template_C1_C2_D1`: Einzelhandel, Kommunen, Global Brands

## Installation

```bash
# Clone repository
git clone https://github.com/kimeisele/agency-os.git
cd agency-os

# Install dependencies
pip install -r requirements.txt

# Install package (development mode)
pip install -e .
```

## Quick Start

### 1. Onboard a new client

```bash
python -m src.cli onboard \
  --name "Spenglerei Müller" \
  --branche "Handwerk" \
  --standort "Bad Reichenhall" \
  --mitarbeiter 15
```

Output:
```
✓ Client erfolgreich angelegt: Spenglerei Müller (ID: abc123)
✓ Archetyp zugewiesen: Der Hyper-Lokale (Handwerk, Lokale Dienstleister & KMU)
✓ Empfohlenes Template: Lokale Dominanz

Verfügbare Module:
  1. Fundament (Corporate Design) (optional)
  2. Website Relaunch (Fokus: Vertrauen & Portfolio)
  3. Lokale Sichtbarkeit (Local SEO)
  4. Social Recruiting Kampagne (Kritisches Upsell) (optional)

Client-ID: abc123
```

### 2. Create project and start workflow

```bash
python -m src.cli workflow \
  --client-id abc123 \
  --modules "2,3,4" \
  --budget 5000
```

### 3. Batch import from CSV

```bash
python -m src.cli batch --csv clients.csv --output ./results
```

CSV format:
```csv
id,name,branche,standort,mitarbeiter_anzahl,website,jahresumsatz
1,Spenglerei Müller,Handwerk,Bad Reichenhall,15,https://example.com,250000
2,Hotel Alpenblick,Tourismus,Salzburg,30,https://hotel.example,1200000
```

### 4. List available archetypes and templates

```bash
python -m src.cli list-archetypes
python -m src.cli list-templates
```

### 5. Check job status

```bash
python -m src.cli status --recent 10
python -m src.cli status --job-id workflow_abc123_20251112_081530
```

## Archetypen & Templates Mapping

| Archetyp | Name | Template | Fokus |
|----------|------|----------|-------|
| I | Hyper-Lokale (Handwerk, KMU) | A1: Lokale Dominanz | Local SEO, Recruiting |
| II | Erlebnis-Anbieter (Tourismus) | A2: Direktbuchung | Booking Engine, UGC |
| III | Industrie-Partner (B2B) | B1: B2B Lead-Maschine | Lead Magnets, Content |
| IV | Frequenzbringer (Einzelhandel) | C1: Frequenz & Standort | GMB, Foot Traffic |
| V | Öffentliche Stimme (Kommunen) | C2: Bürger & Mitglieder | E-Government, Engagement |
| VI | Global Brand (Konzerne) | D1: Global Brand Compliance | CD-Compliance, Rollout |

## Directory Structure

```
agency-os/
├── src/
│   ├── core/              # 9 Core-Module (870 LOC)
│   │   ├── schema.py
│   │   ├── entity.py
│   │   ├── io.py
│   │   ├── storage.py
│   │   ├── transform.py
│   │   ├── process.py
│   │   ├── validation.py
│   │   ├── tracking.py
│   │   └── preset_loader.py
│   ├── extensions/        # Template-Module (1220 LOC)
│   │   ├── template_A1_lokale_dominanz.py
│   │   ├── template_A2_direktbuchung.py
│   │   ├── template_B1_b2b_lead_maschine.py
│   │   └── template_C1_C2_D1.py
│   └── cli.py             # CLI Entry-Point
├── registry/
│   ├── archetypes/        # 6 Archetyp-YAMLs
│   │   ├── archetyp_I_hyperlokal.yaml
│   │   ├── ...
│   │   └── archetyp_VI_global_brand.yaml
│   └── templates/         # 6 Template-YAMLs
│       ├── template_A1_lokale_dominanz.yaml
│       ├── ...
│       └── template_D1_global_brand_compliance.yaml
├── data/                  # SQLite DB & Job-Tracking
├── output/                # Generated deliverables
├── tests/                 # Unit tests
├── requirements.txt
├── setup.py
└── README.md
```

## Anti-Slop Validation

✅ **Core uses only stdlib** (except preset_loader with pyyaml)
✅ **No hardcoded values in extensions** (all config from YAMLs)
✅ **Preset system present** (registry/ with 12 YAML files)
✅ **9 core modules** (within 8-12 range)
✅ **Extensions isolated** (no cross-imports between templates)

## Development

### Run tests

```bash
pytest tests/ -v --cov=src
```

### Add a new archetyp

1. Create `registry/archetypes/archetyp_VII_new.yaml`
2. Define recommended_template
3. System auto-loads on startup

### Add a new template

1. Create `registry/templates/template_E1_new.yaml`
2. Define workflow_module with modul_id, titel, beschreibung
3. Optionally implement in `src/extensions/`

## Data Model

### Client
```python
Client(
    id=str,
    name=str,
    branche=str,
    standort=str,
    mitarbeiter_anzahl=int,
    website=str,
    jahresumsatz=float,
    archetyp_id=ArchetypID
)
```

### Projekt
```python
Projekt(
    id=str,
    client_id=str,
    template_id=TemplateID,
    name=str,
    status=ProjektStatus,
    selected_modules=List[ModulInstance],
    budget=float
)
```

## Production Deployment

```bash
# Build Docker image
docker build -t agency-os:latest .

# Run CLI in container
docker run -v $(pwd)/data:/app/data agency-os:latest \
  python -m src.cli onboard --name "Test Client" --branche "Handwerk" --standort "München"
```

## License

Proprietary - GRAND AGENCY

## Support

For issues and questions, contact: info@grandagency.example

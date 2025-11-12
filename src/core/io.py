"""
File I/O Module für GRAND AGENCY OS

Handles CSV-Import für Batch, PDF/Bild-Export.
Wird von allen Lösungs-Template-Modulen benötigt.
"""

import csv
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
import io


def read_csv(file_path: Path) -> List[Dict[str, Any]]:
    """
    Liest eine CSV-Datei und gibt eine Liste von Dictionaries zurück.

    Args:
        file_path: Pfad zur CSV-Datei

    Returns:
        Liste von Dictionaries (ein Dict pro Zeile)

    Raises:
        FileNotFoundError: Wenn Datei nicht existiert
        ValueError: Bei ungültigem CSV-Format
    """
    if not file_path.exists():
        raise FileNotFoundError(f"CSV file not found: {file_path}")

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            return list(reader)
    except Exception as e:
        raise ValueError(f"Failed to parse CSV file {file_path}: {e}")


def write_csv(file_path: Path, data: List[Dict[str, Any]], fieldnames: Optional[List[str]] = None):
    """
    Schreibt Daten in eine CSV-Datei.

    Args:
        file_path: Ziel-Pfad
        data: Liste von Dictionaries
        fieldnames: Optional, Liste der Spalten-Namen (wird automatisch ermittelt wenn None)
    """
    if not data:
        raise ValueError("Cannot write empty data to CSV")

    if fieldnames is None:
        fieldnames = list(data[0].keys())

    file_path.parent.mkdir(parents=True, exist_ok=True)

    with open(file_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)


def read_json(file_path: Path) -> Dict[str, Any]:
    """
    Liest eine JSON-Datei.

    Args:
        file_path: Pfad zur JSON-Datei

    Returns:
        Dictionary mit den geladenen Daten
    """
    if not file_path.exists():
        raise FileNotFoundError(f"JSON file not found: {file_path}")

    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def write_json(file_path: Path, data: Dict[str, Any], indent: int = 2):
    """
    Schreibt Daten in eine JSON-Datei.

    Args:
        file_path: Ziel-Pfad
        data: Dictionary zum Speichern
        indent: Einrückung für Lesbarkeit
    """
    file_path.parent.mkdir(parents=True, exist_ok=True)

    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=indent, ensure_ascii=False, default=str)


def write_pdf(file_path: Path, content: bytes):
    """
    Schreibt PDF-Daten in eine Datei.

    Args:
        file_path: Ziel-Pfad
        content: PDF-Bytes
    """
    file_path.parent.mkdir(parents=True, exist_ok=True)

    with open(file_path, 'wb') as f:
        f.write(content)


def write_image(file_path: Path, image_data: bytes, format: str = "PNG"):
    """
    Schreibt Bild-Daten in eine Datei.

    Args:
        file_path: Ziel-Pfad
        image_data: Bild-Bytes oder PIL Image
        format: Bildformat (PNG, JPEG, etc.)
    """
    file_path.parent.mkdir(parents=True, exist_ok=True)

    # Check if image_data is bytes or PIL Image
    if isinstance(image_data, bytes):
        with open(file_path, 'wb') as f:
            f.write(image_data)
    else:
        # Assume PIL Image
        try:
            image_data.save(file_path, format=format)
        except AttributeError:
            raise TypeError("image_data must be bytes or PIL Image")


def ensure_directory(dir_path: Path):
    """
    Stellt sicher, dass ein Verzeichnis existiert.

    Args:
        dir_path: Pfad zum Verzeichnis
    """
    dir_path.mkdir(parents=True, exist_ok=True)

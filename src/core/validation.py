"""
Validierungs-Modul für GRAND AGENCY OS

Validiert Inputs (CSV-Daten) und Konfigurationen (Template-Settings).
Sicherstellung der Datenqualität vor der Batch-Verarbeitung.
"""

import re
from typing import Dict, Any, List, Tuple


class ValidationError(Exception):
    """Custom Exception für Validierungsfehler"""
    pass


def validate_input(data: Dict[str, Any], rules: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Validiert Input-Daten gegen definierte Regeln.

    Args:
        data: Zu validierende Daten
        rules: Dictionary mit Validierungsregeln
            Format: {
                'field_name': {
                    'required': bool,
                    'type': str/int/float,
                    'min': numeric_min,
                    'max': numeric_max,
                    'pattern': regex_pattern,
                    'choices': [valid_options]
                }
            }

    Returns:
        Tuple (is_valid, error_messages)
    """
    errors = []

    for field_name, field_rules in rules.items():
        # Check if required field is present
        if field_rules.get('required', False):
            if field_name not in data or data[field_name] is None or data[field_name] == '':
                errors.append(f"Required field '{field_name}' is missing or empty")
                continue

        # Skip validation if field not present and not required
        if field_name not in data:
            continue

        value = data[field_name]

        # Type validation
        expected_type = field_rules.get('type')
        if expected_type and value is not None:
            if expected_type == 'str' and not isinstance(value, str):
                errors.append(f"Field '{field_name}' must be a string")
            elif expected_type == 'int' and not isinstance(value, int):
                errors.append(f"Field '{field_name}' must be an integer")
            elif expected_type == 'float' and not isinstance(value, (int, float)):
                errors.append(f"Field '{field_name}' must be a number")

        # Min/Max validation for numeric fields
        if isinstance(value, (int, float)):
            if 'min' in field_rules and value < field_rules['min']:
                errors.append(f"Field '{field_name}' must be >= {field_rules['min']}")
            if 'max' in field_rules and value > field_rules['max']:
                errors.append(f"Field '{field_name}' must be <= {field_rules['max']}")

        # Pattern validation for strings
        if isinstance(value, str) and 'pattern' in field_rules:
            pattern = field_rules['pattern']
            if not re.match(pattern, value):
                errors.append(f"Field '{field_name}' does not match required pattern: {pattern}")

        # Choices validation
        if 'choices' in field_rules:
            valid_choices = field_rules['choices']
            if value not in valid_choices:
                errors.append(f"Field '{field_name}' must be one of: {valid_choices}")

    return (len(errors) == 0, errors)


def check_template_config(config: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Validiert Template-Konfiguration.

    Args:
        config: Template-Konfiguration

    Returns:
        Tuple (is_valid, error_messages)
    """
    errors = []

    # Check required keys
    required_keys = ['template_id', 'selected_modules']
    for key in required_keys:
        if key not in config:
            errors.append(f"Missing required config key: {key}")

    # Validate selected_modules
    if 'selected_modules' in config:
        modules = config['selected_modules']
        if not isinstance(modules, list):
            errors.append("'selected_modules' must be a list")
        elif not modules:
            errors.append("At least one module must be selected")
        else:
            # Check that module IDs are valid integers
            for module in modules:
                if not isinstance(module, int) or module < 1:
                    errors.append(f"Invalid module ID: {module}")

    return (len(errors) == 0, errors)


def validate_email(email: str) -> bool:
    """
    Validiert eine E-Mail-Adresse.

    Args:
        email: E-Mail-Adresse

    Returns:
        True wenn gültig, sonst False
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_url(url: str) -> bool:
    """
    Validiert eine URL.

    Args:
        url: URL

    Returns:
        True wenn gültig, sonst False
    """
    pattern = r'^https?://[^\s/$.?#].[^\s]*$'
    return bool(re.match(pattern, url))


def validate_csv_headers(headers: List[str], required_headers: List[str]) -> Tuple[bool, List[str]]:
    """
    Validiert, dass alle erforderlichen CSV-Header vorhanden sind.

    Args:
        headers: Tatsächliche Header aus CSV
        required_headers: Erforderliche Header

    Returns:
        Tuple (is_valid, missing_headers)
    """
    missing = []
    for required in required_headers:
        if required not in headers:
            missing.append(required)

    return (len(missing) == 0, missing)

from typing import Any
from .labels import FIELD_LABELS

def validate_data(values: dict[str, float | None]) -> list[dict[str, Any]]:
    issues = []
    required_groups = {
        "Liquidité": ["current_assets", "current_liabilities", "cash"],
        "Rentabilité": ["revenue", "net_income", "operating_income"],
        "Solvabilité": ["equity", "total_assets", "financial_debt"],
    }
    for group, keys in required_groups.items():
        missing = [k for k in keys if values.get(k) is None]
        if missing:
            issues.append({"type": "DATA_MISSING", "severity": "INFO",
                           "title": f"Données incomplètes — {group}",
                           "detail": "Champs manquants : " + ", ".join(FIELD_LABELS[k].lower() for k in missing),
                           "confidence": 100})
    if values.get("equity") is not None and values.get("total_assets") is not None and values["equity"] > values["total_assets"]:
        issues.append({"type": "DATA_CHECK", "severity": "REVIEW", "title": "Capitaux propres supérieurs au total actif",
                       "detail": "Vérifier le périmètre, les signes et les unités des données.", "confidence": 75})
    return issues

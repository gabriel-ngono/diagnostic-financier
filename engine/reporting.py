from __future__ import annotations
import json
from datetime import datetime, timezone

def build_report(filename_list, values, indicators, validations, failures, actions):
    return {
        "product": "Financial Diagnostic Engine",
        "version": "1.0.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "documents": filename_list,
        "scope": {"depth": "EXPERT", "period": "HISTORIQUE_ET_PREVISIONNEL", "sector": "AUTO"},
        "data": values,
        "indicators": indicators,
        "validation_findings": validations,
        "failures": failures,
        "action_plan": actions,
        "limitations": [
            "Les données extraites automatiquement doivent être vérifiées.",
            "Les seuils sont des repères indicatifs et doivent être adaptés au secteur et au référentiel.",
            "Le diagnostic ne constitue pas un audit légal ni une certification des comptes."
        ]
    }

def to_json(report) -> str:
    return json.dumps(report, ensure_ascii=False, indent=2, default=str)

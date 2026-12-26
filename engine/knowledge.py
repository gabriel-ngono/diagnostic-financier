"""Chargement et validation des catalogues de connaissances FDE."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
KB_DIR = ROOT / "knowledge_base"

class KnowledgeBaseError(ValueError):
    pass

def load_json(name: str) -> dict[str, Any]:
    path = (KB_DIR / name).resolve()
    if KB_DIR.resolve() not in path.parents:
        raise KnowledgeBaseError("Chemin de catalogue invalide")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise KnowledgeBaseError(f"Catalogue illisible : {name}: {exc}") from exc
    if not isinstance(data, dict):
        raise KnowledgeBaseError(f"Le catalogue {name} doit contenir un objet JSON")
    return data

def load_knowledge_base() -> dict[str, dict[str, Any]]:
    files = {
        "metrics": "metrics.json", "rules": "rules.json", "scoring": "scoring.json",
        "dictionary": "data_dictionary.json", "interpretation": "interpretation.json",
        "actions": "action_plans.json",
    }
    result = {key: load_json(filename) for key, filename in files.items()}
    metric_ids = [m.get("id") for m in result["metrics"].get("metrics", [])]
    rule_ids = [r.get("id") for r in result["rules"].get("rules", [])]
    if len(metric_ids) != len(set(metric_ids)) or None in metric_ids:
        raise KnowledgeBaseError("Identifiants d'indicateurs absents ou dupliqués")
    if len(rule_ids) != len(set(rule_ids)) or None in rule_ids:
        raise KnowledgeBaseError("Identifiants de règles absents ou dupliqués")
    return result

from __future__ import annotations
from typing import Any
from .knowledge import load_knowledge_base
from .expression import evaluate_expression, UnsafeExpression
from .scoring import severity
from .labels import FIELD_LABELS

RISK_WEIGHTS = {"impact": .35, "probability": .25, "urgency": .25, "scope": .15}

def score_risk(impact: int, probability: int, urgency: int, scope: int) -> int:
    vals = [max(0, min(100, int(x))) for x in (impact, probability, urgency, scope)]
    return round(sum(v * w for v, w in zip(vals, RISK_WEIGHTS.values())))

def detect_failures(values: dict[str, float | None], indicators: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Évalue les règles déclaratives de rules.json avec un interpréteur sécurisé."""
    kb = load_knowledge_base()
    metric_values = {x.get("metric_id"): x.get("value") for x in indicators if x.get("metric_id")}
    # Alias de compatibilité pour les indicateurs historiques.
    legacy_to_metric = {x.get("code", "").replace("KPI-", "").replace("-", "_"): x.get("value") for x in indicators}
    names = dict(values)
    names.update(metric_values)
    names.update({k: v for k, v in legacy_to_metric.items()})
    failures: list[dict[str, Any]] = []
    for rule in kb["rules"].get("rules", []):
        condition = rule.get("condition", "")
        # La règle générique de donnée manquante est traitée explicitement ci-dessous.
        if "required_field" in condition:
            continue
        try:
            triggered = evaluate_expression(condition, names) is True
        except UnsafeExpression:
            # Une règle non comprise ne doit jamais déclencher une alerte financière.
            continue
        if not triggered:
            continue
        evidence = {}
        for field in rule.get("evidence_fields", []):
            if field in names:
                evidence[field] = names[field]
        impact, probability, urgency, scope = 70, 60, 60, 60
        severity_name = str(rule.get("severity", "medium")).lower()
        if severity_name == "high": impact, urgency = 85, 80
        elif severity_name == "information": impact, urgency = 15, 20
        score = score_risk(impact, probability, urgency, scope)
        failures.append({
            "rule_id": rule["id"], "category": rule.get("category", "AUTRE"),
            "title": rule.get("name", rule["id"]),
            "detail": rule.get("interpretation", "Règle déclenchée."),
            "evidence": evidence, "criticality_score": score,
            "severity": severity(score), "confidence_score": 65 if evidence else 35,
            "recommendations": rule.get("recommendations", []),
            "threshold": rule.get("threshold", {}),
            "false_positive_checks": rule.get("false_positive_checks", []),
            "scoring_model": "risk_only_v1",
        })
    # Les lacunes de données sont des observations de qualité, pas des défaillances financières.
    required = ["revenue", "net_income", "current_assets", "current_liabilities", "cash", "equity", "total_assets"]
    for key in required:
        if values.get(key) is None:
            failures.append({
                "rule_id": "DATA-GAP", "category": "QUALITÉ DES DONNÉES",
                "title": f"Donnée essentielle absente : {FIELD_LABELS[key].lower()}",
                "detail": "Le moteur ne peut pas conclure sur certains aspects sans cette donnée.",
                "evidence": {"missing_field": key}, "criticality_score": 10,
                "severity": "FAIBLE", "confidence_score": 100,
                "recommendations": ["Compléter la donnée à partir d'un état financier vérifié."],
                "scoring_model": "data_quality_observation",
            })
    return sorted(failures, key=lambda x: x["criticality_score"], reverse=True)

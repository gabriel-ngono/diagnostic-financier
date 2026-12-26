from __future__ import annotations
import ast
import math
from typing import Any
from .knowledge import load_knowledge_base
from .expression import evaluate_expression, UnsafeExpression

LEGACY_CODES = {
    "REV_GROWTH":"KPI-REV-GROWTH", "GROSS_MARGIN":"KPI-GROSS-MARGIN",
    "OPERATING_MARGIN":"KPI-OPERATING-MARGIN", "NET_MARGIN":"KPI-NET-MARGIN",
    "CURRENT_RATIO":"KPI-CURRENT-RATIO", "QUICK_RATIO":"KPI-QUICK-RATIO",
    "CASH_RATIO":"KPI-CASH-RATIO", "EQUITY_RATIO":"KPI-EQUITY-RATIO",
    "GEARING":"KPI-GEARING", "ROE":"KPI-ROE", "ROA":"KPI-ROA",
    "INTEREST_COVER":"KPI-INTEREST-COVER", "NWC":"KPI-NWC", "WCR":"KPI-WCR",
    "NET_CASH_SIMPLIFIED":"KPI-NET-CASH",
}

def calculate_indicators(v: dict[str, float | None]) -> list[dict[str, Any]]:
    """Calcule les indicateurs à partir de metrics.json, sans exécuter de code arbitraire."""
    catalog = load_knowledge_base()["metrics"]["metrics"]
    output: list[dict[str, Any]] = []
    for metric in catalog:
        inputs = metric.get("inputs", [])
        # Aucune donnée manquante n'est assimilée à zéro.
        if not inputs or any(v.get(key) is None for key in inputs):
            value = None
        elif metric["id"] == "GEARING" and v.get("equity", 0) <= 0:
            # Un gearing standard n'est pas interprétable avec des fonds propres nuls/négatifs.
            value = None
        elif metric["id"] == "ROE" and v.get("average_equity", 0) <= 0:
            value = None
        else:
            try:
                value = evaluate_expression(metric["formula"], dict(v))
                if value is not None and (not isinstance(value, (int, float)) or not math.isfinite(float(value))):
                    value = None
            except (UnsafeExpression, ArithmeticError, TypeError, ValueError):
                value = None
        output.append({
            "code": LEGACY_CODES.get(metric["id"], f"KPI-{metric['id']}"),
            "metric_id": metric["id"], "name": metric["label"], "value": value,
            "unit": metric.get("unit", ""), "formula": metric["formula"],
            "interpretation": metric.get("interpretation", {}),
            "cautions": metric.get("cautions", []),
            "inputs": {key: v.get(key) for key in inputs},
        })
    return output

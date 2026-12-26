"""Ce que le site demande au moteur. Entrées et sorties simples : textes, nombres, listes."""
from __future__ import annotations
import re
from typing import Any
from . import presentation as text
from .calculations import calculate_indicators
from .checks import check_calculations
from .detection import detect_failures
from .extractor import extract_document, select_values
from .knowledge import load_knowledge_base
from .labels import FIELD_LABELS
from .normalizer import normalize_label, parse_number
from .recommendations import build_action_plan
from .reporting import build_report
from .validations import validate_data

GROUPS = [
    ("Activité", ["revenue", "revenue_previous", "gross_profit", "ebitda", "operating_income", "interest_expense", "net_income"]),
    ("Ce que l'entreprise possède", ["total_assets", "average_total_assets", "fixed_assets", "current_assets", "inventory",
                                     "receivables", "cash"]),
    ("Ce qui la finance", ["equity", "average_equity", "stable_resources", "financial_debt", "short_term_financial_debt",
                           "current_liabilities", "payables"]),
]


def _excerpt(lines: list, finding: dict) -> list[dict]:
    """La ligne en cause et ses voisines, pour montrer l'erreur dans le document lui-même."""
    quoted = re.search(r"« (.+?) »", finding["message"])
    wanted = normalize_label(quoted.group(1)) if quoted else ""
    there = [i for i, (where, _) in enumerate(lines) if where == finding["where"]]
    index = next((i for i in there if wanted in normalize_label("  |  ".join(lines[i][1]))), None) if wanted or len(there) == 1 else None
    if index is None:
        return []
    start = index
    while len(lines[index][1]) > 1 and start > 0 and index - start < 5 and len(lines[start - 1][1]) > 1:
        start -= 1
    return [{"cells": [_readable(c) for c in cells], "wrong": i == index}
            for i, (_, cells) in enumerate(lines[start:index + 1], start)]


def _readable(cell: str) -> str:
    """« 6000000 » (tableur) devient « 6 000 000 »."""
    return text.amount(parse_number(cell)) if re.fullmatch(r"-?\d{5,}(?:[.,]\d+)?", cell) else cell


def read_document(filename: str, data: bytes, pdf_words: list[list] | None = None) -> dict[str, Any]:
    result = extract_document(filename, data, pdf_words)
    findings = check_calculations(result["lines"], filename)
    return {
        "filename": filename, "pages": result["pages"], "empty_pages": result["empty_pages"],
        "line_count": result["line_count"], "text": result["text"], "candidates": result["candidates"],
        "findings": [{**f, "excerpt": _excerpt(result["lines"], f)} for f in findings],
        "amounts": [{"label": a["label"], "values": "  |  ".join(text.amount(v) for v in a["values"]), "where": a["page"]}
                    for a in result["amounts"]],
    }


def compare_documents(documents: list[dict]) -> dict[str, Any]:
    """Réunit les documents : points à corriger, contradictions, montants retenus."""
    chosen, conflicts = select_values([c for d in documents for c in d["candidates"]])
    findings = [f for d in documents for f in d["findings"]]
    for conflict in conflicts:
        kept = conflict["chosen"]
        others = " ; ".join(f"{text.amount(o['value'])} ({o['page']})" for o in conflict["others"])
        findings.append({
            "message": f"Le document se contredit sur « {FIELD_LABELS[conflict['field']]} » : "
                       f"{text.amount(kept['value'])} ({kept['page']}) mais aussi {others}.",
            "where": kept["page"], "source": kept["source"], "excerpt": []})
    known = [r for r in chosen if r["field"] in FIELD_LABELS]
    return {
        "findings": findings,
        "figures": [{"field": r["field"], "label": FIELD_LABELS[r["field"]], "amount": text.amount(r["value"]),
                     "source": r["source"], "where": r["page"]} for r in known],
    }


def parse_values(entered: dict[str, str]) -> tuple[dict[str, float | None], list[str]]:
    """Une case vide est une donnée absente ; « 0 » reste une vraie valeur nulle. -> (valeurs, cases illisibles)"""
    values = {key: parse_number(entered.get(key) or "") for key in FIELD_LABELS}
    return values, [key for key in FIELD_LABELS if (entered.get(key) or "").strip() and values[key] is None]


def make_report(names: list[str], entered: dict[str, str], findings: list[dict]) -> dict[str, Any]:
    values, _ = parse_values(entered)
    indicators = calculate_indicators(values)
    failures = detect_failures(values, indicators)
    report = build_report(names, values, indicators, validate_data(values), failures, build_action_plan(failures))
    report["calculation_checks"] = findings
    return report


def diagnose(names: list[str], entered: dict[str, str], findings: list[dict]) -> dict[str, Any]:
    _, unreadable = parse_values(entered)
    report = make_report(names, entered, findings)
    base = load_knowledge_base()
    categories = {m["id"]: m["category"] for m in base["metrics"]["metrics"]}
    # « X is not null AND X < 1.0 » : le repère à partir duquel le moteur alerte.
    limits = {m.group(1): {"side": m.group(2), "value": float(m.group(3))} for r in base["rules"]["rules"]
              if (m := re.search(r"\b([A-Z_]+) ([<>]) ([1-9.]\d*(?:\.\d+)?|0\.\d+)$", r["condition"]))}
    return {
        "unreadable": unreadable,
        "summary": text.summary(report),
        "indicators": [{"id": i["metric_id"], "name": i["name"], "category": categories[i["metric_id"]], "value": i["value"],
                        "display": text.indicator_value(i), "meaning": text.meaning(i), "limit": limits.get(i["metric_id"])}
                       for i in report["indicators"] if i["value"] is not None],
        "total": len(report["indicators"]),
        "not_computed": text.not_computed(report),
        "missing": text.missing_data(report),
        "alerts": [{"title": f["title"], "severity": f["severity"], "detail": f["detail"], "evidence": text.evidence_lines(f)}
                   for f in text.alerts(report)],
        "actions": text.recommendations(report),
        "warnings": [f"{v['title']}. {v['detail']}" for v in report["validation_findings"] if v["type"] != "DATA_MISSING"],
        # Ce que l'administrateur du site reçoit : ni fichiers, ni noms, ni montants saisis.
        "shared": {
            "indicators": [{"name": i["name"], "value": i["value"], "unit": i["unit"]}
                           for i in report["indicators"] if i["value"] is not None],
            "failures": [{"title": f["title"], "severity": f["severity"], "category": f["category"],
                          "score": f["criticality_score"]} for f in report["failures"]],
        },
    }


def word_report(names: list[str], entered: dict[str, str], findings: list[dict]) -> bytes:
    return text.word_report(make_report(names, entered, findings))


def catalogue() -> dict[str, Any]:
    """Les cases du formulaire et les indicateurs, tels que le moteur les connaît."""
    return {
        "groups": [{"title": title, "fields": [{"key": k, "label": FIELD_LABELS[k]} for k in keys]} for title, keys in GROUPS],
        "metrics": [{"id": m["id"], "label": m["label"], "category": m["category"], "unit": m["unit"],
                     "needs": [FIELD_LABELS[k] for k in m["inputs"]], "caution": (m.get("cautions") or [""])[0]}
                    for m in load_knowledge_base()["metrics"]["metrics"]],
    }

"""Traduit les résultats du moteur en texte lisible (aucun code ni nom technique)."""
from __future__ import annotations
import io
from typing import Any
from .labels import FIELD_LABELS


def number(value: float, decimals: int = 0) -> str:
    return f"{value:,.{decimals}f}".replace(",", " ").replace(".", ",")


def amount(value: float) -> str:
    return number(value, 0 if float(value).is_integer() or abs(value) >= 1000 else 2)


def indicator_value(indicator: dict[str, Any]) -> str:
    value, unit = indicator["value"], indicator["unit"]
    if unit == "%":
        return f"{number(value, 1)} %"
    if unit == "x":
        return f"{number(value, 2)} fois"
    return amount(value)


def meaning(indicator: dict[str, Any]) -> str:
    """La phrase d'interprétation qui correspond à la valeur obtenue."""
    value, texts = indicator["value"], indicator.get("interpretation", {})
    metric = indicator.get("metric_id")
    key = None
    if "below_1" in texts:
        key = "below_1" if value < .95 else "above_1" if value > 1.05 else "around_1"
    elif metric in ("QUICK_RATIO", "CASH_RATIO", "EQUITY_RATIO"):
        limit = {"QUICK_RATIO": 1, "CASH_RATIO": .2, "EQUITY_RATIO": 10}[metric]
        key = "low" if value < limit else "high"
    elif metric == "GEARING":
        key = "high" if value > 2 else "low"
    elif "negative" in texts or "positive" in texts:
        key = "positive" if value > 0 else "negative" if value < 0 else "zero"
    cautions = indicator.get("cautions") or [""]
    return texts.get(key) or cautions[0]


def computed(report: dict) -> list[dict[str, str]]:
    return [{"Indicateur": i["name"], "Valeur": indicator_value(i), "Ce que cela signifie": meaning(i)}
            for i in report["indicators"] if i["value"] is not None]


def not_computed(report: dict) -> list[str]:
    lines = []
    for i in report["indicators"]:
        if i["value"] is None:
            missing = [FIELD_LABELS.get(k, k).lower() for k, v in i["inputs"].items() if v is None]
            reason = "il manque : " + ", ".join(missing) if missing else "non interprétable avec ces valeurs"
            lines.append(f"{i['name']} ({reason})")
    return lines


def plural(count: int, singular: str, several: str | None = None) -> str:
    return f"{count} {singular if count < 2 else several or singular + 's'}"


def alerts(report: dict) -> list[dict]:
    return [f for f in report["failures"] if f["rule_id"] != "DATA-GAP"]


def missing_data(report: dict) -> list[str]:
    return [FIELD_LABELS.get(f["evidence"]["missing_field"], f["evidence"]["missing_field"])
            for f in report["failures"] if f["rule_id"] == "DATA-GAP"]


def evidence_lines(failure: dict) -> list[str]:
    lines = []
    for key, value in failure["evidence"].items():
        if value is None:
            continue
        if key in FIELD_LABELS:
            lines.append(f"{FIELD_LABELS[key]} : {amount(value)}")
    return lines


def recommendations(report: dict) -> list[str]:
    return list(dict.fromkeys(r for f in alerts(report) for r in f["recommendations"]))


def summary(report: dict) -> str:
    found, total = len(computed(report)), len(report["indicators"])
    count = len(alerts(report))
    errors = len(report.get("calculation_checks", []))
    mistakes = f" {plural(errors, 'erreur ou incohérence de calcul repérée', 'erreurs ou incohérences de calcul repérées')}." if errors else ""
    if not found:
        return mistakes.strip() + " " * bool(mistakes) + ("Le document ne contient pas assez de données pour calculer un indicateur. "
                "Complétez les champs du formulaire avec les montants que vous connaissez.")
    alert_text = ("aucune alerte sur ce qui a pu être vérifié" if not count
                  else f"{plural(count, 'alerte')} à traiter")
    return f"{plural(found, 'indicateur calculé', 'indicateurs calculés')} sur {total}, {alert_text}.{mistakes}"


def check_line(finding: dict) -> str:
    return f"{finding['message']} ({finding['source']}, {finding['where']})"


def word_report(report: dict) -> bytes:
    from docx import Document
    doc = Document()
    doc.add_heading("À corriger avant de présenter à la banque", 0)
    if report["documents"]:
        doc.add_paragraph("Documents analysés : " + ", ".join(report["documents"]))
    doc.add_paragraph(summary(report))

    if report.get("calculation_checks"):
        doc.add_heading("Points à corriger", 1)
        for finding in report["calculation_checks"]:
            doc.add_paragraph(check_line(finding), style="List Bullet")

    doc.add_heading("Données utilisées", 1)
    for key, value in report["data"].items():
        if value is not None:
            doc.add_paragraph(f"{FIELD_LABELS.get(key, key)} : {amount(value)}", style="List Bullet")

    rows = computed(report)
    if rows:
        doc.add_heading("Indicateurs", 1)
        for row in rows:
            par = doc.add_paragraph()
            par.add_run(f"{row['Indicateur']} : {row['Valeur']}. ").bold = True
            par.add_run(row["Ce que cela signifie"])

    doc.add_heading("Alertes", 1)
    if not alerts(report):
        doc.add_paragraph("Aucune alerte avec les données disponibles. Cela ne prouve pas l'absence de risque.")
    for failure in alerts(report):
        doc.add_heading(f"{failure['title']} (gravité {failure['severity'].lower()})", 2)
        doc.add_paragraph(failure["detail"])
        for line in evidence_lines(failure):
            doc.add_paragraph(line, style="List Bullet")

    if recommendations(report):
        doc.add_heading("Actions conseillées", 1)
        for text in recommendations(report):
            doc.add_paragraph(text, style="List Bullet")

    if missing_data(report):
        doc.add_heading("Données non trouvées", 1)
        doc.add_paragraph(", ".join(missing_data(report)) + ".")
    if not_computed(report):
        doc.add_heading("Indicateurs non calculés", 1)
        for line in not_computed(report):
            doc.add_paragraph(line, style="List Bullet")

    doc.add_heading("Limites", 1)
    for line in report["limitations"]:
        doc.add_paragraph(line, style="List Bullet")
    out = io.BytesIO()
    doc.save(out)
    return out.getvalue()

"""Refait les calculs écrits dans un document et signale ceux qui ne tombent pas juste."""
from __future__ import annotations
import re
from .extractor import NUMBER, UNITS, Line, amount, extract_values
from .normalizer import normalize_label, parse_number
from .presentation import amount as fmt, number

# Une unité ou un mot après le nombre (« clients », « kg/j ») ; « x » seul reste le signe multiplier.
_UNIT_WORDS = r"(?:f\s?cfa\s?/\s?(?:kg|m²)|f\s?cfa|(?!x(?![\w²]))[^\W\d_€][\w²€/]{0,11})"
_FACTOR = rf"(?:{NUMBER})(?:\s*(?:millions?|M)(?![\w²]))?(?:\s*{_UNIT_WORDS}(?![\w²]))?"
_FORMULA = re.compile(rf"{_FACTOR}(?:\s*[×x*/]\s*{_FACTOR})+", re.I)
_TOTAL = re.compile(r"^(?:(?:montant|coût|cout)\s+)?total")
_HEADER = re.compile(r"montant|coût|cout|surface|année|annee|poste|rubrique|désignation|valeur|prix", re.I)


def _close(a: float, b: float, tolerance: float = .005) -> bool:
    return abs(a - b) <= max(abs(a), abs(b)) * tolerance


def _percent(cell: str) -> float | None:
    m = re.fullmatch(r"\s*(\d+(?:[.,]\d+)?)\s*%\s*", cell)
    return parse_number(m.group(1)) if m else None


def _rows(lines: list[Line]) -> list[dict]:
    """Lignes de tableau avec leurs montants. Un en-tête ou un paragraphe sépare deux tableaux."""
    rows, block = [], 0
    for where, cells in lines:
        if len(cells) == 1:
            parts = re.split(r"\s*:\s+", cells[0], maxsplit=1)
            if len(parts) == 2 and amount(parts[1]) is not None:
                cells = parts
        values = [v for v in (amount(c) for c in cells[1:]) if v is not None]
        years = len(cells) > 1 and all(re.fullmatch(r"(?:19|20)\d\d", c.strip()) for c in cells[1:])  # « Passif | 2025 » est un en-tête
        if not values or years:
            if years or (len(cells) > 1 and _HEADER.search(" ".join(cells))) or (len(cells) == 1 and len(cells[0]) > 80):
                block += 1
            continue
        rows.append({"label": cells[0], "clean": normalize_label(cells[0]), "values": values, "block": block,
                     "where": where, "percents": [p for p in map(_percent, cells[1:]) if p is not None]})
    return rows


def _column_name(index: int, count: int) -> str:
    return f", colonne {index + 1}" if count > 1 else ""


def _check_totals(rows, report):
    for i, row in enumerate(rows):
        if not _TOTAL.match(row["clean"]):
            continue
        items = []
        for previous in reversed(rows[:i]):
            if previous["block"] != row["block"] or _TOTAL.match(previous["clean"]):
                break
            items.insert(0, previous)
        for col, total in enumerate(row["values"]):
            column = [r["values"][col] for r in items if len(r["values"]) == len(row["values"])]
            if len(column) < 2 or abs(total) < 1000:
                continue
            # Juste si les dernières lignes, en partie ou en totalité, donnent le total.
            if not any(_close(sum(column[start:]), total) for start in range(len(column) - 1)):
                report(f"« {row['label']} » affiche {fmt(total)}, mais les lignes au-dessus font "
                       f"{fmt(sum(column))}{_column_name(col, len(row['values']))}.", row["where"])


def _check_breakdowns(rows, report):
    """« Chiffre d'affaires » ou « Charges d'exploitation » suivi de son détail."""
    stops = ("chiffre", "charges", "total", "excédent", "excedent", "marge", "résultat", "resultat",
             "amortissement", "impôt", "impot", "production")
    for i, row in enumerate(rows):
        if not row["clean"].startswith(("chiffre d'affaires", "charges d'exploitation")):
            continue
        details = []
        for following in rows[i + 1:]:
            if following["clean"].startswith(stops) or len(following["values"]) != len(row["values"]):
                break
            details.append(following)
        if len(details) < 2:
            continue
        for col, total in enumerate(row["values"]):
            added = sum(r["values"][col] for r in details)
            if abs(total) >= 1000 and not _close(added, total):
                report(f"« {row['label']} » affiche {fmt(total)}, mais son détail fait {fmt(added)}"
                       f"{_column_name(col, len(row['values']))}.", row["where"])


def _check_shares(rows, report):
    for total in rows:
        if not (total["clean"].startswith("total") and total["percents"] == [100]):
            continue
        for row in rows:
            if row is total or row["block"] != total["block"] or len(row["values"]) != 1 or len(row["percents"]) != 1:
                continue
            real = row["values"][0] / total["values"][0] * 100
            if abs(real - row["percents"][0]) > 1:
                report(f"« {row['label']} » est indiqué à {number(row['percents'][0])} %, mais {fmt(row['values'][0])} "
                       f"sur {fmt(total['values'][0])} font {number(real)} %.", row["where"])


def _check_percent_rows(rows, report):
    revenue = before_tax = None
    previous = None
    for row in rows:
        label, values = row["clean"], row["values"]
        if label.startswith(("chiffre d'affaires", "total ca")):
            revenue = values
        if label.startswith(("résultat avant impôt", "resultat avant impot", "résultat net avant")):
            before_tax = values
        share = re.search(r"\((\d+(?:[.,]\d+)?)\s*% du ca\)", label)
        other = re.search(r"\((\d+(?:[.,]\d+)?)\s*% (?:du|de la|de l'|des) ?([^)]+)\)", label)
        if other and not share:
            base = next((r["values"] for r in rows if r is not row and r["clean"].startswith(other.group(2))), None)
            rate = parse_number(other.group(1))
            if base and len(base) == len(values):
                for col, value in enumerate(values):
                    expected = base[col] * rate / 100
                    if expected > 0 and not _close(value, expected):
                        report(f"« {row['label']} » vaut {fmt(value)}, alors que {number(rate)} % de "
                               f"{fmt(base[col])} font {fmt(round(expected))}{_column_name(col, len(values))}.", row["where"])
        tax = re.match(r"(?:impôt|impot)[^(]*\((\d+(?:[.,]\d+)?)\s*%\)", label)
        for base, found, name in ((revenue, share, "du chiffre d'affaires"), (before_tax, tax, "du résultat avant impôt")):
            if not (found and base and len(base) == len(values)):
                continue
            rate = parse_number(found.group(1))
            for col, value in enumerate(values):
                expected = base[col] * rate / 100
                if expected > 0 and not _close(value, expected):
                    report(f"« {row['label']} » vaut {fmt(value)}, alors que {number(rate)} % {name} "
                           f"font {fmt(round(expected))}{_column_name(col, len(values))}.", row["where"])
        if label.startswith("arrondi") and previous and abs(previous) >= 1000 and not _close(values[0], previous, .05):
            report(f"Le montant « arrondi » est de {fmt(values[0])}, alors que le calcul donne {fmt(previous)}.", row["where"])
        previous = values[0]


def _evaluate(formula: str) -> float | None:
    parts = re.split(rf"\s*([×x*/])(?=\s*\d)\s*", formula)
    result, operator = None, None
    for part in parts:
        if part in ("×", "x", "*", "/"):
            operator = part
            continue
        m = re.match(rf"\s*({NUMBER})(?:\s*(millions?|M)(?![\w²]))?", part)
        if not m:
            return None
        value = parse_number(m.group(1))
        if value is None or (operator == "/" and value == 0):
            return None
        value *= UNITS.get((m.group(2) or "").lower(), 1)
        result = value if result is None else result / value if operator == "/" else result * value
    return result


def _operations(formula: str) -> int:
    return len(re.findall(r"[×*]|\sx\s|/(?=\s*\d)", formula))


def _check_quantities(lines, report):
    """Tableaux « quantité × prix unitaire = montant »."""
    order = None
    for where, cells in lines:
        names = [normalize_label(c) for c in cells]
        quantity = next((i for i, n in enumerate(names) if re.match(r"(quantit|qté|qte|nombre)", n)), None)
        price = next((i for i, n in enumerate(names) if re.search(r"prix unit|p\.\s?u|coût unit|cout unit", n)), None)
        if quantity is not None and price is not None:
            order = quantity < price
            continue
        values = [v for v in (amount(c) for c in cells[1:]) if v is not None]
        if order is None or len(values) != 3:
            order = None if len(cells) < 2 else order
            continue
        q, unit, total = values if order else (values[1], values[0], values[2])
        if not _close(q * unit, total, .01):
            report(f"« {cells[0]} » : {fmt(q)} × {fmt(unit)} font {fmt(q * unit)}, mais le tableau indique {fmt(total)}.", where)


def _check_results(rows, report):
    """Résultat = chiffre d'affaires − charges, quand rien d'autre n'est déduit entre les deux."""
    revenue = charges = None
    for row in rows:
        label = row["clean"]
        if label.startswith(("chiffre d'affaires", "total ca", "total des ventes")):
            revenue, charges = row["values"], None
        elif label.startswith(("total charges", "total des charges", "charges d'exploitation")):
            charges = row["values"]
        elif label.startswith(("amortissement", "dotation", "achats", "coût", "cout")):
            charges = None
        elif label.startswith(("résultat d'exploitation", "resultat d'exploitation", "résultat brut")):
            if revenue and charges and len(revenue) == len(charges) == len(row["values"]):
                for col, value in enumerate(row["values"]):
                    expected = revenue[col] - charges[col]
                    if not _close(value, expected):
                        report(f"« {row['label']} » vaut {fmt(value)}, alors que ventes moins charges font "
                               f"{fmt(expected)}{_column_name(col, len(row['values']))}.", row["where"])


def _check_margin(rows, report):
    """Marge brute = chiffre d'affaires − achats."""
    revenue = bought = None
    for row in rows:
        label = row["clean"]
        if label.startswith(("chiffre d'affaires", "total ca", "total des ventes")):
            revenue, bought = row["values"], None
        elif label.startswith(("achats", "total des achats", "coût des ventes", "cout des ventes")):
            bought = row["values"]
        elif label.startswith("marge brute") and revenue and bought and len(revenue) == len(bought) == len(row["values"]):
            for col, value in enumerate(row["values"]):
                if value >= 1000 and not _close(value, revenue[col] - bought[col]):
                    report(f"« {row['label']} » vaut {fmt(value)}, alors que ventes moins achats font "
                           f"{fmt(revenue[col] - bought[col])}{_column_name(col, len(row['values']))}.", row["where"])


def _money(value: str, unit: str | None) -> float:
    return parse_number(value) * UNITS.get((unit or "").lower(), 1)


def _check_sentences(lines, rows, revenue, report):
    """Additions écrites, parts du chiffre d'affaires et total annoncé dans le texte."""
    unit = r"(millions?|milliards?|M(?![\w²]))?"
    totals = [r for r in rows if _TOTAL.match(r["clean"])]
    written = [v for r in rows for v in r["values"]]
    for where, cells in lines:
        text = " ".join(cells)
        for m in re.finditer(rf"((?:{NUMBER})(?:\s*\+\s*(?:{NUMBER}))+)\s*=\s*({NUMBER})", text):
            added = sum(parse_number(n) for n in m.group(1).split("+"))
            if not _close(added, parse_number(m.group(2))):
                report(f"L'addition « {m.group(1).strip()} » donne {fmt(added)}, mais le document écrit "
                       f"{fmt(parse_number(m.group(2)))}.", where)
        for m in re.finditer(rf"(\d+(?:,\d+)?)\s*% du (?:chiffre d['’]affaires|CA\b),?\s*soit\s*({NUMBER})\s*{unit}", text, re.I):
            rate, value = parse_number(m.group(1)), _money(m.group(2), m.group(3))
            if revenue and not _close(value, revenue * rate / 100, .01):
                report(f"{m.group(1)} % du chiffre d'affaires font {fmt(round(revenue * rate / 100))}, "
                       f"mais le document écrit {fmt(value)}.", where)
        announced = re.search(rf"(?:coût|cout|investissement|budget) total[^:.\d]{{0,40}}(?::|est de|de)\s*({NUMBER})\s*{unit}\s*(?:de\s+)?f\s?cfa", text, re.I)
        if announced and totals:
            value = _money(announced.group(1), announced.group(2))
            # Signalé seulement si ce montant ne figure nulle part dans les tableaux.
            if not any(_close(value, v) for v in written):
                closest = min((r["values"][0] for r in totals), key=lambda v: abs(v - value))
                report(f"Le texte annonce un total de {fmt(value)}, qui ne figure dans aucun tableau "
                       f"(total le plus proche : {fmt(closest)}).", where)


def _check_formulas(lines, report):
    payback = None
    for where, cells in lines:
        text = "  |  ".join(cells)
        for m in _FORMULA.finditer(text):
            formula = m.group(0).strip()
            expected = _evaluate(formula)
            if expected is None:
                continue
            after = text[m.end():]
            written = re.match(rf"\s*=\s*({NUMBER})(\s*(?:millions?|M)(?![\w²]))?", after)
            if written:  # « a × b = c »
                result = parse_number(written.group(1))
                result *= 1e6 if written.group(2) else 1
                if re.match(r"\s*ans?\b", after[written.end():]):
                    payback = (expected, where)
            elif text[:m.start()].count("(") > text[:m.start()].count(")") and \
                    (_operations(formula) >= 2 or re.search(r"ans?\b", formula)):
                values = [v for v in (amount(c) for c in cells[1:]) if v is not None]
                result = values[0] if values else None  # formule écrite dans le libellé
            else:
                continue
            if result and not _close(expected, result, .01):
                report(f"Le calcul « {formula} » donne {fmt(round(expected, 2))}, mais le document écrit {fmt(result)}.", where)
        if re.search(r"\d{1,3}(?:[ .]\d{3}){2,}\s*M\s*F\s?CFA", text):
            report(f"Unité fausse : « {text.replace('  |  ', ' ')} » ajoute « M » (millions) à un montant déjà écrit en francs.", where)
    if payback:
        text = normalize_label(" ".join(c for _, cells in lines for c in cells))
        claim = re.search(r"(?:inférieur à|inferieur a|moins de)\s*(\d+(?:[.,]\d+)?)\s*ans?\b", text)
        if claim and payback[0] > parse_number(claim.group(1)):
            report(f"Le document annonce un retour sur investissement inférieur à {claim.group(1)} an, "
                   f"mais son propre calcul donne {number(payback[0], 2)} an.", payback[1])


def _check_request(lines, report):
    """« Montant recherché » comparé à la liste d'utilisation des fonds."""
    texts = [(where, " ".join(cells)) for where, cells in lines]
    money = rf"({NUMBER})\s*(millions?|M(?![\w²]))?\s*(?:de\s+)?f\s?cfa"
    for i, (where, text) in enumerate(texts):
        asked = re.search(rf"montant\s+(?:recherché|demandé|sollicité)\s*:\s*{money}", text, re.I)
        if not asked:
            continue
        total, items = parse_number(asked.group(1)) * UNITS.get((asked.group(2) or "").lower(), 1), []
        for _, following in texts[i + 1:i + 15]:
            item = re.match(rf"^[\s\-•·]*[^:]+:\s*{money}", following, re.I)
            if item:
                items.append(parse_number(item.group(1)) * UNITS.get((item.group(2) or "").lower(), 1))
            elif items or not following.strip().endswith(":"):
                break
        if len(items) >= 2 and not _close(sum(items), total):
            report(f"Le montant demandé est de {fmt(total)}, mais la liste d'utilisation des fonds fait {fmt(sum(items))}.", where)


def check_calculations(lines: list[Line], filename: str) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []

    def report(message: str, where: str) -> None:
        if all(message != f["message"] for f in findings):
            findings.append({"message": message, "where": where, "source": filename})

    rows = _rows(lines)
    for check in (_check_totals, _check_breakdowns, _check_shares, _check_percent_rows, _check_results, _check_margin):
        check(rows, report)
    values = {r["field"]: r["value"] for r in extract_values(lines, filename)}
    _check_sentences(lines, rows, values.get("revenue"), report)
    _check_quantities(lines, report)
    _check_formulas(lines, report)
    _check_request(lines, report)
    return findings

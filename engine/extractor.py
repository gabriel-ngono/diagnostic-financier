"""Lecture complète d'un document : toutes les pages, tableaux et phrases."""
from __future__ import annotations
import csv, io, re
from pathlib import Path
from typing import Any
from .normalizer import ALIASES, normalize_label, parse_number

# Une « ligne » = (emplacement, [cellules]). Tous les formats sont ramenés à cela.
Line = tuple[str, list[str]]

UNITS = {"milliard": 1e9, "milliards": 1e9, "md": 1e9, "million": 1e6, "millions": 1e6, "m": 1e6,
         "millier": 1e3, "milliers": 1e3, "k": 1e3}
CURRENCY = r"(?:f\s?cfa|xaf|xof|€|eur|euros?|usd|\$)"
UNIT = r"(?:milliards?|millions?|milliers?|md|m|k)"
NUMBER = r"[-−–]?\s?\d{1,3}(?:[ .\u00a0\u202f]\d{3})+(?:,\d+)?|[-−–]?\d+(?:[.,]\d+)?"
AMOUNT = re.compile(rf"^\(?\s*({NUMBER})\s*\)?\s*({UNIT})?\s*(?:de\s+|d['’])?({CURRENCY})?$", re.I)
# Dans une phrase, un montant n'est retenu que s'il porte une unité ou une devise.
IN_TEXT = re.compile(rf"({NUMBER})\s*(?:({UNIT})(?!\w)\s*(?:de\s+|d['’])?({CURRENCY})?|({CURRENCY}))", re.I)

# Libellés qui ressemblent à une donnée sans en être une.
EXCLUDED = ("avant", "flux", "cash-flow", "cash flow", "prévision", "seuil", "ratio", "taux", "variation",
            "croissance", "rotation", "délai", "plan ", "gestion", "besoin", "objectif", "pour ")
STRICT = {"ca", "fonds propres", "stocks", "cash", "ventes"}
EXTRA_ALIASES = {
    "revenue": ["total des ventes", "ventes totales", "total des produits d'exploitation", "ca annuel", "ca ht", "ca total"],
    "net_income": ["bénéfice net", "benefice net"],
    "operating_income": ["résultat opérationnel", "resultat operationnel"],
    "total_assets": ["total bilan", "total du bilan"],
    "equity": ["fonds propres", "total des capitaux propres"],
    "financial_debt": ["emprunts et dettes financières", "emprunts"],
    "inventory": ["stocks et en-cours"],
    "receivables": ["clients et comptes rattachés"],
    "payables": ["fournisseurs et comptes rattachés"],
    "interest_expense": ["charges financières", "charges financieres"],
}
NARRATIVE_FIELDS = {"revenue", "net_income", "operating_income", "ebitda", "total_assets", "equity", "financial_debt"}


def _aliases(field: str) -> list[str]:
    return ALIASES.get(field, []) + EXTRA_ALIASES.get(field, [])


def amount(cell: str) -> float | None:
    """Valeur d'une cellule qui ne contient qu'un montant (« 477.583.333 », « 270 millions FCFA »)."""
    text = cell.strip().strip("*").strip()
    m = AMOUNT.match(text)
    if not m:
        return None
    value = parse_number(m.group(1))
    if value is None:
        return None
    # « 270.000.000 M FCFA » : le montant est déjà en francs, le « M » est une erreur de rédaction.
    if len(re.findall(r"(?<=\d)[ .\u00a0\u202f](?=\d{3})", m.group(1))) < 2:
        value *= UNITS.get((m.group(2) or "").lower(), 1)
    return -abs(value) if text.startswith("(") and text.endswith(")") else value


def _clean_label(label: str) -> str:
    text = normalize_label(label)
    text = re.sub(r"^[\s·•\-–*#|]+|^\d{1,2}[.)]\s+", "", text)
    return text.strip(" :*")


def match_label(label: str) -> tuple[str, int] | None:
    """Champ désigné par un libellé de tableau, avec un score de fiabilité."""
    full = _clean_label(label)
    if not full or "%" in full:
        return None
    core = re.sub(r"\([^)]*\)", "", full)
    core = " ".join(core.split()).strip(" :")
    # Mots entiers : « taux » ne doit pas écarter « capitaux propres ».
    if any(re.search(rf"(?<!\w){re.escape(word.strip())}(?!\w)", core) for word in EXCLUDED):
        return None
    best = None
    for field in ALIASES:
        for alias in _aliases(field):
            if core in (alias, f"total {alias}", f"total des {alias}", f"total du {alias}"):
                score = 5
            elif alias not in STRICT and len(core.split()) <= 8 and re.match(rf"(?:total )?{re.escape(alias)}(?!\w)", core):
                score = 3
            else:
                continue
            if best is None or score > best[1]:
                best = (field, score)
    return best


def _has_letters(text: str) -> bool:
    return re.search(r"[^\W\d_]", text) is not None


def _pdf_words(data: bytes) -> list[list]:
    """Mots de chaque page : (gauche, haut, droite, bas, mot). Sur le site, c'est le navigateur qui les fournit."""
    import fitz
    return [page.get_text("words") for page in fitz.open(stream=data, filetype="pdf")]


def _pdf_lines(pages: list[list]) -> tuple[list[Line], int, list[int]]:
    lines: list[Line] = []
    empty: list[int] = []
    for page_no, page in enumerate(pages, 1):
        words = sorted(page, key=lambda w: ((w[1] + w[3]) / 2, w[0]))
        if not words:
            empty.append(page_no)
            continue
        rows: list[tuple[float, list]] = []
        for word in words:
            y = (word[1] + word[3]) / 2
            if rows and abs(rows[-1][0] - y) < 4:
                rows[-1][1].append(word)
            else:
                rows.append((y, [word]))
        for _, row in rows:
            row.sort(key=lambda w: w[0])
            cells = [row[0][4]]
            for left, right in zip(row, row[1:]):
                # Un grand blanc horizontal sépare deux colonnes d'un tableau.
                if right[0] - left[2] > max(9, (left[3] - left[1]) * .8):
                    cells.append(right[4])
                else:
                    cells[-1] += " " + right[4]
            lines.append((f"page {page_no}", cells))
    return lines, len(pages), empty


def _docx_lines(data: bytes) -> list[Line]:
    from docx import Document
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    doc = Document(io.BytesIO(data))
    lines: list[Line] = []
    tables = 0
    for child in doc.element.body.iterchildren():
        if child.tag.endswith("}p"):
            text = Paragraph(child, doc).text.strip()
            if text:
                lines.append(("texte", [c for c in text.split("\t") if c.strip()]))
        elif child.tag.endswith("}tbl"):
            tables += 1
            for row in Table(child, doc).rows:
                cells, seen = [], []
                for cell in row.cells:
                    if cell._tc not in seen:  # cellules fusionnées
                        seen.append(cell._tc)
                        cells.append(cell.text.strip())
                if any(cells):
                    lines.append((f"tableau {tables}", cells))
    for section in doc.sections:
        for paragraph in section.header.paragraphs:
            if paragraph.text.strip():
                lines.append(("en-tête", [paragraph.text.strip()]))
    return lines


def _excel_lines(data: bytes) -> list[Line]:
    from openpyxl import load_workbook
    lines: list[Line] = []
    for sheet in load_workbook(io.BytesIO(data), data_only=True).worksheets:
        for index, row in enumerate(sheet.iter_rows(), 1):
            cells = []
            for cell in row:
                value = cell.value
                if value is None or cell.data_type == "e":  # vide, ou erreur du type #DIV/0!
                    continue
                if isinstance(value, (int, float)) and not isinstance(value, bool):
                    cells.append(f"{value:.0f}" if float(value).is_integer() else f"{value:.2f}".replace(".", ","))
                else:
                    cells.append(str(value).strip())
            if cells:
                lines.append((f"feuille {sheet.title}, ligne {index}", cells))
    return lines


def _text_lines(data: bytes, is_csv: bool) -> list[Line]:
    decoded = data.decode("utf-8-sig", errors="replace")
    if is_csv:
        try:
            dialect = csv.Sniffer().sniff(decoded[:4096], delimiters=",;\t")
        except csv.Error:
            dialect = csv.excel
            dialect.delimiter = ";" if ";" in decoded else ","
        return [(f"ligne {i}", [c.strip() for c in row if c.strip()])
                for i, row in enumerate(csv.reader(io.StringIO(decoded), dialect), 1) if any(c.strip() for c in row)]
    lines: list[Line] = []
    for i, raw in enumerate(decoded.splitlines(), 1):
        text = re.sub(r"\*\*|__|`|^\s*#+\s*", "", raw).strip()
        if not text or re.fullmatch(r"[|\s:\-]+", text):
            continue
        cells = [c.strip() for c in re.split(r"\||\t|\s{3,}", text) if c.strip()]
        lines.append((f"ligne {i}", cells or [text]))
    return lines


def _join_wrapped(lines: list[Line]) -> list[Line]:
    """Un libellé de tableau coupé sur deux lignes (« Excédent brut » / « d'exploitation (EBE) »)."""
    out: list[Line] = []
    for where, cells in lines:
        if (out and len(cells) == 1 and len(out[-1][1]) > 1 and out[-1][0] == where
                and len(cells[0]) < 40 and re.match(r"[a-zà-ÿ(]|CA\)", cells[0]) and amount(cells[0]) is None):
            previous = out[-1][1]
            out[-1] = (where, [f"{previous[0]} {cells[0]}"] + previous[1:])
        else:
            out.append((where, cells))
    return out


def _header_scale(cells: list[str]) -> float | None:
    """Unité annoncée par l'en-tête d'un tableau : « Montant (millions FCFA) », « en milliers d'euros »."""
    line = " ".join(cells)
    # « En millions FCFA | 2025 » : l'année de la colonne n'est pas un montant.
    if any(amount(c) is not None and not re.fullmatch(r"\s*20\d\d\s*", c) for c in cells) or match_label(cells[0]):
        return None
    if len(cells) < 2 and not re.search(r"\(\s*(?:montants\s+)?en\s+(?:millions|milliers|k)", line, re.I) \
            and not re.fullmatch(rf"\W*(?:montants?\s+)?(?:exprimés?\s+)?en\s+(?:millions|milliers)(?:\s+(?:de\s+|d['’]))?\s*{CURRENCY}\W*", line, re.I):
        return None
    if re.search(r"\bmillions?\b|\bM\s?(?:FCFA|€)", line):
        return 1e6
    if re.search(r"\bmilliers\b|\bk\s?(?:€|FCFA|EUR)", line, re.I):
        return 1e3
    return None


def _table_candidates(lines: list[Line], filename: str) -> tuple[list[dict], list[dict]]:
    found: list[dict] = []
    amounts: list[dict] = []
    years: list[int] = []
    scale, table = 1.0, None
    for where, cells in lines:
        block = re.sub(r"(?:, )?(?:row |ligne )\d+$", "", where.split(", row")[0])
        if block != table:  # nouvelle page, feuille ou tableau
            table, scale = block, 1.0
        unit = _header_scale(cells)
        if unit:
            scale = unit
        elif len(cells) == 1 and len(cells[0]) > 60:  # un paragraphe termine le tableau
            scale = 1.0
        header = [int(y) for c in cells for y in re.findall(r"^\D{0,12}(20\d\d)\D{0,12}$", c.strip())]
        if len(header) >= 2:
            years = header
            continue
        if unit and len(cells) > 1:  # l'en-tête lui-même ne contient aucune donnée
            continue
        if len(cells) == 1:  # « Libellé : 12 000 » écrit dans le texte
            parts = re.split(r"\s*[:=]\s+|\s{2,}", cells[0], maxsplit=1)
            if len(parts) != 2 or amount(parts[1]) is None:
                parts = re.match(rf"^(.*?[^\d\s.,(-])\s+({NUMBER})\s*{CURRENCY}?$", cells[0], re.I)
                parts = list(parts.groups()) if parts else []
            cells = parts
        if len(cells) < 2 or not _has_letters(cells[0]):
            continue
        label = cells[0]
        # « 367 » sous un en-tête « millions FCFA » vaut 367 000 000 (sauf si la ligne a sa propre unité).
        own_unit = re.search(r"fcfa|€|%|\beur\b", label, re.I)
        values = [v * (1 if own_unit or re.search(r"[a-z€$]", c, re.I) else scale)
                  for c, v in ((c, amount(c)) for c in cells[1:]) if v is not None]
        # Une colonne « Note » (petit numéro) précède parfois les montants.
        if len(values) > 1 and 0 < values[0] < 100 and values[0].is_integer() and abs(values[1]) >= 1000:
            values = values[1:]
        if not values:
            continue
        if any(abs(v) >= 1000 for v in values):
            amounts.append({"label": label, "values": values, "source": filename, "page": where})
        match = match_label(label)
        if not match:
            continue
        field, score = match
        current, previous = values[0], None
        if len(years) == len(values) and len(values) >= 2:
            ordered = [v for _, v in sorted(zip(years, values), reverse=True)]
            current, previous = ordered[0], ordered[1]
        found.append({"field": field, "value": current, "all": values, "score": score + 10,
                      "label": label, "source": filename, "page": where})
        if field == "revenue" and previous is not None:
            found.append({"field": "revenue_previous", "value": previous, "all": [previous], "score": score + 10,
                          "label": label, "source": filename, "page": where})
    return found, amounts


def _narrative_candidates(lines: list[Line], filename: str) -> list[dict]:
    paragraphs: dict[str, list[str]] = {}
    for where, cells in lines:
        if len(cells) == 1:
            paragraphs.setdefault(where, []).append(cells[0])
    found = []
    for where, parts in paragraphs.items():
        text = normalize_label(" ".join(parts))
        for field in NARRATIVE_FIELDS:
            for alias in _aliases(field):
                if alias in STRICT:
                    continue
                for hit in re.finditer(rf"(?<!\w){re.escape(alias)}(?!\w)", text):
                    after = text[hit.end():hit.end() + 70]
                    m = IN_TEXT.search(after)
                    # Rien d'autre qu'une liaison courte entre le libellé et son montant.
                    if not m or re.search(r"[.;!?](?:\s|$)|\d|%|,\s", after[:m.start()]) or m.start() > 40:
                        continue
                    value = parse_number(m.group(1))
                    if value is None:
                        continue
                    value *= UNITS.get((m.group(2) or "").lower(), 1)
                    if abs(value) >= 1000:
                        found.append({"field": field, "value": value, "all": [value], "score": 1,
                                      "label": text[hit.start():hit.end() + m.end()], "source": filename, "page": where})
    return found


def select_values(candidates: list[dict]) -> tuple[list[dict], list[dict]]:
    """Une valeur par donnée (tableau avant texte), et les valeurs qui se contredisent."""
    by_field: dict[str, list[dict]] = {}
    for c in candidates:
        by_field.setdefault(c["field"], []).append(c)
    chosen, conflicts = [], []
    for field, items in by_field.items():
        best = max(items, key=lambda c: c["score"])
        chosen.append(best)
        accepted = [v for c in items if c["score"] >= 10 for v in c["all"]] or [best["value"]]
        others = []
        for c in items:
            rival = c["score"] >= 10 and c["score"] == best["score"] and c["value"] != best["value"]
            unsupported = c["score"] < 10 and not any(abs(c["value"] - v) <= abs(v) * .005 for v in accepted)
            if (rival or unsupported) and c["value"] not in [o["value"] for o in others]:
                others.append(c)
        if others:
            conflicts.append({"field": field, "chosen": best, "others": others})
    return chosen, conflicts


def extract_values(lines: list[Line], filename: str) -> list[dict]:
    """Les données reconnues à partir de lignes déjà lues."""
    found, _ = _table_candidates(lines, filename)
    return select_values(found + _narrative_candidates(lines, filename))[0]


def extract_document(filename: str, data: bytes, pdf_words: list[list] | None = None) -> dict[str, Any]:
    ext = Path(filename).suffix.lower()
    pages, empty = None, []
    if ext == ".pdf":
        lines, pages, empty = _pdf_lines(_pdf_words(data) if pdf_words is None else pdf_words)
    elif ext in {".xlsx", ".xlsm"}:
        lines = _excel_lines(data)
    elif ext == ".docx":
        lines = _docx_lines(data)
    elif ext in {".csv", ".txt", ".md"}:
        lines = _text_lines(data, ext == ".csv")
    else:
        raise ValueError(f"Format non pris en charge : {ext}")
    lines = _join_wrapped(lines)
    found, amounts = _table_candidates(lines, filename)
    found += _narrative_candidates(lines, filename)
    chosen, conflicts = select_values(found)
    return {
        "filename": filename,
        "text": "\n".join("   ".join(cells) for _, cells in lines),
        "extracted_values": chosen, "candidates": found, "conflicts": conflicts, "amounts": amounts,
        "pages": pages, "empty_pages": empty, "line_count": len(lines), "lines": lines,
    }

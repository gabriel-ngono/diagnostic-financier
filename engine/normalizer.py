from __future__ import annotations
import re
from typing import Any

ALIASES = {
    "revenue": ["chiffre d'affaires", "chiffre affaires", "ca", "revenue", "sales"],
    "gross_profit": ["marge brute", "gross profit"],
    "operating_income": ["résultat d'exploitation", "resultat d'exploitation", "operating income"],
    "ebitda": ["ebitda", "ebe", "excédent brut d'exploitation", "excedent brut d'exploitation"],
    "net_income": ["résultat net", "resultat net", "net income"],
    "total_assets": ["total actif", "total de l'actif", "total assets"],
    "equity": ["capitaux propres", "equity"],
    "financial_debt": ["dettes financières", "dettes financieres", "financial debt"],
    "current_assets": ["actif circulant", "current assets"],
    "inventory": ["stocks", "inventory"],
    "current_liabilities": ["dettes à court terme", "dettes a court terme", "passif circulant", "current liabilities"],
    "cash": ["trésorerie", "tresorerie", "disponibilités", "disponibilites", "cash"],
    "receivables": ["créances clients", "creances clients", "trade receivables"],
    "payables": ["dettes fournisseurs", "trade payables"],
    "interest_expense": ["charges d'intérêts", "charges d'interets", "interest expense"],
    "operating_costs": ["charges d'exploitation", "operating costs"],
    "capex": ["investissements", "capex", "acquisitions d'immobilisations"],
}

def normalize_label(label: str) -> str:
    return " ".join(str(label).strip().lower().replace("_", " ").replace("’", "'").split())

def _contains_words(label: str, alias: str) -> bool:
    # Mots entiers uniquement : "ca" ne doit pas reconnaître "capitaux propres".
    return re.search(rf"(?<!\w){re.escape(alias)}(?!\w)", label) is not None

def canonical_field(label: str) -> str | None:
    candidate = normalize_label(label)
    for field, aliases in ALIASES.items():
        if candidate == field.replace("_", " ") or any(_contains_words(candidate, a) for a in aliases):
            return field
    return None

def parse_number(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip().replace("\u202f", "").replace("\xa0", "").replace(" ", "")
    if not s or s in {"-", "—", "n/a", "na", "null"}:
        return None
    negative = s.startswith("(") and s.endswith(")")
    s = s.strip("()").replace("€", "").replace("$", "").replace("£", "").replace("%", "")
    s = s.replace("−", "-").replace("–", "-")
    # « 477.583.333 » : les points séparent les milliers.
    if re.fullmatch(r"-?[1-9]\d{0,2}(\.(\d{3})+)+(,\d+)?", s):
        s = s.replace(".", "")
    # French and English number formats
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "," in s:
        tail = s.rsplit(",", 1)[-1]
        s = s.replace(",", ".") if len(tail) <= 2 else s.replace(",", "")
    try:
        n = float(s)
        return -n if negative else n
    except ValueError:
        return None

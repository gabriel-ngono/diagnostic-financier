import io
import re
import zipfile

from openpyxl import Workbook

from engine.extractor import amount, extract_document, match_label
from engine.normalizer import parse_number


def values(text, name="doc.txt"):
    result = extract_document(name, text.encode("utf-8"))
    return {r["field"]: r["value"] for r in result["extracted_values"]}, result


def test_dots_as_thousands_separators():
    assert parse_number("477.583.333") == 477583333
    assert amount("270 millions FCFA") == 270e6
    assert amount("-2 875 000") == -2875000
    assert amount("(2 875 000)") == -2875000 and amount("2 875 000)") == 2875000
    assert amount("25 %") is None


def test_reads_tables_sentences_and_reports_contradictions():
    text = """Chiffre d'affaires annuel: 501 millions FCFA.
Total CA | 477.583.333
Résultat net | 125.163.333
Cash-flow net (résultat net + amortissement) | 179.163.333
"""
    found, result = values(text)
    assert found == {"revenue": 477583333, "net_income": 125163333}
    assert result["conflicts"][0]["others"][0]["value"] == 501e6


def test_misleading_labels_are_ignored():
    for label in ("Aliments (45% du CA)", "Résultat net avant impôt", "Cash-flow net", "Fonds propres de la coopérative", "Marge d'EBE"):
        assert match_label(label) is None, label


def test_year_columns_give_current_and_previous_revenue():
    found, _ = values("Poste | 2024 | 2025\nChiffre d'affaires | 800 000 | 950 000\n")
    assert found["revenue"] == 950000 and found["revenue_previous"] == 800000


def test_amounts_written_in_a_sentence():
    found, _ = values("La société a réalisé un chiffre d'affaires de 12 millions d'euros.\n")
    assert found["revenue"] == 12e6


def test_unit_written_in_table_header_is_applied():
    for header in ("Année de croisière (millions FCFA) | Cible", "En millions FCFA | 2025", "Rubrique (millions FCFA) | 2025",
                   "En millions de FCFA", "Montants exprimés en millions de FCFA"):
        found, _ = values(f"{header}\nChiffre d'affaires | 407\n")
        assert found == {"revenue": 407e6}, header
    for header in ("En milliers d'euros | 2025 | 2024", "Montants en milliers d'euros"):
        found, _ = values(f"{header}\nChiffre d'affaires | 407 | 380\n")
        assert found["revenue"] == 407e3, header


def test_a_year_or_a_sentence_does_not_change_the_unit():
    for header in ("Rubrique | 2025", "Nous visons des millions de clients", "Résultat net | 3 millions FCFA"):
        found, _ = values(f"{header}\nChiffre d'affaires | 950 000\n")
        assert found["revenue"] == 950000, header


def test_an_amount_already_in_francs_is_not_multiplied_again():
    assert amount("270.000.000 M FCFA") == 270e6
    assert amount("270 M FCFA") == 270e6


def test_the_unit_of_a_table_stops_with_that_table():
    data = workbook({"Prévisions": [["En millions FCFA", "2025"], ["Chiffre d'affaires", 407]],
                     "Bilan": [["Rubrique", "2025"], ["Capitaux propres", 9000]]})
    found = {r["field"]: r["value"] for r in extract_document("plan.xlsx", data)["extracted_values"]}
    assert found["revenue"] == 407e6 and found["equity"] == 9000


def test_an_excel_formula_is_read_by_its_result():
    data = workbook({"Feuille": [["Chiffre d'affaires", "=2000000+3000000"]]}, results=[5000000])
    assert {r["field"]: r["value"] for r in extract_document("plan.xlsx", data)["extracted_values"]} == {"revenue": 5e6}


def workbook(sheets, results=()):
    """Un classeur comme Excel l'enregistre : chaque formule est gardée avec son dernier résultat."""
    book = Workbook()
    book.remove(book.active)
    for title, rows in sheets.items():
        sheet = book.create_sheet(title)
        for row in rows:
            sheet.append(row)
    raw, out, left = io.BytesIO(), io.BytesIO(), list(results)
    book.save(raw)
    with zipfile.ZipFile(raw) as source, zipfile.ZipFile(out, "w") as target:
        for item in source.namelist():
            content = source.read(item)
            if item.startswith("xl/worksheets/"):
                content = re.sub(r"(</f>)<v\s*/>|(</f>)<v></v>", lambda m: f"</f><v>{left.pop(0)}</v>", content.decode()).encode()
            target.writestr(item, content)
    assert not left
    return out.getvalue()

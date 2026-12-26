from engine.extractor import amount, extract_document, match_label
from engine.normalizer import parse_number


def values(text, name="doc.txt"):
    result = extract_document(name, text.encode("utf-8"))
    return {r["field"]: r["value"] for r in result["extracted_values"]}, result


def test_dots_as_thousands_separators():
    assert parse_number("477.583.333") == 477583333
    assert amount("270 millions FCFA") == 270e6
    assert amount("-2 875 000") == -2875000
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
    found, _ = values("Année de croisière (millions FCFA) | Cible\nChiffre d'affaires | 407\n")
    assert found["revenue"] == 407e6

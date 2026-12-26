from engine.checks import check_calculations
from engine.extractor import extract_document


def found(text):
    result = extract_document("doc.txt", text.encode("utf-8"))
    return [f["message"] for f in check_calculations(result["lines"], "doc.txt")]


def test_wrong_breakdown_and_share():
    messages = found("""Rubrique | Année 1 | Année 2
Chiffre d'affaires | 94 500 | 153 000
Tilapia | 49 500 | 100 000
Carpe | 45 000 | 20 000
Charges d'exploitation | 10 000 | 10 000
Source | Montant | %
Fonds propres | 18 500 000 | 10 %
Prêt | 118 400 000 | 64 %
Subvention | 48 100 000 | 16 %
TOTAL | 185 000 000 | 100 %
""")
    assert any("son détail fait 120 000" in m for m in messages)
    assert any("font 26 %" in m for m in messages)
    assert len(messages) == 2


def test_wrong_tax_formula_and_payback():
    messages = found("""Résumé : retour sur investissement inférieur à 1,5 an.
Poste | Montant
Aliments (2 400 kg/j × 2 × 365) | 175.200.000
Résultat avant impôt | 188.383.333
Impôt (30 %) | 63.220.000
Retour sur investissement: 270 M / 179.16 M = 1,50 an
""")
    assert len(messages) == 3


def test_correct_calculations_raise_nothing():
    assert found("""Poste | Montant
Chambres froides 2 x 100 m² | 10.777.500
Œufs (19 000/30 × 1700 × 365) | 392.983.333
Viande (20 000 × 1,8 × 2350) | 84.600.000
Total CA | 477.583.333
Aliments (stock 3 mois): 216 000 kg × 200 FCFA/kg = 43.200.000 FCFA
""") == []


def test_mixed_thousands_separators():
    from engine.normalizer import parse_number
    assert parse_number("6.000 000") == 6000000


def test_a_year_in_a_table_header_is_not_added_to_the_total():
    lines = [("tableau 1", c) for c in (["Passif", "2025"], ["Capitaux propres", "10 000 000"], ["Emprunts", "8 000 000"],
                                        ["Total passif", "20 000 000"])]
    assert [f["message"] for f in check_calculations(lines, "bilan.docx")] == \
        ["« Total passif » affiche 20 000 000, mais les lignes au-dessus font 18 000 000."]

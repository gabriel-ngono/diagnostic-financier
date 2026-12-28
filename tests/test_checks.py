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


CORRECT = """Rubrique | Montant
Chiffre d'affaires | 10 000 000
Achats | 6 000 000
Marge brute | 4 000 000
Matériel | 5 000 000
Amortissement (20 % du matériel) | 1 000 000
Résultat avant impôt | 3 000 000
Impôt (30 %) | 900 000
"""


def test_a_correct_margin_share_and_tax_raise_nothing():
    assert found(CORRECT) == []


def test_each_wrong_line_of_the_same_table_is_reported_alone():
    for right, wrong, word in (("Marge brute | 4 000 000", "Marge brute | 4 500 000", "ventes moins achats font 4 000 000"),
                               ("matériel) | 1 000 000", "matériel) | 2 000 000", "font 1 000 000"),
                               ("Impôt (30 %) | 900 000", "Impôt (30 %) | 600 000", "font 900 000")):
        messages = found(CORRECT.replace(right, wrong))
        assert len(messages) == 1 and word in messages[0], messages


def test_a_total_equal_to_its_last_line_only_is_wrong():
    messages = found("Poste | Montant\nLoyer | 2 000 000\nSalaires | 5 000 000\nTotal des charges | 5 000 000\n")
    assert len(messages) == 1 and "font 7 000 000" in messages[0]


def test_a_share_may_be_rounded_by_one_point_but_not_more():
    table = "Source | Montant | %\nFonds propres | 74 000 | 74 %\nPrêt | 26 000 | {} %\nTOTAL | 100 000 | 100 %\n"
    assert found(table.format(25)) == []
    assert len(found(table.format(24))) == 1


def test_a_subtitle_inside_a_price_table_does_not_stop_the_check():
    messages = found("Article | Quantité | Prix unitaire | Total\nTables | 4 | 50 000 | 200 000\nTerrasse | -\n"
                     "Chaises | 10 | 15 000 | 250 000\n")
    assert messages == ["« Chaises » : 10 × 15 000 font 150 000, mais le tableau indique 250 000."]


def test_an_announced_total_is_compared_with_the_closest_one():
    table = """Poste | Montant
Terrain | 40 000 000
Bâtiment | 60 000 000
Total investissement | 100 000 000
Poste | Montant
Loyer | 1 000 000
Salaires | 2 000 000
Total des charges | 3 000 000
"""
    assert found(table + "Le coût total du projet est de 100 millions de FCFA.") == []
    messages = found(table + "Le coût total du projet est de 120 millions de FCFA.")
    assert len(messages) == 1
    assert "120 000 000" in messages[0] and "le plus proche : 100 000 000" in messages[0]

"""Deuxième série : 10 documents fictifs écrits pour mettre l'application en difficulté.

    python tests/corpus/build_corpus2.py

Les attendus (attendus2.json) sont écrits à la main, avant tout essai.
"""
import json
from pathlib import Path

import openpyxl

from build_corpus import excel, pdf, word  # la première série se régénère au passage

HERE = Path(__file__).parent
EXPECTED = {}


def expect(name, values, errors, also_read=None):
    EXPECTED[name] = {"values": values, "errors": errors} | ({"also_read": also_read} if also_read else {})


def text(name, content):
    (HERE / name).write_text(content, encoding="utf-8")


# 11. Savonnerie (Word) : « Montant total » faux, unité « F CFA » dans les cellules.
word("11_savonnerie.docx", [
    "Unité de fabrication de savon à Bafoussam",
    [["Désignation", "Coût"], ["Cuves", "1 200 000 F CFA"], ["Moules", "300 000 F CFA"], ["Local", "900 000 F CFA"],
     ["Montant total", "2 700 000 F CFA"]],
    "Le chiffre d'affaires prévu est de 9 600 000 F CFA par an.",
])
expect("11_savonnerie.docx", {"revenue": 9.6e6}, ["Montant total"])

# 12. Poulailler (PDF) : en-têtes abrégés « Qté » et « P.U. », une ligne fausse, total cohérent avec l'erreur.
pdf("12_poulailler.pdf", [
    "Budget du poulailler",
    [["Désignation", "Qté", "P.U.", "Total"], ["Poussins", "500", "600", "300 000"], ["Aliment (sacs)", "40", "18 000", "720 000"],
     ["Abreuvoirs", "20", "2 500", "80 000"], ["Total", "", "", "1 100 000"]],
])
expect("12_poulailler.pdf", {}, ["Abreuvoirs"])

# 13. Couture (Markdown) : total des produits faux.
text("13_couture.md", """# Atelier de couture

| Produit | Montant (FCFA) |
|---|---|
| Robes | 3 000 000 |
| Uniformes | 4 500 000 |
| Retouches | 500 000 |
| **Total des ventes** | **9 000 000** |

| Rubrique | Montant (FCFA) |
|---|---|
| Résultat net | 1 200 000 |
""")
expect("13_couture.md", {"revenue": 9e6, "net_income": 1.2e6}, ["Total des ventes"])

# 14. Informatique (Excel, deux feuilles), aucune erreur ; années dans le désordre.
book = openpyxl.Workbook()
first = book.active
first.title = "Résultat"
for row in [["Poste", "2024", "2025"], ["Chiffre d'affaires", 18000000, 24000000], ["Charges d'exploitation", 12000000, 15000000],
            ["Résultat d'exploitation", 6000000, 9000000]]:
    first.append(row)
second = book.create_sheet("Matériel")
for row in [["Article", "Quantité", "Prix unitaire", "Montant"], ["Ordinateurs", 5, 300000, 1500000],
            ["Imprimantes", 2, 150000, 300000], ["Total", None, None, 1800000]]:
    second.append(row)
book.save(HERE / "14_informatique_sans_erreur.xlsx")
expect("14_informatique_sans_erreur.xlsx",
       {"revenue": 24e6, "revenue_previous": 18e6, "operating_income": 9e6}, [], {"operating_costs": 15e6})

# 15. Maraîchage (CSV à virgules) : marge brute fausse.
text("15_maraichage.csv", "Poste,Montant\nChiffre d'affaires,6000000\nAchats,2500000\nMarge brute,4000000\n")
expect("15_maraichage.csv", {"revenue": 6e6, "gross_profit": 4e6}, ["Marge brute"])

# 16. Hôtel (texte) : pourcentage et addition écrits dans des phrases.
text("16_hotel.txt",
     "Le chiffre d'affaires annuel est de 80 millions FCFA.\n"
     "Les salaires représentent 25 % du chiffre d'affaires, soit 30 millions FCFA.\n"
     "Investissement : 45 000 000 + 12 000 000 + 8 000 000 = 75 000 000 FCFA\n")
expect("16_hotel.txt", {"revenue": 80e6}, ["25 %", "45 000 000"])

# 17. Quincaillerie (Word) : bilan, total passif faux, capitaux et dettes à lire.
word("17_quincaillerie.docx", [
    "Bilan au 31 décembre",
    [["Actif", "2025"], ["Immobilisations", "12 000 000"], ["Stocks", "9 000 000"], ["Créances clients", "3 000 000"],
     ["Disponibilités", "1 000 000"], ["Total actif", "25 000 000"]],
    [["Passif", "2025"], ["Capitaux propres", "10 000 000"], ["Emprunts", "8 000 000"], ["Dettes fournisseurs", "7 000 000"],
     ["Total passif", "27 000 000"]],
])
expect("17_quincaillerie.docx", {"total_assets": 25e6, "equity": 10e6, "financial_debt": 8e6, "inventory": 9e6,
                                 "receivables": 3e6, "cash": 1e6, "payables": 7e6}, ["Total passif"])

# 18. Boisson (PDF) : sans erreur, avec des nombres qui ne sont pas des montants.
pdf("18_jus_sans_erreur.pdf", [
    "Production de jus de gingembre, lancement 2027",
    "Nous comptons produire 1 500 bouteilles par mois dans un local de 40 m2.",
    [["Poste", "Montant (FCFA)"], ["Presse", "450 000"], ["Réfrigérateur", "350 000"], ["Bouteilles", "200 000"],
     ["Total", "1 000 000"]],
    [["Source", "Montant (FCFA)", "Part"], ["Épargne", "400 000", "40 %"], ["Tontine", "600 000", "60 %"],
     ["Total", "1 000 000", "100 %"]],
])
expect("18_jus_sans_erreur.pdf", {}, [])

# 19. Imprimerie (Excel) : amortissement et impôt faux, résultat net à lire.
excel("19_imprimerie.xlsx", [
    ["Rubrique", "Montant"], ["Chiffre d'affaires", 30000000], ["Matériel", 20000000],
    ["Amortissement (20 % du matériel)", 2000000], ["Résultat avant impôt", 6000000], ["Impôt (30 %)", 1500000],
    ["Résultat net", 4500000],
])
expect("19_imprimerie.xlsx", {"revenue": 30e6, "net_income": 4.5e6}, ["Amortissement", "30 %"])

# 20. Taxi-motos (Word) : montant annoncé en tête différent du total du tableau, et retour sur investissement faux.
word("20_motos.docx", [
    "Coût total du projet : 6 500 000 FCFA.",
    [["Élément", "Montant (FCFA)"], ["Motos", "5 000 000"], ["Casques", "200 000"], ["Permis", "300 000"],
     ["TOTAL", "5 500 000"]],
    "Bénéfice net annuel prévu : 2 000 000 FCFA.",
    "Retour sur investissement : 5 500 000 / 2 000 000 = 2 ans",
])
expect("20_motos.docx", {"net_income": 2e6}, ["6 500 000", "5 500 000 / 2 000 000"])

(HERE / "attendus2.json").write_text(json.dumps(EXPECTED, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(EXPECTED), "documents,", sum(len(v["errors"]) for v in EXPECTED.values()), "erreurs placées")

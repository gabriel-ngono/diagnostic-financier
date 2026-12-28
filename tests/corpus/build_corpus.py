"""Huit documents fictifs, de formes différentes, avec des erreurs placées exprès.

    python tests/corpus/build_corpus.py

Les valeurs attendues sont dans attendus.json : elles sont écrites à la main, avant tout essai.
"""
import json
from pathlib import Path

import fitz
import openpyxl
from docx import Document

HERE = Path(__file__).parent
EXPECTED = {}


def expect(name, values, errors, also_read=None):
    """values : données à lire ; errors : un extrait du message attendu pour chaque erreur placée."""
    EXPECTED[name] = {"values": values, "errors": errors} | ({"also_read": also_read} if also_read else {})


def word(name, blocks):
    doc = Document()
    for block in blocks:
        if isinstance(block, str):
            doc.add_paragraph(block)
        else:
            table = doc.add_table(rows=len(block), cols=len(block[0]))
            for r, row in enumerate(block):
                for c, value in enumerate(row):
                    table.cell(r, c).text = value
    doc.save(HERE / name)


def pdf(name, blocks, columns=(50, 270, 370, 470)):
    doc = fitz.open()
    page, y = doc.new_page(), 60
    for block in blocks:
        for row in ([[block]] if isinstance(block, str) else block):
            for x, cell in zip(columns, row):
                page.insert_text((x, y), cell, fontsize=10)
            y += 18
        y += 16
        if y > 750:
            page, y = doc.new_page(), 60
    doc.save(HERE / name)


def excel(name, rows):
    book = openpyxl.Workbook()
    for row in rows:
        book.active.append(row)
    book.save(HERE / name)


# 1. Boulangerie : total des charges faux.
word("1_boulangerie.docx", [
    "Projet de boulangerie à Douala", "Compte de résultat prévisionnel",
    [["Produit", "Montant (FCFA)"], ["Pain", "18 000 000"], ["Pâtisserie", "7 500 000"], ["Boissons", "2 500 000"],
     ["Total des ventes", "28 000 000"]],
    [["Charge", "Montant (FCFA)"], ["Farine", "9 000 000"], ["Salaires", "6 000 000"], ["Électricité", "2 000 000"],
     ["Total des charges", "19 000 000"]],
    [["Rubrique", "Montant (FCFA)"], ["Résultat net", "8 000 000"]],
])
expect("1_boulangerie.docx", {"revenue": 28e6, "net_income": 8e6}, ["Total des charges"])

# 2. Salon de coiffure, Excel sur deux années : total année 2 et impôt année 1 faux.
excel("2_salon.xlsx", [
    ["Poste", "Année 1", "Année 2"],
    ["Coiffure", 6000000, 8000000], ["Produits", 1500000, 2000000], ["Total CA", 7500000, 10000000],
    ["Loyer", 1200000, 1200000], ["Salaires", 2400000, 3000000], ["Total charges", 3600000, 4500000],
    ["Résultat avant impôt", 3900000, 5500000], ["Impôt (33 %)", 1500000, 1815000],
])
expect("2_salon.xlsx", {"revenue": 7.5e6}, ["Total charges", "33 %"])

# 3. Transport, PDF : total d'investissement, part en % et montant demandé faux.
pdf("3_transport.pdf", [
    "Projet de transport de marchandises",
    [["Investissement", "Montant (FCFA)"], ["Camion", "35 000 000"], ["Remorque", "12 000 000"], ["Assurance", "3 000 000"],
     ["TOTAL", "52 000 000"]],
    [["Source", "Montant (FCFA)", "Part"], ["Apport", "10 000 000", "20 %"], ["Banque", "40 000 000", "70 %"],
     ["TOTAL", "50 000 000", "100 %"]],
    "Montant demandé : 40 000 000 FCFA",
    "Utilisation :",
    "- Camion : 35 000 000 FCFA",
    "- Remorque : 12 000 000 FCFA",
])
expect("3_transport.pdf", {}, ["TOTAL", "Banque", "montant demandé"])

# 4. Élevage, CSV : une soustraction fausse.
(HERE / "4_elevage.csv").write_text(
    "Poste;Montant\nChiffre d'affaires;24000000\nCharges d'exploitation;15000000\n"
    "Résultat d'exploitation;11000000\n", encoding="utf-8")
expect("4_elevage.csv", {"revenue": 24e6, "operating_income": 11e6}, ["Résultat d'exploitation"], {"operating_costs": 15e6})

# 5. Atelier textile en milliers d'euros, avec sous-totaux, sans aucune erreur.
word("5_textile_sans_erreur.docx", [
    "Atelier textile (montants en milliers d'euros)",
    [["Rubrique", "2025 (k€)", "2024 (k€)"], ["Vêtements", "420", "380"], ["Retouches", "80", "70"],
     ["Total des ventes", "500", "450"], ["Tissus", "150", "140"], ["Fournitures", "30", "25"],
     ["Sous-total achats", "180", "165"], ["Salaires", "200", "190"], ["Loyer", "40", "40"],
     ["Total des charges", "420", "395"], ["Résultat net", "60", "41"]],
])
expect("5_textile_sans_erreur.docx", {"revenue": 500e3, "revenue_previous": 450e3, "net_income": 60e3}, [])

# 6. Cybercafé, texte seul : multiplication fausse.
(HERE / "6_cybercafe.txt").write_text(
    "Nous prévoyons un chiffre d'affaires de 12 millions FCFA la première année.\n"
    "Abonnements : 50 clients × 10 000 FCFA × 12 = 8 000 000 FCFA\n"
    "Le résultat net attendu est de 3 millions FCFA.\n", encoding="utf-8")
expect("6_cybercafe.txt", {"revenue": 12e6, "net_income": 3e6}, ["50 clients"])

# 7. Restaurant, PDF quantité × prix unitaire : une ligne fausse.
pdf("7_restaurant.pdf", [
    "Équipement du restaurant",
    [["Article", "Quantité", "Prix unitaire", "Montant (FCFA)"], ["Tables", "10", "45 000", "450 000"],
     ["Chaises", "40", "12 000", "480 000"], ["Réfrigérateurs", "2", "350 000", "900 000"],
     ["Total", "", "", "1 830 000"]],
])
expect("7_restaurant.pdf", {}, ["Réfrigérateurs"])

# 8. Bilan d'une PME, Excel : total actif faux.
excel("8_bilan.xlsx", [
    ["Actif", "Montant"], ["Immobilisations", 40000000], ["Stocks", 8000000], ["Créances clients", 6000000],
    ["Trésorerie", 4000000], ["Total actif", 60000000],
    ["Passif", "Montant"], ["Capitaux propres", 25000000], ["Dettes financières", 20000000],
    ["Dettes fournisseurs", 13000000], ["Total passif", 58000000],
])
expect("8_bilan.xlsx", {"total_assets": 60e6, "equity": 25e6, "financial_debt": 20e6, "inventory": 8e6,
                        "receivables": 6e6, "cash": 4e6, "payables": 13e6}, ["Total actif"])

(HERE / "attendus.json").write_text(json.dumps(EXPECTED, ensure_ascii=False, indent=2), encoding="utf-8")
print(len(EXPECTED), "documents,", sum(len(v["errors"]) for v in EXPECTED.values()), "erreurs placées")

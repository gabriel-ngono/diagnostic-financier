"""Fabrique ce que le site affiche à partir du moteur lui-même : exemples d'erreurs, formulaire, document d'essai.

Usage : python web/generer.py   (tests/test_site.py vérifie que ces fichiers sont à jour)
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SITE = ROOT / "web" / "site"

from engine import service  # noqa: E402

# (titre de l'onglet, document fictif du corpus, début du message attendu)
EXAMPLES = [
    ("Un total qui ne tombe pas juste", "1_boulangerie.docx", "« Total des charges »"),
    ("Une multiplication fausse", "7_restaurant.pdf", "« Réfrigérateurs »"),
    ("Une part en % qui ne colle pas", "3_transport.pdf", "« Banque »"),
    ("Un résultat différent des ventes moins les charges", "4_elevage.csv", "« Résultat d'exploitation »"),
    ("Un impôt mal calculé", "19_imprimerie.xlsx", "« Impôt"),
    ("Un calcul faux dans une phrase", "6_cybercafe.txt", "Le calcul"),
]


def examples() -> list[dict]:
    out = []
    for title, name, start in EXAMPLES:
        read = service.read_document(name, (ROOT / "tests" / "corpus" / name).read_bytes())
        finding = next(f for f in read["findings"] if f["message"].startswith(start))
        out.append({"title": title, "message": finding["message"], "where": finding["where"], "excerpt": finding["excerpt"]})
    return out


def as_json(data) -> str:
    return json.dumps(data, ensure_ascii=False, indent=1) + "\n"


# Entreprise inventée. Trois erreurs volontaires : total des investissements, part de la banque, résultat d'exploitation.
SAMPLE = [
    ("titre", "Boulangerie du Carrefour"),
    ("texte", "Plan de financement et prévisions. Document d'exemple : l'entreprise et les chiffres sont inventés."),
    ("sous-titre", "1. Investissements"),
    ("table", [["Poste", "Montant (FCFA)"], ["Four à pain", "9 500 000"], ["Pétrin et façonneuse", "3 200 000"],
               ["Vitrine réfrigérée", "1 800 000"], ["Travaux du local", "2 500 000"], ["Total des investissements", "18 000 000"]]),
    ("sous-titre", "2. Financement"),
    ("table", [["Source", "Montant (FCFA)", "Part"], ["Apport personnel", "6 000 000", "30 %"], ["Prêt bancaire", "14 000 000", "60 %"],
               ["Total", "20 000 000", "100 %"]]),
    ("page", None),
    ("sous-titre", "3. Compte de résultat prévu"),
    ("table", [["Poste", "2026", "2027"], ["Chiffre d'affaires", "38 000 000", "45 000 000"],
               ["Charges d'exploitation", "33 500 000", "38 200 000"], ["Résultat d'exploitation", "4 500 000", "7 800 000"],
               ["Charges d'intérêts", "1 400 000", "1 100 000"], ["Résultat net", "2 100 000", "3 900 000"]]),
    ("sous-titre", "4. Bilan prévu à la fin de 2027"),
    ("table", [["Rubrique", "Montant (FCFA)"], ["Total actif", "26 000 000"], ["Actif circulant", "5 000 000"], ["Stocks", "2 600 000"],
               ["Trésorerie", "600 000"], ["Capitaux propres", "9 900 000"], ["Dettes financières", "10 800 000"],
               ["Dettes à court terme", "5 300 000"]]),
]


def sample_pdf() -> bytes:
    import pymupdf
    doc = pymupdf.open()
    page, y = doc.new_page(), 70
    green, ink, grey = (.05, .3, .22), (.1, .14, .12), (.35, .42, .39)
    for kind, content in SAMPLE:
        if kind == "page":
            page, y = doc.new_page(), 70
        elif kind == "titre":
            page.insert_text((60, y), content, fontsize=24, fontname="hebo", color=green)
            y += 26
        elif kind == "texte":
            page.insert_text((60, y), content, fontsize=10, fontname="helv", color=grey)
            y += 34
        elif kind == "sous-titre":
            page.insert_text((60, y), content, fontsize=14, fontname="hebo", color=green)
            y += 26
        else:
            columns = [60] + [330 + i * 110 for i in range(len(content[0]) - 1)]
            for n, row in enumerate(content):
                strong = n == 0 or row[0].startswith("Total")
                for x, cell in zip(columns, row):
                    page.insert_text((x, y), cell, fontsize=11, fontname="hebo" if strong else "helv", color=grey if n == 0 else ink)
                page.draw_line((60, y + 7), (535, y + 7), color=(.8, .86, .83), width=.6)
                y += 23
            y += 20
    doc.set_metadata({"title": "Boulangerie du Carrefour (exemple)"})
    return doc.tobytes(garbage=4, deflate=True, no_new_id=True)


if __name__ == "__main__":
    (SITE / "src" / "exemples.json").write_text(as_json(examples()), encoding="utf-8", newline="\n")
    (SITE / "src" / "catalogue.json").write_text(as_json(service.catalogue()), encoding="utf-8", newline="\n")
    (SITE / "public" / "exemple.pdf").write_bytes(sample_pdf())
    print("exemples.json, catalogue.json et exemple.pdf à jour")

import json

import pytest

from engine import service
from engine.calculations import calculate_indicators
from engine.extractor import _pdf_words, extract_document
from engine.labels import FIELD_LABELS
from tests.corpus.mesurer import HERE, load

NAMES = sorted({**load("attendus.json"), **load("attendus2.json")})
BALANCE = {"revenue": "1 000 000", "net_income": "-50 000", "current_assets": "300 000", "current_liabilities": "400 000",
           "cash": "20 000", "equity": "100 000", "total_assets": "900 000", "financial_debt": "500 000"}


@pytest.mark.parametrize("name", NAMES)
def test_the_site_gives_the_same_result_as_the_engine(name):
    data = (HERE / name).read_bytes()
    raw = extract_document(name, data)
    read = service.read_document(name, data, _pdf_words(data) if name.endswith(".pdf") else None)
    json.dumps(read)  # tout doit pouvoir passer du moteur à la page
    together = service.compare_documents([read])
    assert [f["message"] for f in together["findings"][:len(read["findings"])]] == [f["message"] for f in read["findings"]]
    assert len(together["findings"]) == len(read["findings"]) + len(raw["conflicts"])
    assert {f["field"] for f in together["figures"]} == {r["field"] for r in raw["extracted_values"] if r["field"] in FIELD_LABELS}


def test_a_total_is_shown_inside_its_table():
    read = service.read_document("1_boulangerie.docx", (HERE / "1_boulangerie.docx").read_bytes())
    excerpt = read["findings"][0]["excerpt"]
    assert excerpt[-1]["wrong"] and "19 000 000" in " ".join(excerpt[-1]["cells"])
    assert len(excerpt) > 1 and not any(row["wrong"] for row in excerpt[:-1])


def test_every_field_is_in_the_form_exactly_once():
    fields = [f["key"] for g in service.catalogue()["groups"] for f in g["fields"]]
    assert sorted(fields) == sorted(FIELD_LABELS)


def test_diagnosis_matches_the_engine_and_hides_raw_amounts():
    result = service.diagnose(["bilan-client.pdf"], BALANCE, [])
    values, unreadable = service.parse_values(BALANCE)
    assert unreadable == []
    assert {i["id"]: i["value"] for i in result["indicators"]} == \
        {i["metric_id"]: i["value"] for i in calculate_indicators(values) if i["value"] is not None}
    limits = {i["id"]: i["limit"] for i in result["indicators"] if i["limit"]}
    assert limits == {"CURRENT_RATIO": {"side": "<", "value": 1.0}, "CASH_RATIO": {"side": "<", "value": .2},
                      "EQUITY_RATIO": {"side": "<", "value": 10.0}, "GEARING": {"side": ">", "value": 2.0}}
    assert any("négatif" in a["title"].lower() for a in result["alerts"])
    shared = json.dumps(result["shared"], ensure_ascii=False)
    assert "bilan-client" not in shared and "900000" not in shared and "inputs" not in shared


def test_an_unreadable_amount_is_reported_and_zero_is_kept():
    values, unreadable = service.parse_values({"cash": "0", "equity": "beaucoup", "revenue": "  "})
    assert values["cash"] == 0 and values["equity"] is None and unreadable == ["equity"]


def test_word_report_opens_and_lists_the_corrections():
    import io
    from docx import Document
    finding = {"message": "« Total » affiche 3, mais les lignes font 2.", "where": "page 1", "source": "plan.pdf"}
    doc = Document(io.BytesIO(service.word_report(["plan.pdf"], BALANCE, [finding])))
    body = "\n".join(p.text for p in doc.paragraphs)
    assert "« Total » affiche 3" in body and "1 erreur ou incohérence de calcul repérée" in body and "(s)" not in body


def test_impossible_figures_give_a_warning_and_missing_ones_do_not():
    assert service.diagnose([], BALANCE, [])["warnings"] == []
    assert service.diagnose([], {**BALANCE, "equity": "900 000"}, [])["warnings"] == []  # aucune dette : égal, donc possible
    warnings = service.diagnose([], {**BALANCE, "equity": "950 000"}, [])["warnings"]
    assert len(warnings) == 1 and warnings[0].startswith("Capitaux propres supérieurs au total actif")
    alone = service.diagnose([], {"equity": "950 000"}, [])
    assert alone["warnings"] == [] and alone["missing"]

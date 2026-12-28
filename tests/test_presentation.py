import io
import json

import pytest

from engine.calculations import calculate_indicators
from engine.presentation import indicator_value, meaning, summary, word_report
from engine.reporting import to_json


def indicator(metric, value):
    found = next(x for x in calculate_indicators({}) if x["metric_id"] == metric)
    return {**found, "value": value}


@pytest.mark.parametrize("unit, value, shown", [
    ("%", 12.34, "12,3 %"), ("x", 1.5, "1,50 fois"), ("FCFA", 1234567, "1 234 567"),
    ("FCFA", 0.5, "0,50"), ("FCFA", 999.5, "999,50"), ("FCFA", 1000.4, "1 000"),
])
def test_a_value_is_written_with_its_unit(unit, value, shown):
    assert indicator_value({"value": value, "unit": unit}) == shown


@pytest.mark.parametrize("metric, value, key", [
    ("CURRENT_RATIO", .94, "below_1"), ("CURRENT_RATIO", .95, "around_1"), ("CURRENT_RATIO", 1.05, "around_1"), ("CURRENT_RATIO", 1.06, "above_1"),
    ("QUICK_RATIO", .99, "low"), ("QUICK_RATIO", 1, "high"), ("CASH_RATIO", .19, "low"), ("CASH_RATIO", .2, "high"),
    ("EQUITY_RATIO", 9.9, "low"), ("EQUITY_RATIO", 10, "high"), ("GEARING", 2, "low"), ("GEARING", 2.1, "high"),
])
def test_the_sentence_matches_the_value(metric, value, key):
    item = indicator(metric, value)
    assert item["interpretation"][key]
    assert meaning(item) == item["interpretation"][key]


def test_a_gain_a_loss_and_zero_have_their_own_sentence():
    texts = {"positive": "gain", "negative": "perte", "zero": "ni l'un ni l'autre"}
    for value, sentence in ((1, "gain"), (-1, "perte"), (0, "ni l'un ni l'autre")):
        assert meaning({"value": value, "metric_id": "X", "interpretation": texts}) == sentence
    assert meaning({"value": 1, "metric_id": "X", "interpretation": {"positive": "gain"}}) == "gain"


def test_without_a_sentence_the_first_caution_is_shown():
    assert meaning({"value": 1, "metric_id": "X", "cautions": ["À vérifier.", "Autre."]}) == "À vérifier."
    assert meaning({"value": 1, "metric_id": "X"}) == ""


def test_the_summary_says_when_nothing_could_be_computed():
    empty = {"indicators": [indicator("CURRENT_RATIO", None)], "failures": []}
    assert summary(empty).startswith("Le document ne contient pas assez de données")
    one = {"indicators": [indicator("CURRENT_RATIO", 2), indicator("GEARING", None)], "failures": [{"rule_id": "DATA-GAP"}]}
    assert summary(one) == "1 indicateur calculé sur 2, aucune alerte sur ce qui a pu être vérifié."


def test_the_word_report_puts_the_value_in_bold_and_not_the_explanation():
    from docx import Document
    item = indicator("CURRENT_RATIO", 2)
    report = {"documents": [], "indicators": [item], "failures": [], "data": {}, "action_plan": [], "limitations": []}
    runs = [[(r.text, bool(r.bold)) for r in p.runs] for p in Document(io.BytesIO(word_report(report))).paragraphs]
    assert [(f"{item['name']} : 2,00 fois. ", True), (item["interpretation"]["above_1"], False)] in runs


def test_the_json_report_keeps_its_accents():
    assert json.loads(to_json({"libellé": "Trésorerie"})) == {"libellé": "Trésorerie"}
    assert "Trésorerie" in to_json({"libellé": "Trésorerie"})

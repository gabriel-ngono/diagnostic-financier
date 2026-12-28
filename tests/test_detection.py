from engine.knowledge import load_knowledge_base
from engine.scoring import severity
from engine.detection import detect_failures, score_risk
from engine.calculations import calculate_indicators


def test_negative_net_margin_detected_from_knowledge_base():
    values = {"revenue": 100, "net_income": -4}
    indicators = calculate_indicators(values)
    failures = detect_failures(values, indicators)
    assert any(x["rule_id"] == "DET-PROFIT-001" for x in failures)


def test_rule_does_not_trigger_when_required_metric_is_missing():
    values = {"revenue": 100}
    indicators = calculate_indicators(values)
    failures = detect_failures(values, indicators)
    assert not any(x["rule_id"] == "DET-PROFIT-001" for x in failures)


def test_the_four_levels_start_at_20_40_60_and_80():
    assert [severity(n) for n in (0, 19, 20, 39, 40, 59, 60, 79, 80, 100)] == [
        "FAIBLE", "FAIBLE", "MODÉRÉE", "MODÉRÉE", "SIGNIFICATIVE", "SIGNIFICATIVE", "ÉLEVÉE", "ÉLEVÉE", "CRITIQUE", "CRITIQUE"]


def test_risk_score_follows_its_weights():
    # 35 % impact, 25 % probabilité, 25 % urgence, 15 % étendue
    assert score_risk(100, 0, 0, 0) == 35
    assert score_risk(0, 100, 0, 0) == 25
    assert score_risk(0, 0, 100, 0) == 25
    assert score_risk(0, 0, 0, 100) == 15
    assert score_risk(100, 100, 100, 100) == 100
    assert score_risk(500, -3, 0, 0) == 35  # hors limites : ramené entre 0 et 100


def test_alerts_come_most_serious_first_with_the_weight_of_their_rule():
    values = {"revenue": 100, "net_income": -4, "current_assets": 50, "current_liabilities": 100, "equity": 5, "total_assets": 100}
    failures = detect_failures(values, calculate_indicators(values))
    scores = [f["criticality_score"] for f in failures]
    assert scores == sorted(scores, reverse=True) and scores[0] > scores[-1]
    declared = {r["id"]: r["severity"] for r in load_knowledge_base()["rules"]["rules"]}
    expected = {"high": score_risk(85, 60, 80, 60), "medium": score_risk(70, 60, 60, 60), "information": score_risk(15, 60, 20, 60)}
    checked = [f for f in failures if f["rule_id"] in declared]
    assert len({declared[f["rule_id"]] for f in checked}) >= 2
    for f in checked:
        assert f["criticality_score"] == expected[declared[f["rule_id"]]], f["rule_id"]

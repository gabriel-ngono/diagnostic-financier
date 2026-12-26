from engine.detection import detect_failures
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

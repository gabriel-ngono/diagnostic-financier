import json
from pathlib import Path
from engine.calculations import calculate_indicators
from engine.detection import detect_failures

ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = json.loads((ROOT / "knowledge_base" / "test_scenarios.json").read_text(encoding="utf-8"))["scenarios"]


def test_synthetic_financial_scenarios_match_expected_rules():
    for case in SCENARIOS:
        indicators = calculate_indicators(case["values"])
        failures = detect_failures(case["values"], indicators)
        actual = {f["rule_id"] for f in failures if f["rule_id"] != "DATA-GAP"}
        expected = set(case["expected_rules"])
        assert expected.issubset(actual), f"{case['id']}: missing {expected - actual}"
        if case["id"] == "CASE-HEALTHY-001":
            assert actual == set(), f"Faux positifs sur le cas sain : {actual}"

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KB = ROOT / "knowledge_base"

def load(name):
    return json.loads((KB / name).read_text(encoding="utf-8"))

def test_knowledge_base_files_are_valid_json():
    files = sorted(KB.glob("*.json"))
    assert {"metrics.json", "rules.json", "scoring.json"} <= {p.name for p in files}
    for path in files:
        json.loads(path.read_text(encoding="utf-8"))

def test_metric_ids_are_unique_and_have_inputs():
    data = load("metrics.json")
    ids = [m["id"] for m in data["metrics"]]
    assert len(ids) == len(set(ids))
    assert all(m.get("inputs") and m.get("formula") for m in data["metrics"])

def test_rules_have_unique_ids_and_conditions():
    data = load("rules.json")
    ids = [r["id"] for r in data["rules"]]
    assert len(ids) == len(set(ids))
    assert all(r.get("condition") and r.get("evidence_fields") for r in data["rules"])

def test_risk_and_feasibility_weights_sum_to_one():
    data = load("scoring.json")
    assert abs(sum(d["weight"] for d in data["risk_score"]["dimensions"]) - 1.0) < 1e-9
    assert abs(sum(d["weight"] for d in data["feasibility_score"]["dimensions"]) - 1.0) < 1e-9

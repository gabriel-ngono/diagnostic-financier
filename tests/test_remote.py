from database.remote import summary


def test_summary_excludes_raw_data():
    report = {
        "documents": ["bilan-client.pdf"], "data": {"revenue": 1000},
        "indicators": [{"name": "Marge", "value": 0.2, "unit": "%", "inputs": {"revenue": 1000}}],
        "failures": [{"title": "T", "severity": "FAIBLE", "category": "C", "criticality_score": 10, "evidence": {"revenue": 1000}}],
    }
    text = str(summary(report))
    assert "bilan-client" not in text and "1000" not in text

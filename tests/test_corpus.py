import pytest

from tests.corpus.mesurer import load, measure

CASES = {name: expected for series in ("attendus.json", "attendus2.json") for name, expected in load(series).items()}


@pytest.mark.parametrize("name", sorted(CASES))
def test_document_of_the_corpus(name):
    assert measure(name, CASES[name]) == {"missed_values": {}, "extra_values": {}, "missed_errors": [], "false_alarms": []}

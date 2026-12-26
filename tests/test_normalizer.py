from engine.normalizer import canonical_field


def test_short_alias_only_matches_whole_word():
    assert canonical_field("Capitaux propres") == "equity"
    assert canonical_field("CA") == "revenue"
    assert canonical_field("Chiffre d'affaires (CA)") == "revenue"
    assert canonical_field("Capex") == "capex"


def test_typographic_apostrophe():
    assert canonical_field("Chiffre d’affaires") == "revenue"

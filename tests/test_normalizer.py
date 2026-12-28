from engine.normalizer import canonical_field, parse_number


def test_short_alias_only_matches_whole_word():
    assert canonical_field("Capitaux propres") == "equity"
    assert canonical_field("CA") == "revenue"
    assert canonical_field("Chiffre d'affaires (CA)") == "revenue"
    assert canonical_field("Capex") == "capex"


def test_typographic_apostrophe():
    assert canonical_field("Chiffre d’affaires") == "revenue"


def test_both_ways_of_writing_a_number_and_negatives_in_brackets():
    assert parse_number("1.234,56") == 1234.56
    assert parse_number("1,234.56") == 1234.56
    assert parse_number("12,5 %") == 12.5
    assert parse_number("1,234") == 1234 and parse_number("12,345,678") == 12345678
    assert parse_number("(1 500)") == -1500
    assert parse_number("1 500)") == 1500  # une parenthèse oubliée ne rend pas le montant négatif
    for empty in ("", " ", "-", "n/a", None, "beaucoup"):
        assert parse_number(empty) is None

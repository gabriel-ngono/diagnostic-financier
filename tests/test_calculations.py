from engine.calculations import calculate_indicators


def by_id(values):
    return {x["metric_id"]: x["value"] for x in calculate_indicators(values)}


def test_current_ratio():
    assert by_id({"current_assets": 150, "current_liabilities": 100})["CURRENT_RATIO"] == 1.5


def test_missing_denominator_returns_none():
    assert by_id({"current_assets": 100})["CURRENT_RATIO"] is None


def test_zero_denominator_returns_none():
    assert by_id({"current_assets": 100, "current_liabilities": 0})["CURRENT_RATIO"] is None


def test_missing_inventory_does_not_assume_zero_for_quick_ratio():
    assert by_id({"current_assets": 100, "current_liabilities": 50})["QUICK_RATIO"] is None


def test_negative_equity_does_not_produce_standard_gearing_or_roe():
    result = by_id({"financial_debt": 100, "equity": -20, "net_income": -5, "average_equity": -15})
    assert result["GEARING"] is None
    assert result["ROE"] is None
    # Zéro n'est pas mieux qu'un montant négatif ; un franc de fonds propres suffit.
    zero = by_id({"financial_debt": 100, "equity": 0, "net_income": -5, "average_equity": 0})
    assert zero["GEARING"] is None and zero["ROE"] is None
    one = by_id({"financial_debt": 100, "equity": 1, "net_income": -5, "average_equity": 1})
    assert one["GEARING"] == 100 and one["ROE"] == -500


def test_zero_is_a_real_value_not_missing():
    from engine.normalizer import parse_number
    assert parse_number("0") == 0.0
    assert parse_number(0) == 0.0
    assert parse_number("") is None


def test_a_result_too_large_to_be_a_number_is_not_shown():
    huge = {"current_assets": 1e308, "current_liabilities": 1e-10}
    assert next(x for x in calculate_indicators(huge) if x["metric_id"] == "CURRENT_RATIO")["value"] is None

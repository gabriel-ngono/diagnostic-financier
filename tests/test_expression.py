import math
import pytest
from engine.expression import evaluate_expression, UnsafeExpression


def test_safe_boolean_expression():
    assert evaluate_expression("RATIO is not null AND RATIO < 1", {"RATIO": 0.8}) is True
    assert evaluate_expression("RATIO is not null AND RATIO < 1", {"RATIO": None}) is False


def test_arithmetic_expression():
    value = evaluate_expression("(revenue / revenue_previous - 1) * 100", {"revenue": 90, "revenue_previous": 100})
    assert math.isclose(value, -10, abs_tol=1e-9)


def test_arbitrary_code_is_rejected():
    with pytest.raises(UnsafeExpression):
        evaluate_expression("__import__('os').system('echo unsafe')", {})

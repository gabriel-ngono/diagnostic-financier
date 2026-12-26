"""Évaluateur d'expressions arithmétiques/logiques limitées (sans eval/exec)."""
from __future__ import annotations
import ast
import operator
import re
from typing import Any

_BINOPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}
_CMPOPS = {ast.Lt: operator.lt, ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge, ast.Eq: operator.eq, ast.NotEq: operator.ne, ast.Is: operator.is_, ast.IsNot: operator.is_not}
_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg, ast.Not: operator.not_}

class UnsafeExpression(ValueError):
    pass

def _eval(node: ast.AST, names: dict[str, Any]) -> Any:
    if isinstance(node, ast.Expression): return _eval(node.body, names)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float, bool, type(None))): return node.value
        raise UnsafeExpression("Constante non autorisée")
    if isinstance(node, ast.Name):
        if node.id not in names: raise UnsafeExpression(f"Variable inconnue : {node.id}")
        return names[node.id]
    if isinstance(node, ast.BinOp) and type(node.op) in _BINOPS:
        left, right = _eval(node.left, names), _eval(node.right, names)
        if left is None or right is None: return None
        if isinstance(node.op, ast.Div) and right == 0: return None
        return _BINOPS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY:
        return _UNARY[type(node.op)](_eval(node.operand, names))
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "abs" and len(node.args) == 1 and not node.keywords:
        value = _eval(node.args[0], names)
        return None if value is None else abs(value)
    if isinstance(node, ast.BoolOp):
        vals = [_eval(v, names) for v in node.values]
        if isinstance(node.op, ast.And): return all(v is True for v in vals)
        if isinstance(node.op, ast.Or): return any(v is True for v in vals)
    if isinstance(node, ast.Compare):
        left = _eval(node.left, names)
        for op, comparator in zip(node.ops, node.comparators):
            right = _eval(comparator, names)
            if type(op) not in _CMPOPS: raise UnsafeExpression("Comparateur interdit")
            # Comparisons with missing values are false, except explicit is/is not.
            if (left is None or right is None) and not isinstance(op, (ast.Is, ast.IsNot)):
                return False
            if not _CMPOPS[type(op)](left, right): return False
            left = right
        return True
    raise UnsafeExpression(f"Expression non autorisée : {type(node).__name__}")

def evaluate_expression(expression: str, names: dict[str, Any]) -> Any:
    source = expression.replace("AND", "and").replace("OR", "or").replace("NOT", "not")
    source = re.sub(r"\bnull\b", "None", source, flags=re.IGNORECASE)
    try:
        tree = ast.parse(source, mode="eval")
        return _eval(tree, names)
    except (SyntaxError, ZeroDivisionError, TypeError, ValueError) as exc:
        if isinstance(exc, UnsafeExpression): raise
        raise UnsafeExpression(f"Expression invalide : {exc}") from exc

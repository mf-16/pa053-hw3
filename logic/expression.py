import ast
import operator

_ALLOWED_BINOPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}
_ALLOWED_UNARYOPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def _eval_node(node: ast.AST) -> float:
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise ValueError("invalid constant")
        return float(node.value)
    if isinstance(node, ast.BinOp):
        op_type = type(node.op)
        if op_type not in _ALLOWED_BINOPS:
            raise ValueError("unsupported operator")
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        return _ALLOWED_BINOPS[op_type](left, right)
    if isinstance(node, ast.UnaryOp):
        op_type = type(node.op)
        if op_type not in _ALLOWED_UNARYOPS:
            raise ValueError("unsupported operator")
        return _ALLOWED_UNARYOPS[op_type](_eval_node(node.operand))
    raise ValueError("unsupported expression")


def evaluate(expression: str) -> float:
    expr = expression.strip()
    if not expr:
        raise ValueError("empty expression")
    if any(c not in "0123456789+-*/()." for c in expr):
        raise ValueError("invalid character")
    tree = ast.parse(expr, mode="eval")
    return _eval_node(tree)

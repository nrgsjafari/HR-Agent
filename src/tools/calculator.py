import ast
import operator
import re


OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}


def calculator(expression):
    if not isinstance(expression, str) or not 1 <= len(expression) <= 120:
        raise ValueError("invalid_expression")

    text = "".join(
        str(int(c)) if c.isdecimal() else c
        for c in expression
    )

    text = (
        text.replace("×", "*")
        .replace("÷", "/")
        .replace("٫", ".")
    )

    text = re.sub(
        r"(?<![0-9٬])[0-9]{1,3}(?:٬[0-9]{3})+(?![0-9٬])",
        lambda m: m[0].replace("٬", ""),
        text,
    )

    if not re.fullmatch(r"[0-9 +*/().-]+", text):
        raise ValueError("invalid_expression")

    def calc(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value

        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -calc(node.operand)

        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](
                calc(node.left),
                calc(node.right),
            )

        raise ValueError("invalid_expression")

    try:
        return calc(ast.parse(text.strip(), mode="eval").body)

    except (SyntaxError, ArithmeticError) as exc:
        raise ValueError("invalid_expression") from exc
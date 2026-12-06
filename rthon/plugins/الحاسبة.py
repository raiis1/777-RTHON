"""Safe AST mathematical calculator for 777 RTHON (@Source_R777 Edition)."""

from __future__ import annotations

import ast
import math
import operator

from . import edit_or_reply, rthon_bot

plugin_category = "الادوات"

_BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

_UNARY_OPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

_SAFE_FUNCS = {
    "abs": abs,
    "round": round,
    "sqrt": math.sqrt,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "log": math.log,
    "log10": math.log10,
    "ceil": math.ceil,
    "floor": math.floor,
    "pow": pow,
    "min": min,
    "max": max,
}

_SAFE_CONSTS = {
    "pi": math.pi,
    "e": math.e,
}


def safe_eval_math(expression: str) -> float | int:
    """Safely evaluate basic math expressions without eval() or exec()."""
    expr = expression.strip().replace("×", "*").replace("÷", "/").replace("^", "**")
    if not expr or len(expr) > 200:
        raise ValueError("المعادلة فارغة أو طويلة جداً")
    tree = ast.parse(expr, mode="eval")

    def _eval(node: ast.AST) -> float | int:
        if isinstance(node, ast.Expression):
            return _eval(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.Name) and node.id in _SAFE_CONSTS:
            return _SAFE_CONSTS[node.id]
        if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
            return _UNARY_OPS[type(node.op)](_eval(node.operand))
        if isinstance(node, ast.BinOp) and type(node.op) in _BIN_OPS:
            left = _eval(node.left)
            right = _eval(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 1000:
                raise ValueError("الأس كبير جداً (الحد الأقصى 1000)")
            return _BIN_OPS[type(node.op)](left, right)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _SAFE_FUNCS:
            args = [_eval(a) for a in node.args]
            return _SAFE_FUNCS[node.func.id](*args)
        raise ValueError("عملية رياضية غير مسموح بها")

    return _eval(tree)


@rthon_bot.rthon_cmd(
    pattern="حاسبه ([\s\S]*)",
    command=("حاسبه", plugin_category),
    info={
        "header": "حل المعادلات الرياضية بأمان (777 RTHON).",
        "description": "Solves basic math equations safely using AST evaluation.",
        "usage": "{tr}حاسبه 2+9*3",
    },
)
async def calculator(event):
    "To solve basic mathematics equations safely."
    cmd = event.pattern_match.group(1).strip()
    msg = await edit_or_reply(event, "**⌔∮ جاري الحل… **")
    try:
        result = safe_eval_math(cmd)
        evaluation = str(result)
    except ZeroDivisionError:
        evaluation = "❌ لا يمكن القسمة على صفر"
    except Exception as exc:
        evaluation = f"❌ معادلة غير صالحة: {exc}"
    final_output = f"**📟╎المعـادلـة ⇜** `{cmd}`\n\n**💡╎الحـل ⇜** `{evaluation}`\n**📢╎@Source_R777 | 777**"
    await msg.edit(final_output)

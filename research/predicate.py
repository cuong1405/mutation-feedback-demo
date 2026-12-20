"""Bounded interpreter for the generated assertions. No execution of generated Python."""

import ast
import operator

OPS = {
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
    ast.IsNot: operator.is_not,
    ast.Sub: operator.sub,
    ast.In: lambda x, y: x in y,
    ast.Add: operator.add,
}
FUN = {
    "sorted": sorted,
    "set": set,
    "len": len,
    "abs": abs,
    "round": round,
    "str": str,
    "list": list,
    "float": float,
}


def value(n, env):
    v = lambda x: value(x, env)
    if isinstance(n, ast.Name) and n.id in ("actual", "expected"):
        return env[n.id]
    if isinstance(n, ast.Constant):
        return n.value
    if isinstance(n, ast.List):
        return list(map(v, n.elts))
    if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
        return -v(n.operand)
    if isinstance(n, ast.Compare) and len(n.ops) == 1:
        return OPS[type(n.ops[0])](v(n.left), v(n.comparators[0]))
    if isinstance(n, ast.BinOp):
        return OPS[type(n.op)](v(n.left), v(n.right))
    if isinstance(n, ast.Call) and not n.keywords:
        if isinstance(n.func, ast.Name) and n.func.id == env["task"].name:
            (arg,) = n.args
            if v(arg) != env["task"].x:
                raise ValueError("different input")
            return env["actual"]
        if isinstance(n.func, ast.Name):
            return FUN[n.func.id](*map(v, n.args))
        if isinstance(n.func, ast.Attribute) and n.func.attr in [
            "lower",
            "upper",
            "strip",
            "casefold",
            "split",
            "rstrip",
            "lstrip",
        ]:
            return getattr(v(n.func.value), n.func.attr)(*map(v, n.args))
    raise ValueError(ast.dump(n))

"""Minimal balanced S-expression builder for Alva source generation."""


def s(tag, *args):
    return "(" + tag + (" " + " ".join(args) if args else "") + ")"


def atom(x):
    return str(x)


def string_lit(v):
    return s("string", '"%s"' % v.replace('"', '\\"'))


def int_lit(v):
    return s("int", str(v))


def ref(name):
    return s("ref", name)


def field(expr, name):
    return s("field", expr, name)


def vec(ty, *elems):
    return s("vec", ty, *elems)


def record(ty, **fields):
    return s("record", ty, *[s(k, v) for k, v in fields.items()])


def let(name, value, body, ty=None):
    if ty is None:
        return s("let", name, value, body)
    return s("let", name, ty, value, body)


def if3(c, t, e):
    return s("if", c, t, e)


def fold(idx, lo, hi, acc_name, acc_ty, init, body):
    return s("fold", idx, s("range", lo, hi),
             s("acc", acc_name, acc_ty, init), body)


def append(v, x):
    return s("append", v, x)


def get(v, i):
    return s("get", v, i)


def len_(v):
    return s("len", v)


def concat(a, b):
    return s("concat", a, b)


def to_string(x):
    return s("to-string", x)


def sort(v):
    return s("sort", v)


def call(name, *args):
    return s("call", name, *args)


def ok(x):
    return s("ok", x)


def err(x):
    return s("err", x)


def binop(op, a, b):
    return s(op, a, b)


def and2(a, b):
    return s("and", a, b)


def or2(a, b):
    return s("or", a, b)


def not_(x):
    return s("not", x)


def fn(name, params, returns, body, pure=True):
    ps = [s("param", pn, pt) for pn, pt in params]
    items = [s("params", *ps), s("returns", returns)]
    if pure:
        items.append("(pure)")
    items.append(s("body", body))
    return s("fn", name, *items)

"""Prove that PY-CAL-02 changes documentation, not executable Python structure."""
import ast
import hashlib
import io
import json
from pathlib import Path
import tokenize


HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "wf-py-01-python-calibration" / "fixture"
NEW = HERE / "fixture"


class StripDocstrings(ast.NodeTransformer):
    def visit_Module(self, node):
        self.generic_visit(node)
        node.body = strip_first_string(node.body)
        return node

    def visit_FunctionDef(self, node):
        self.generic_visit(node)
        node.body = strip_first_string(node.body)
        return node

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_ClassDef(self, node):
        self.generic_visit(node)
        node.body = strip_first_string(node.body)
        return node


def strip_first_string(body):
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
        return body[1:]
    return body


def code_shape(data):
    tree = StripDocstrings().visit(ast.parse(data.decode("utf-8")))
    return ast.dump(tree, include_attributes=False)


def comments_and_docstrings(data):
    text = data.decode("utf-8")
    comments = [token.string for token in tokenize.generate_tokens(io.StringIO(text).readline)
                if token.type == tokenize.COMMENT]
    tree = ast.parse(text)
    docs = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            value = ast.get_docstring(node, clean=False)
            if value:
                docs.append(value)
    return "\n".join(comments + docs)


def main():
    old_files = sorted(path.relative_to(OLD).as_posix() for path in OLD.rglob("*")
                       if path.is_file() and "__pycache__" not in path.parts)
    new_files = sorted(path.relative_to(NEW).as_posix() for path in NEW.rglob("*")
                       if path.is_file() and "__pycache__" not in path.parts)
    changed = []
    shapes = {}
    documentation = []
    for name in old_files:
        old, new = (OLD / name).read_bytes(), (NEW / name).read_bytes()
        if old != new:
            changed.append(name)
        if name.endswith(".py") or name == "pybuildsys":
            shapes[name] = code_shape(old) == code_shape(new)
            documentation.append(comments_and_docstrings(new))
    text = "\n".join(documentation).lower()
    forbidden = ("w02", "task", "missing dependency", "unknown dependency",
                 "unknown dependencies", "baseline", "solution", "ignored", "reject")
    qualification = json.loads((HERE / "QUALIFICATION.json").read_text())
    result = {
        "schema": "py-cal-02-dehint-validation-v1",
        "status": "PASS",
        "generation_calls": 0,
        "checks": {
            "file_set_unchanged": old_files == new_files,
            "only_documented_source_file_changed": changed == ["pybuild/model.py"],
            "executable_ast_unchanged": all(shapes.values()),
            "forbidden_policy_hints_absent_from_comments_and_docstrings": not any(term in text for term in forbidden),
            "B1_B11_pass_twice": qualification["checks"]["B1_B11_pass_twice"],
            "C1_C11_pass_twice": qualification["checks"]["C1_C11_pass_twice"],
            "W02_1_expected_baseline_fail": qualification["checks"]["W02_1_baseline_expected_fail"],
            "cross_layer_and_tool_gates_pass": all(qualification["checks"].values()),
        },
        "changed_files": changed,
        "old_fixture_sha256": hashlib.sha256(b"".join((OLD / name).read_bytes() for name in old_files)).hexdigest(),
        "new_fixture_sha256": hashlib.sha256(b"".join((NEW / name).read_bytes() for name in new_files)).hexdigest(),
        "documentation_replacement": "Return package names in a stable topological order.",
        "tool_surface": ["revision", "read", "search", "edit", "check", "test", "finish"],
    }
    result["status"] = "PASS" if all(result["checks"].values()) else "FAIL"
    (HERE / "DEHINT-VALIDATION.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2))
    if result["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()

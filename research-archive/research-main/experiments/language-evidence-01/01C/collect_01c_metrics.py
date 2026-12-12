#!/usr/bin/env python3
"""Mechanically collect 01C comparison metrics from source files."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORKLOADS = ["resolver", "policy", "event"]
LANG = ["rust", "go", "ts", "py"]


def loc(path: Path) -> int:
    n = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s or s.startswith(("//", "#", "/*", "*", "///", "//!")):
            continue
        n += 1
    return n


def files(lang):
    if lang == "rust":
        return {w: ROOT / w / "rust" / "src" / "main.rs" for w in WORKLOADS}
    if lang == "go":
        return {w: ROOT / w / "go" / "main.go" for w in WORKLOADS}
    if lang == "ts":
        return {w: ROOT / w / "ts" / (w + ".ts") for w in WORKLOADS}
    return {w: ROOT / w / "py" / (w + ".py") for w in WORKLOADS}


def counts(text: str, lang: str):
    c = {}
    c["fn_def"] = len(re.findall(r"(?m)^(?:fn |func |def |function |    fn )", text)) if lang != "py" else len(re.findall(r"(?m)^def ", text))
    if lang == "rust":
        c["struct"] = len(re.findall(r"(?m)^struct ", text))
        c["enum"] = len(re.findall(r"(?m)^enum ", text))
        c["match"] = len(re.findall(r"\bmatch ", text))
        # concrete generic type applications (Vec<T>, Result<X>, ...)
        c["generic_type_applications"] = len(re.findall(r"<[A-Z][A-Za-z0-9_]*>", text))
        # generic abstraction definitions (fn foo<T>, struct Foo<T>, impl<T>, ...)
        c["generic_abstraction_definitions"] = (
            len(re.findall(r"(?m)^(?:fn|struct|enum|trait|type)\s+\w+\s*<[A-Z]", text))
            + len(re.findall(r"(?m)^impl\s*<[A-Z]", text)))
        c["map"] = text.count("BTreeMap")
        c["vec"] = text.count("Vec<")
        c["result"] = text.count("Result<")
        c["mutation"] = text.count(".push(") + text.count(".insert(") + text.count("let mut ")
    elif lang == "go":
        c["struct"] = len(re.findall(r"(?m)^type .* struct", text))
        c["enum"] = 0
        c["match"] = len(re.findall(r"\bswitch ", text))
        c["generic_type_applications"] = len(re.findall(r"\[[A-Z][A-Za-z0-9_]*\]", text))
        c["generic_abstraction_definitions"] = len(re.findall(r"(?m)^(?:func|type)\s+\w+\s*\[[A-Z]", text))
        c["map"] = text.count("map[string]")
        c["vec"] = text.count("[]")
        c["result"] = text.count("error")
        c["mutation"] = text.count("append(") + text.count(" = append")
    elif lang == "ts":
        c["struct"] = len(re.findall(r"(?m)^(?:interface|class) ", text)) + len(re.findall(r"(?m)^type ", text))
        c["enum"] = len(re.findall(r"\|\s*\{", text)) + len(re.findall(r"(?m)^type .*=\s*$", text))
        c["match"] = len(re.findall(r"\bswitch ", text))
        c["generic_type_applications"] = len(re.findall(r"<[A-Z][A-Za-z0-9_]*>", text))
        c["generic_abstraction_definitions"] = len(
            re.findall(r"(?m)^(?:function\s+\w+\s*<[A-Z]|type\s+\w+[^=]*=\s*[^=]*<[A-Z]|interface\s+\w+\s*<[A-Z]|class\s+\w+\s*<[A-Z])", text))
        c["map"] = text.count("new Map") + text.count("Record<")
        c["vec"] = text.count("[]")
        c["result"] = text.count("Promise")  # n/a
        c["mutation"] = text.count(".push(") + text.count(".set(")
    else:
        c["struct"] = len(re.findall(r"(?m)^(?:class|@dataclass) ", text))
        c["enum"] = 0
        c["match"] = 0
        c["generic_type_applications"] = 0
        c["generic_abstraction_definitions"] = 0
        c["map"] = text.count("dict") + text.count("{}")
        c["vec"] = text.count("list") + text.count("[]")
        c["result"] = 0
        c["mutation"] = text.count(".append(") + text.count(".setdefault(")
    return c


def main():
    out = {}
    for lang in LANG:
        fs = files(lang)
        for w in WORKLOADS:
            text = fs[w].read_text(encoding="utf-8")
            out.setdefault(w, {})[lang] = {
                "loc": loc(fs[w]),
                "constructs": counts(text, lang),
            }
    # record-update / state threading sites (Alva) for reference
    alva = {}
    for w in WORKLOADS:
        t = (ROOT.parent / "01B" / w.upper() / ("jsv_01b_%s_template.alva" % w)).read_text(encoding="utf-8")
        alva[w] = {"record_update_sites": t.count("(record-update "), "fn_count": t.count("(fn ")}
    out["alva_reference"] = alva
    (ROOT / "01C-METRICS.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

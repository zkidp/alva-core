"""Frozen-ready, provider-compatible tool definitions; no task material."""
import json
from pathlib import Path


def obj(properties, required=None):
    return {"type": "object", "properties": properties,
            "required": list(properties) if required is None else required,
            "additionalProperties": False}


S = {"type": "string"}
O = {"type": "integer", "minimum": 0}
KINDS = ["body", "function", "type", "add_function", "add_type",
         "delete_function", "delete_type", "exports", "module"]


def schemas(arm):
    if arm not in ("T0", "T1", "N"):
        raise ValueError("Unknown arm")
    rows = []
    def add(name, description, properties, required=None):
        rows.append({"type": "function", "function": {"name": name,
                     "description": description, "parameters": obj(properties, required)}})
    add("open_project", "Open a project view. Returns view_id for atomic proposals; no code.", {})
    add("read_language", "Read the same compact language reference in every arm.", {"offset": O}, [])
    add("continue_reply", "Continue a previous bounded reply at its next byte offset.",
        {"reply_id": S, "offset": O})
    add("publish_change", "Publish a passing proposal and verify fresh authority.", {"proposal_id": S})
    if arm in ("T0", "T1"):
        add("list_files", "List project source paths.", {"offset": O}, [])
        add("read_lines", "Read source verbatim; start is one-based, count is at most 120.",
            {"path": S, "start": {"type": "integer", "minimum": 1},
             "count": {"type": "integer", "minimum": 1, "maximum": 120}, "offset": O},
            ["path", "start", "count"])
        add("search_text", "Regex search across all source files with a hard worker deadline.",
            {"pattern": {"type": "string", "minLength": 1, "maxLength": 256}, "offset": O}, ["pattern"])
        add("prepare_change", "Atomically replace exact unique text fragments, then check, test and guard. Returns proposal_id only on success.",
            {"view_id": S, "replacements": {"type": "array", "minItems": 1, "maxItems": 64,
             "items": obj({"path": S, "old": S, "new": S})}})
    else:
        add("read_target", "Read a function declaration and body as plain compact source.",
            {"function": S, "offset": O}, ["function"])
        add("read_type", "Read a named type declaration.", {"name": S, "offset": O}, ["name"])
        add("search_functions", "Bounded whole-project search: name/text match AIR identifiers or text values; callers/type_users return signatures and locations, no bodies. offset is the native result offset, shown as native_next.",
            {"query": S, "mode": {"enum": ["name", "text", "callers", "type_users"]}, "offset": O}, ["query", "mode"])
        add("prepare_change", "Stage atomic compact declaration edits, then check, test and guard. Returns proposal_id only on success.",
            {"view_id": S, "edits": {"type": "array", "minItems": 1, "maxItems": 64,
             "items": obj({"kind": {"enum": KINDS}, "target": S, "source": S})}})
    if arm == "T1":
        add("definitions", "Find exact qualified symbol definitions using compiler AST locations.",
            {"symbol": S, "offset": O}, ["symbol"])
        add("references", "Find whole-project compiler AST references.",
            {"symbol": S, "kind": {"enum": ["function", "type"]}, "offset": O}, ["symbol", "kind"])
        add("outline", "List declarations in one module.", {"module": S, "offset": O}, ["module"])
    return rows


def validate(value, schema):
    """Small closed JSON-schema subset, shared by schema production and dispatch."""
    if "enum" in schema and value not in schema["enum"]:
        raise ValueError("Invalid enum")
    kind = schema.get("type")
    if kind == "object":
        if not isinstance(value, dict) or set(value) - set(schema["properties"]) or set(schema["required"]) - set(value):
            raise ValueError("Invalid object arguments")
        for key, child in value.items():
            validate(child, schema["properties"][key])
    elif kind == "array":
        if not isinstance(value, list) or not schema.get("minItems", 0) <= len(value) <= schema.get("maxItems", 10**9):
            raise ValueError("Invalid array")
        for child in value:
            validate(child, schema["items"])
    elif kind == "string":
        if not isinstance(value, str) or not schema.get("minLength", 0) <= len(value) <= schema.get("maxLength", 10**9):
            raise ValueError("Invalid string")
    elif kind == "integer":
        if type(value) is not int or not schema.get("minimum", -10**20) <= value <= schema.get("maximum", 10**20):
            raise ValueError("Invalid integer")


if __name__ == "__main__":
    output = Path(__file__).with_name("TOOL-SCHEMAS.json")
    output.write_text(json.dumps({arm: schemas(arm) for arm in ("T0", "T1", "N")}, indent=2) + "\n", encoding="utf-8")

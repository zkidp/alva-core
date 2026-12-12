"""Compile text drafts into declaration batches for the shared Host pipeline."""
import json
from collections import OrderedDict
import hashlib
from pathlib import Path
import subprocess
import tempfile
import tomllib

from integrations.codex.maintenance_host import AgentProcess, MaintenanceHost, snapshot_digest
from text_sources import Replacement, TextSources


class DraftError(ValueError):
    pass


def declaration_edits(before, after):
    if before["fixed_source"] != after["fixed_source"]:
        raise DraftError("Unsupported module header, extern, test or bench change")
    edits = []
    for group, kind in (("types", "type"), ("functions", "function")):
        old, new = before[group], after[group]
        for name in sorted(old.keys() | new.keys()):
            if old.get(name) == new.get(name):
                continue
            operation = kind if name in old and name in new else (
                "add_" + kind if name in new else "delete_" + kind)
            edits.append({"kind": operation, "target": name, "source": new.get(name, "")})
    if before["exports"] != after["exports"]:
        quoted = ("\x60" + name.replace("\\", "\\\\").replace("\x60", "\\\x60") + "\x60"
                  for name in after["exports"])
        source = "export " + ", ".join(quoted) + ";" if after["exports"] else ""
        edits.append({"kind": "exports", "target": "", "source": source})
    return edits


class CompilerDrafts:
    def __init__(self, binary, *, timeout=120):
        self.binary = Path(binary).resolve()
        self.timeout = timeout
        self._descriptions = OrderedDict()

    def _run(self, *args):
        result = subprocess.run([str(self.binary), *map(str, args)], capture_output=True,
                                timeout=self.timeout)
        if result.returncode:
            raise DraftError(result.stderr.decode(errors="replace")[-6000:])
        return result.stdout

    def describe(self, files):
        key = (hashlib.sha256(self.binary.read_bytes()).hexdigest(), snapshot_digest(files))
        if key in self._descriptions:
            self._descriptions.move_to_end(key)
            return self._descriptions[key]
        with tempfile.TemporaryDirectory(prefix="scale01-draft-") as temporary:
            root = Path(temporary)
            sources = TextSources(files).files
            for relative, data in sources.items():
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data.encode())
            manifest = tomllib.loads(sources["alva.toml"])
            self._run("air", "export", root / "alva.toml", "--out-dir", root / "air")
            air = root / "air" / (manifest["project"]["name"] + ".air")
            native = AgentProcess(self.binary)
            try:
                result = native.request("tools/call", {"name": "begin_transaction",
                                                      "arguments": {"project": str(root / "alva.toml")}})
                if result["isError"]:
                    raise DraftError("Draft import failed")
                revision = result["structuredContent"]["project_revision"]
            finally:
                native.close()
            modules = json.loads(self._run("air", "project-declarations", air))
            description = revision, modules
            self._descriptions[key] = description
            if len(self._descriptions) > 4:
                self._descriptions.popitem(last=False)
            return description


def source_edits(before, after, files):
    modules = tomllib.loads(files["alva.toml"].decode())["modules"]
    edits = []
    for module in before:
        if any(before[module][kind].keys() != after[module][kind].keys()
               for kind in ("functions", "types")):
            edits.append({"kind": "module", "target": module, "source": files[modules[module]].decode()})
            continue
        try:
            changes = declaration_edits(before[module], after[module])
        except DraftError:
            edits.append({"kind": "module", "target": module, "source": files[modules[module]].decode()})
            continue
        for edit in changes:
            edit["target"] = module + ("." + edit["target"] if edit["target"] else "")
            edits.append(edit)
    return edits


class SharedHost(MaintenanceHost):
    expected_text_revision = None

    def _evaluate_candidate(self, body_revision=None):
        if self.expected_text_revision is not None:
            exported, _ = self._export(include_air=False)
            if exported["project_revision"] != self.expected_text_revision:
                return {"status": "REJECTED", "reason": "TEXT_DRAFT_AIR_MISMATCH", "can_publish": False}
        return super()._evaluate_candidate(body_revision)


class SharedTextPipeline:
    def __init__(self, host, compiler):
        self.host, self.compiler = host, compiler

    def prepare(self, replacements, view_id):
        with self.host.lock:
            self.host.proposal = None
            if not self.host.view or self.host.view["id"] != view_id:
                return {"status": "REJECTED", "reason": "UNKNOWN_VIEW"}
            if self.host.clock() > self.host.view["expires"]:
                self.host._reset()
                return {"status": "REJECTED", "reason": "VIEW_EXPIRED_READ_TARGET"}
            files = self.host._load_sources()
            if snapshot_digest(files) != self.host.view["source_digest"]:
                self.host._reset()
                return {"status": "REJECTED", "reason": "SOURCE_CHANGED_READ_TARGET"}
            manifest = tomllib.loads(files["alva.toml"].decode())
            allowed = {path for module, path in manifest["modules"].items()
                       if module in self.host.policy["component_modules"]}
            try:
                candidate = TextSources(files).replace(
                    [Replacement(**replacement) for replacement in replacements], allowed)
                _, before = self.compiler.describe(files)
                revision, after = self.compiler.describe(candidate)
                edits = source_edits(before, after, candidate)
                if not edits:
                    return {"status": "REJECTED", "reason": "NO_SEMANTIC_CHANGE"}
                self.host.expected_text_revision = revision
                return self.host.invoke("prepare_change", {"view_id": view_id, "edits": edits})
            except (DraftError, ValueError, KeyError, TypeError) as error:
                return {"status": "REJECTED", "reason": str(error)}
            finally:
                self.host.expected_text_revision = None

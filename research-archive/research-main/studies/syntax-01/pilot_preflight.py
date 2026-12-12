"""Qualify the three WP4 editing surfaces on Bubblewrap without a model."""
import argparse
import json
from pathlib import Path
import tempfile

from pilot_service import MANIFEST, slot, source
from pilot_tasks import TASKS
from integrations.codex.maintenance_host import AgentProcess


def sexpr_witness(root, task):
    with tempfile.TemporaryDirectory(dir=root) as temp:
        project = Path(temp)
        manifest = project / "alva.toml"
        manifest.write_bytes(MANIFEST)
        (project / "m.alva").write_bytes(source(task))
        native = AgentProcess(root / "alva")
        try:
            def call(name, **arguments):
                result = native.request("tools/call", {"name": name, "arguments": arguments})
                assert not result["isError"], result
                return result["structuredContent"]
            tx = call("begin_transaction", project=str(manifest))["transaction_id"]
            target = "m." + task[0]
            before = call("read_function", transaction_id=tx, function=target)
            call("replace_function_body", transaction_id=tx, function=target,
                 expected_body_revision=before["body_revision"], body=task[4])
            after = call("read_function", transaction_id=tx, function=target)
            call("abort_transaction", transaction_id=tx)
            return after["body"]
        finally:
            native.close()


def qualify(root):
    for task in TASKS:
        witness = sexpr_witness(root, task)
        for arm in ("new", "old", "sexpr"):
            pending = []

            def requests():
                while pending:
                    yield pending.pop(0)

            def tool(name, **arguments):
                pending.append({"action": "tool", "name": name, "arguments": arguments})
                return next(session)["structuredContent"]

            session = slot(root, arm, task, requests())
            try:
                view = tool("read_target", function="m." + task[0])
                assert view["status"] == "READY", view
                view_id = view["view_id"]
                if task == TASKS[0]:
                    malformed = tool("prepare_change", view_id=view_id, body="{ let mut x = 1; x }")
                    assert malformed["status"] == "REJECTED", malformed
                    failed = tool("prepare_change", view_id=view_id, body="(body (int 99))")
                    assert failed["status"] == "VALIDATION_FAILED", failed
                prepared = tool("prepare_change", view_id=view_id,
                                body=task[4] if arm == "new" else witness)
                assert prepared["status"] == "PREPARED", (task[0], arm, prepared)
                published = tool("publish_change", proposal_id=prepared["proposal_id"])
                assert published["status"] == "PUBLISHED" and published["fresh_authority_matches"], published
                pending.append({"action": "finish"})
                assert next(session)["source_unchanged"]
                yield {"task": task[0], "arm": arm, "checks": prepared["checks"],
                       "publish": published["status"]}
            finally:
                session.close()


if __name__ == "__main__":
    options = argparse.ArgumentParser(description=__doc__)
    options.add_argument("--root", type=Path, required=True)
    args = options.parse_args()
    for row in qualify(args.root.resolve()):
        print(json.dumps(row), flush=True)

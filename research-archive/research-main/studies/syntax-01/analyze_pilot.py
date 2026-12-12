"""Summarize model usage at the slot and paired-task boundaries."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import statistics


def median(values):
    return statistics.median(values) if values else None


def verify_receipts(directory, rows, requests):
    receipts = {}
    diagnostics = {arm: Counter() for arm in ("sexpr", "old", "new")}
    first_body_formats = {arm: Counter() for arm in diagnostics}
    observed_requests = 0
    for index, row in enumerate(rows, 1):
        name = f"{index:03d}-private.json"
        payload = (directory / name).read_bytes()
        receipts[name] = hashlib.sha256(payload).hexdigest()
        trace = json.loads(payload)
        responses = trace.get("responses", [])
        prepares = (
            call["function"]["arguments"]
            for response in responses
            for call in response["choices"][0]["message"].get("tool_calls") or []
            if call["function"]["name"] == "prepare_change"
        )
        first_prepare = next(prepares, None)
        if first_prepare is not None:
            try:
                body = json.loads(first_prepare).get("body", "").lstrip()
            except (ValueError, AttributeError):
                body = ""
            form = "compact" if body.startswith("{") else "sexpr" if body.startswith("(") else "other"
            first_body_formats[row["arm"]][form] += 1
        for message in trace.get("messages", []):
            if message["role"] != "tool":
                continue
            outcome = json.loads(message["content"])["structuredContent"]
            if outcome.get("status") != "REJECTED":
                continue
            reason = outcome.get("reason", "")
            code = reason.split(":", 1)[0]
            if code in {"E_AEP_BODY_PARSE", "E_AEP_COMPACT_PARSE", "E_AEP_BODY_CHECK"}:
                diagnostics[row["arm"]][code] += 1
            if any(marker in reason for marker in (
                "ALVA has no", "ALVA bindings are immutable", "ALVA returns the final",
                "ALVA loops require", "ALVA for requires",
            )):
                diagnostics[row["arm"]]["unsupported_surface_form"] += 1
        observed_requests += len(responses)
        if "hold" in row:
            continue
        assert responses and all(r["model"] == "deepseek-flash" for r in responses), name
        reported = [r["usage"] for r in responses]
        for summary_key, provider_key in (
            ("totalTokens", "total_tokens"), ("inputTokens", "prompt_tokens"),
            ("outputTokens", "completion_tokens"),
        ):
            assert row["usage"][summary_key] == sum(r[provider_key] for r in reported), name
    expected_files = {p.name for p in directory.glob("*-private.json")}
    # During a live snapshot the next receipt can precede the atomic summary.
    assert set(receipts) <= expected_files
    assert observed_requests <= requests
    if not any("hold" in row for row in rows):
        assert observed_requests == requests
    return receipts, diagnostics, first_body_formats


def analyze(registration, raw):
    planned = len(registration["schedule"])
    rows = raw["rows"]
    for row, expected in zip(rows, registration["schedule"]):
        assert all(row[key] == value for key, value in expected.items()), (row, expected)
    assert len(rows) <= planned
    sections = {}
    for arm in ("sexpr", "old", "new"):
        group = [r for r in rows if r["arm"] == arm]
        totals = [r["usage"]["totalTokens"] for r in group
                  if (r.get("usage") or {}).get("totalTokens") is not None]
        published = sum(r.get("published", False) for r in group)
        sections[arm] = {
            "completed": sum("hold" not in row for row in group),
            "started": len(group), "first_parse_check_pass": sum(r.get("first_parse_check_pass", False) for r in group),
            "published": published, "total_tokens": sum(totals), "median_tokens_per_slot": median(totals),
            "tokens_per_publication_including_failures": sum(totals) / published if published else None,
            "first_prepare_status": dict(Counter(r.get("first_prepare") or "NONE" for r in group)),
            "first_diagnostic": dict(Counter(r["first_diagnostic"] for r in group if r.get("first_diagnostic"))),
        }
        for key in ("inputTokens", "cachedInputTokens", "outputTokens", "reasoningOutputTokens"):
            values = [(row.get("usage") or {}).get(key) for row in group]
            sections[arm][key] = sum(values) if values and all(type(v) is int for v in values) else None

    paired = {}
    for control in ("sexpr", "old"):
        ratios = []
        wins = losses = pairs = 0
        for task in range(12):
            for replicate in (1, 2):
                group = {r["arm"]: r for r in rows if r["task"] == task and r["replicate"] == replicate
                         and "hold" not in r}
                if not {"new", control} <= group.keys():
                    continue
                new, old = group["new"], group[control]
                pairs += 1
                wins += new["first_parse_check_pass"] and not old["first_parse_check_pass"]
                losses += old["first_parse_check_pass"] and not new["first_parse_check_pass"]
                if new["published"] and old["published"]:
                    ratios.append(new["usage"]["totalTokens"] / old["usage"]["totalTokens"])
        paired[control] = {"pairs": pairs, "new_first_pass_wins": wins, "control_first_pass_wins": losses,
                           "both_published": len(ratios), "new_over_control_median_tokens": median(ratios)}

    holds = [r["hold"] for r in rows if "hold" in r]
    state = "INFRASTRUCTURE_HOLD" if holds else "COMPLETED" if len(rows) == planned else "PARTIAL"
    return {"state": state, "planned": planned, "requests": raw["requests"], "arms": sections,
            "paired": paired, "holds": holds, "rows": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("registration", "summary", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--receipts", type=Path)
    args = parser.parse_args()
    registration = args.registration.read_bytes()
    result = analyze(json.loads(registration), json.loads(args.summary.read_bytes()))
    result["registration_sha256"] = hashlib.sha256(registration).hexdigest()
    if args.receipts:
        receipts, diagnostics, forms = verify_receipts(args.receipts, result["rows"], result["requests"])
        result["private_receipt_sha256"] = receipts
        result["observed_rejections"] = diagnostics
        result["first_prepare_body_formats"] = forms
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("state", "requests", "arms", "paired", "holds")}, ensure_ascii=False))

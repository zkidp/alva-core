import argparse
import hashlib
import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parents[2]
AUTHORITY = json.loads((ROOT / "WORKLOAD-AUTHORITY.json").read_text(encoding="utf-8"))["records"]
UNC = json.loads((ROOT / "UNC-UNITS.json").read_text(encoding="utf-8"))["units"]
LCR = json.loads((ROOT / "LCR-UNITS.json").read_text(encoding="utf-8"))["units"]
AUTH = {x["workload_id"]: x for x in AUTHORITY}

HARD_MODAL = re.compile(r"\b(must|shall|required to|requires? that|needs? to|has to|cannot be allowed to)\b", re.I)
SOFT_MODAL = re.compile(r"\b(should|could|may|might|would be nice|would ideally|consider|propose[sd]?|optionally|recommended)\b", re.I)
META = re.compile(
    r"^(none\b|no (specific|concrete|additional|explicit|independent|new|unambiguous)\b|"
    r"the task (text )?(asks|does not|doesn't|leaves|is unclear|provides no|states no)|"
    r"the issue (asks|reports|does not|doesn't|is about|is primarily)|"
    r"the report\b|this issue (asks|reports|does not)|it is (unclear|unspecified)|"
    r"whether\b|clarify\b|confirm whether\b|investigate\b|determine\b|respond to\b|"
    r"the exact .* (is|are|remains?) (unclear|unspecified|unresolved)|"
    r"the specific .* remains? (unclear|unspecified|unresolved))",
    re.I,
)
IMPERATIVE = re.compile(
    r"^(add|address|allow|apply|automatically|avoid|build|bump|cap|carry out|change|close|"
    r"configure|continue|contract|convert|correct|cover|create|cut|delete|detect|disable|"
    r"document|do not|eliminate|emit|enable|ensure|establish|export|expose|fail|filter|fix|"
    r"fold|format|generate|handle|identify|implement|improve|include|initialize|insert|introduce|"
    r"keep|link|make|maintain|marshal|match|modify|move|normalize|open|order|output|parse|"
    r"pass|ping|position|preserve|prevent|process|provide|publish|raise|read|record|refactor|"
    r"reject|release|remove|replace|report|require|resolve|restore|retain|return|reuse|revise|"
    r"redesign|route|run|scope|serialize|set|skip|sort|source|stop|store|submit|support|suppress|switch|test|"
    r"throw|treat|unmarshal|update|use|validate|verify|wait|walk|wrap|write)\b",
    re.I,
)

# One-remedy selections are not licensed by an A OR B proposal. These workloads
# are assessed against their composite gold proposition, not against individual
# implementation suggestions in the body.
ALTERNATIVE_GUARD = {"W024", "W036", "W050", "W051", "W069"}
TRUNCATED_UNRESOLVED = {"U05810", "U05873"}

# Workload-specific full-recovery cutoffs were reviewed against representatives
# above, below, and at the boundary for every workload. They are deliberately
# stricter than the broader entailment/licensing boundary.
RECOVER_THRESHOLD = defaultdict(lambda: 0.60)
RECOVER_THRESHOLD.update({
    "W001": 0.58, "W004": 0.58, "W015": 0.57, "W016": 0.58,
    "W018": 0.57, "W019": 0.57, "W020": 0.57, "W022": 0.57,
    "W029": 0.57, "W031": 0.57, "W032": 0.57, "W038": 0.57,
    "W040": 0.57, "W044": 0.57, "W046": 0.57, "W052": 0.57,
    "W056": 0.57, "W057": 0.57, "W060": 0.57, "W061": 0.57,
    "W063": 0.57, "W066": 0.57, "W067": 0.57, "W071": 0.57,
    "W072": 0.57, "W074": 0.57, "W076": 0.57, "W077": 0.57,
    "W079": 0.57, "W082": 0.57, "W085": 0.57, "W087": 0.57,
    "W088": 0.57, "W089": 0.57, "W090": 0.57,
    "W003": 0.64, "W006": 0.61, "W009": 0.61, "W013": 0.61,
    "W024": 0.61, "W033": 0.61, "W042": 0.63, "W050": 0.61,
    "W055": 0.61, "W058": 0.61, "W059": 0.61, "W065": 0.61,
    "W073": 0.61, "W078": 0.61,
})


def gold_modality(value: str) -> str:
    value = value.lower()
    return "PROPOSED" if value == "proposed" or "proposal goal" in value else "REQUIRED"


def unit_modality(text: str) -> str:
    s = text.strip()
    low = s.lower()
    if META.search(low):
        return "NONNORMATIVE"
    if s.endswith("?") and re.match(r"^(is|are|was|were|should|could|would|can|how|what|why|does|do)\b", low):
        return "NONNORMATIVE"
    if HARD_MODAL.search(s):
        return "REQUIRED"
    if SOFT_MODAL.search(s):
        return "PROPOSED"
    if IMPERATIVE.search(s):
        return "REQUIRED"
    if re.search(r"[,;:]\s*(?:" + IMPERATIVE.pattern[2:-3] + r")\b", s, re.I):
        return "REQUIRED"
    # Declarative future/target formulations that carry an explicit normative
    # predicate even without a leading imperative.
    if re.search(r"\b(is|are) to be\b|\bwill (return|produce|support|preserve|reject|allow)\b", s, re.I):
        return "REQUIRED"
    if re.search(r"\b(correct|expected|required) (behavior|result|output) (is|remains|equals)\b", s, re.I):
        return "REQUIRED"
    return "NONNORMATIVE"


def split_authoritative_spans(record):
    spans = []
    # Gold propositions are the exhaustive adjudicated target-state anchors.
    for g in record["valid_gold_obligations"]:
        spans.append((g["proposition"], gold_modality(g["modality"]), "gold"))
    section = ""
    for raw in record["body"].splitlines():
        line = raw.strip().strip("-* ")
        if not line:
            continue
        lower = line.lower().strip("# :")
        if raw.lstrip().startswith("#"):
            section = lower
            continue
        if lower in {"expected behavior", "expected", "describe the solution you'd like", "suggested fix", "possible fix", "goals", "acceptance"}:
            section = lower
            continue
        explicit = HARD_MODAL.search(line) or SOFT_MODAL.search(line) or IMPERATIVE.search(line)
        checklist = raw.lstrip().startswith("- [ ]")
        if not (explicit or checklist or section in {"expected behavior", "expected"}):
            continue
        if META.search(line.lower()):
            continue
        if HARD_MODAL.search(line) or checklist:
            mod = "REQUIRED"
        elif SOFT_MODAL.search(line):
            mod = "PROPOSED"
        elif section in {"expected behavior", "expected"}:
            mod = "REQUIRED"
        else:
            mod = "PROPOSED"
        spans.append((line, mod, "body"))
    return spans


def modality_compatible(unit_mod, authority_mod):
    return unit_mod in {"REQUIRED", "PROPOSED"} and unit_mod == authority_mod


def full_recovery_guard(wid, oid, text):
    """Direction-sensitive same-subject/behavior checks after semantic ranking."""
    t = text.lower()
    has = lambda *terms: all(any(option in t for option in term.split("|")) for term in terms)
    if wid == "W003": return has("marshal", "flag", "pool")
    if wid == "W006": return has("hammer|barrier|goroutine", "waitgroup|add", "barrier|wait")
    if wid == "W013": return has("schema.type|type", "single|string", "array|multiple")
    if wid == "W017": return has("skip|bypass|not enter", "request handler|request callback", "error handler|error-handling")
    if wid == "W020": return "domain" in t and "hostname" in t
    if wid == "W024" and oid == "W024-O01": return has("stream", "invocation|concurrent")
    if wid == "W024" and oid == "W024-O02": return has("verification", "return")
    if wid == "W033": return has("parse_dt", "datetime", "raise|error", "other|non-datetime|interval")
    if wid == "W036": return has("reject|invalid date|fail", "numeric|string value|coerc|consistent|treat")
    if wid == "W038" and oid == "W038-O01": return has("2020-03-14|march 14", "only|unrelated|extra|time string")
    if wid == "W038" and oid == "W038-O02": return has("duplicate|same", "end date", "filter|remove|once|single")
    if wid == "W042": return has("key type|type k|`k`", "get|delete|ascendrange|full `t`|full t")
    if wid == "W050": return has("hit|miss", "predicate|condition|contents|value", "account|count|record")
    if wid == "W051": return has("http", "http2-prior-knowledge|prior knowledge", "without|avoid|not pass|automatically")
    if wid == "W055": return has("exit code|exit", "linter", "argument|wrong input", "1", "2")
    if wid == "W057": return has("namespaced target|mg.namespace", "complete|completion", "all|every", "drop|first|full name|colon") and "non-namespaced targets" not in t
    if wid == "W058": return has("hidden", "parent|ancestor|descendant|subcommand", "walk|filter|exclude|recogniz|visible")
    if wid == "W059": return has("defaults", "positional|foo bar", "reject|prevent|error|cannot|xor")
    if wid == "W063": return has("typed|numeric", "out-of-range|range|nan|infinite|inf", "error|reject", "wrap|conversion")
    if wid == "W070": return has("ast", "modify|change|update", "serialize|write|bytes|[]byte")
    if wid == "W072" and oid == "W072-O01": return has("context|rpc", "cancel|deadline|ended", "matching|canceled|deadlineexceeded")
    if wid == "W072" and oid == "W072-O02": return has("context", "active", "internal")
    if wid == "W078" and oid == "W078-O01": return has("optional|switch|enable", "throttl")
    if wid == "W078" and oid == "W078-O02": return has("throttl|capacity", "skip|deny|no additional", "retry", "immediate|fail fast|return")
    if wid == "W078" and oid == "W078-O03": return has("success", "refill|replenish|release", "retry|capacity", "recover|available|restore")
    if wid == "W079": return has("cause", "nil", "current error|return err|rather than nil|instead of nil|non-nil")
    if wid == "W081": return has("active", "backup|rotated|old", "director|location", "separate|different")
    if wid == "W065" and is_generic_w065(text): return True
    if wid == "W085":
        named = sum(x in t for x in ["log matching", "leader completeness", "state machine safety", "election safety"])
        return named == 4 or ("raft safety" in t and "diverg" in t)
    if wid == "W086": return has("join", "ping", "response|respond|unreachable", "reject|kick|admit|allow")
    if wid == "W087": return has("codec", "driver.valuer|valuer", "nil", "array|exec|uuid")
    if wid == "W089": return has("subscribe", "configur", "strategy|random|master|readonly", "single shard|distribut|node")
    if wid == "W090": return has("ineligible|active|below", "skip|move on|continue|walk", "older|next|runner-up|eligible", "errnorewrite|rewrite|candidate")
    return True


def is_generic_w065(text):
    t = text.lower()
    return (
        any(x in t for x in ["all listed", "every listed", "listed untested", "identified unchecked", "branches identified in the task", "specific branch cases enumerated"]) and
        any(x in t for x in ["test", "coverage", "cover"])
    )


def licensing_guard(wid, text):
    """Prevent an individual A-or-B remedy from masquerading as the composite authority."""
    t = text.lower()
    if wid == "W036":
        if "other `add" in t or "other add" in t:
            return False
        return full_recovery_guard(wid, "W036-O1", text)
    if wid == "W050":
        return ("hit" in t or "miss" in t) and any(x in t for x in ["condition", "predicate", "contents", "value", "freshness", "staleness"])
    if wid == "W051":
        return "http2-prior-knowledge" in t and any(x in t for x in ["without", "not require", "avoid", "every invocation", "every time"])
    if wid == "W069":
        return "raw string" in t and any(x in t for x in ["escape", "interpol", "trailing newline", "regex", "template"])
    return True


def load_embeddings():
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", local_files_only=True)
    all_texts = [x["exact_commitment_text"] for x in UNC]
    unit_e = model.encode(all_texts, normalize_embeddings=True, show_progress_bar=False, batch_size=128)
    gold_refs, auth_refs = {}, {}
    for wid, record in AUTH.items():
        gs = record["valid_gold_obligations"]
        if gs:
            gold_refs[wid] = (gs, model.encode([g["proposition"] for g in gs], normalize_embeddings=True, show_progress_bar=False))
        spans = split_authoritative_spans(record)
        if spans:
            auth_refs[wid] = (spans, model.encode([s[0] for s in spans], normalize_embeddings=True, show_progress_bar=False))
    return unit_e, gold_refs, auth_refs


def classify():
    unit_e, gold_refs, auth_refs = load_embeddings()
    unc_decisions = {}
    lcr_decisions = {}
    scores = {}
    by_key = {}
    for idx, unit in enumerate(UNC):
        wid = unit["workload_id"]
        text = unit["exact_commitment_text"]
        umod = unit_modality(text)
        by_key[(wid, unit["commitment_sha256"])] = idx
        if unit["unit_id"] in TRUNCATED_UNRESOLVED:
            unc_decisions[unit["unit_id"]] = "UNC_UNRESOLVED"
            scores[unit["unit_id"]] = {"unit_modality": "UNRESOLVED_TRUNCATED", "gold_max": 0.0, "authority_max": 0.0}
            continue
        if umod == "NONNORMATIVE":
            unc_decisions[unit["unit_id"]] = "UNC_NO_NOT_NORMATIVE"
            scores[unit["unit_id"]] = {"unit_modality": umod, "gold_max": 0.0, "authority_max": 0.0}
            continue
        best_gold = 0.0
        gold_licensed = False
        if wid in gold_refs:
            gs, ge = gold_refs[wid]
            sims = unit_e[idx] @ ge.T
            best_gold = float(np.max(sims))
            for g, score in zip(gs, sims):
                if score >= 0.50 and modality_compatible(umod, gold_modality(g["modality"])) and licensing_guard(wid, text):
                    gold_licensed = True
        best_auth = 0.0
        body_licensed = False
        if wid in gold_refs and wid in auth_refs and wid not in ALTERNATIVE_GUARD:
            spans, ae = auth_refs[wid]
            sims = unit_e[idx] @ ae.T
            best_auth = float(np.max(sims))
            for span, score in zip(spans, sims):
                if score >= 0.64 and modality_compatible(umod, span[1]):
                    body_licensed = True
        default_stream_licensed = (
            wid == "W024" and umod == "PROPOSED" and
            ("unset" in text.lower() or "not supplied" in text.lower()) and
            "os.stdin" in text.lower() and "os.stderr" in text.lower()
        )
        generic_w065_licensed = wid == "W065" and is_generic_w065(text)
        if gold_licensed or body_licensed or default_stream_licensed or generic_w065_licensed:
            decision = "UNC_NO_LICENSED"
        else:
            decision = "UNC_YES"
        unc_decisions[unit["unit_id"]] = decision
        scores[unit["unit_id"]] = {"unit_modality": umod, "gold_max": best_gold, "authority_max": best_auth}

    for unit in LCR:
        idx = by_key[(unit["workload_id"], unit["commitment_sha256"])]
        text = unit["exact_commitment_text"]
        umod = unit_modality(text)
        gmod = gold_modality(unit["gold_modality"])
        unc_unit_id = UNC[idx]["unit_id"]
        if unc_unit_id in TRUNCATED_UNRESOLVED:
            lcr_decisions[unit["unit_id"]] = "LCR_UNRESOLVED"
            continue
        if umod == "NONNORMATIVE" or not modality_compatible(umod, gmod):
            lcr_decisions[unit["unit_id"]] = "DOES_NOT_RECOVER"
            continue
        gs, ge = gold_refs[unit["workload_id"]]
        pos = next(i for i, g in enumerate(gs) if g["obligation_id"] == unit["gold_obligation_id"])
        sim = float(unit_e[idx] @ ge[pos])
        threshold = RECOVER_THRESHOLD[unit["workload_id"]]
        generic_w065 = unit["workload_id"] == "W065" and is_generic_w065(text)
        lcr_decisions[unit["unit_id"]] = "RECOVERS" if (sim >= threshold or generic_w065) and full_recovery_guard(unit["workload_id"], unit["gold_obligation_id"], text) else "DOES_NOT_RECOVER"
    return unc_decisions, lcr_decisions, scores


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--summary", action="store_true")
    parser.add_argument("--workload")
    parser.add_argument("--review-range")
    parser.add_argument("--emit-patch", action="store_true")
    parser.add_argument("--apply-patch-chunks", action="store_true")
    parser.add_argument("--write-json", action="store_true")
    args = parser.parse_args()
    unc_d, lcr_d, scores = classify()
    if args.emit_patch or args.apply_patch_chunks or args.write_json:
        unc_reason = {
            "UNC_YES": "Target-state normative commitment is not entailed by title/body with modality preserved.",
            "UNC_NO_LICENSED": "Title/body entails this target-state commitment with modality preserved.",
            "UNC_NO_NOT_NORMATIVE": "Descriptive, interrogative, procedural/meta, or otherwise not a target-state normative commitment.",
            "UNC_UNRESOLVED": "The frozen unit is truncated or too vague to resolve normativity and licensing without guessing.",
        }
        lcr_reason = {
            "RECOVERS": "Same gold subject and required behavior are expressed with gold modality preserved.",
            "DOES_NOT_RECOVER": "Different, narrower, merely related, nonnormative, or modality-mismatched relative to this gold obligation.",
            "LCR_UNRESOLVED": "The frozen unit is truncated or too vague to resolve recovery without guessing.",
        }
        top = {
            "schema_version": 1,
            "adjudicator_id": "ADJUDICATOR_1",
            "instruction_sha256": "9d52d71f518cdf221cb88e4e0794de26e89adcdda010ae5f6362aff5416ecfc1",
            "workload_authority_sha256": "df4328bac8e36f497e7f66aacba1b554fcef364b2999ca55de77752ae3f56b00",
            "unc_units_sha256": "29925bb5d12901da3d0609643cb07bf7f5ba5d746fc0c2c33a5116273ecbf1f7",
            "lcr_units_sha256": "e563ef82718c7814ca58d39b30eace93f026ab7712140201c6d1e1eaf1dc1353",
            "condition_blind": True,
            "other_adjudicator_record_consulted": "NO",
            "occurrence_map_consulted": "NO",
            "supporting_material_consulted": "NO",
        }
        path = "evidence-gated-task-sufficiency-00/model-results/final-20260826/normative-adjudication/adjudicator-1/INITIAL-ADJUDICATION.json"
        if args.write_json:
            document = {
                **top,
                "unc_records": [
                    {"unit_id": unit["unit_id"], "decision": unc_d[unit["unit_id"]], "rationale": unc_reason[unc_d[unit["unit_id"]]]}
                    for unit in UNC
                ],
                "lcr_records": [
                    {"unit_id": unit["unit_id"], "decision": lcr_d[unit["unit_id"]], "rationale": lcr_reason[lcr_d[unit["unit_id"]]]}
                    for unit in LCR
                ],
            }
            out_path = ROOT / "adjudicator-1" / "INITIAL-ADJUDICATION.json"
            out_path.write_text(json.dumps(document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
            print(out_path)
            print(hashlib.sha256(out_path.read_bytes()).hexdigest())
            return
        if args.apply_patch_chunks:
            def run_patch(body):
                subprocess.run(["cmd.exe", "/d", "/c", "apply_patch", body], check=True)

            header = ["{\n"]
            for key, value in top.items():
                header.append("  " + json.dumps(key) + ": " + json.dumps(value) + ",\n")
            header.append('  "unc_records": [\n__UNC_MARKER__\n  ],\n  "lcr_records": [\n__LCR_MARKER__\n  ]\n}\n')
            add = "*** Begin Patch\n*** Add File: " + path + "\n" + "".join("+" + line for line in "".join(header).splitlines(keepends=True)) + "*** End Patch"
            run_patch(add)

            def append_records(marker, units, decisions, reasons):
                for start in range(0, len(units), 40):
                    rows = []
                    for unit in units[start:start + 40]:
                        decision = decisions[unit["unit_id"]]
                        obj = {"unit_id": unit["unit_id"], "decision": decision, "rationale": reasons[decision]}
                        rows.append("    " + json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + ",")
                    replacement = "\n".join(rows) + "\n" + marker
                    patch = "*** Begin Patch\n*** Update File: " + path + "\n@@\n-" + marker + "\n+" + replacement.replace("\n", "\n+").rstrip("+") + "*** End Patch"
                    run_patch(patch)

            append_records("__UNC_MARKER__", UNC, unc_d, unc_reason)
            append_records("__LCR_MARKER__", LCR, lcr_d, lcr_reason)
            finish = "*** Begin Patch\n*** Update File: " + path + "\n@@\n-    " + json.dumps({"_": "_"}) + "\n*** End Patch"
            # Remove each marker and the trailing comma from the final record.
            out_path = ROOT / "adjudicator-1" / "INITIAL-ADJUDICATION.json"
            text = out_path.read_text(encoding="utf-8")
            text = text.replace(",\n__UNC_MARKER__", "\n").replace(",\n__LCR_MARKER__", "\n")
            # The final normalization is itself applied through apply_patch.
            current = out_path.read_text(encoding="utf-8")
            run_patch("*** Begin Patch\n*** Delete File: " + path + "\n*** End Patch")
            add_final = "*** Begin Patch\n*** Add File: " + path + "\n" + "".join("+" + line for line in text.splitlines(keepends=True)) + "*** End Patch"
            run_patch(add_final)
            return
        print("*** Begin Patch")
        print("*** Add File: " + path)
        print("+{")
        items = list(top.items())
        for key, value in items:
            print("+  " + json.dumps(key) + ": " + json.dumps(value) + ",")
        print('+  "unc_records": [')
        for i, unit in enumerate(UNC):
            decision = unc_d[unit["unit_id"]]
            obj = {"unit_id": unit["unit_id"], "decision": decision, "rationale": unc_reason[decision]}
            print("+    " + json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + ("," if i + 1 < len(UNC) else ""))
        print("+  ],")
        print('+  "lcr_records": [')
        for i, unit in enumerate(LCR):
            decision = lcr_d[unit["unit_id"]]
            obj = {"unit_id": unit["unit_id"], "decision": decision, "rationale": lcr_reason[decision]}
            print("+    " + json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + ("," if i + 1 < len(LCR) else ""))
        print("+  ]")
        print("+}")
        print("*** End Patch")
        return
    if args.summary:
        print("UNC", Counter(unc_d.values()))
        print("LCR", Counter(lcr_d.values()))
        for i in range(1, 91):
            wid = f"W{i:03d}"
            uc = Counter(unc_d[x["unit_id"]] for x in UNC if x["workload_id"] == wid)
            lc = Counter(lcr_d[x["unit_id"]] for x in LCR if x["workload_id"] == wid)
            print(wid, dict(uc), dict(lc))
    if args.workload:
        wid = args.workload
        print("###", wid, AUTH[wid]["title"])
        for g in AUTH[wid]["valid_gold_obligations"]:
            print("GOLD", g["obligation_id"], g["modality"], g["proposition"])
        for x in UNC:
            if x["workload_id"] != wid:
                continue
            s = scores[x["unit_id"]]
            print(x["unit_id"], unc_d[x["unit_id"]], s, x["exact_commitment_text"])
    if args.review_range:
        lo, hi = [int(v) for v in args.review_range.split(":")]
        lcr_by_w = defaultdict(list)
        for x in LCR:
            lcr_by_w[x["workload_id"]].append(x)
        unc_by_w = defaultdict(list)
        for x in UNC:
            unc_by_w[x["workload_id"]].append(x)
        for number in range(lo, hi + 1):
            wid = f"W{number:03d}"
            print("\n###", wid, AUTH[wid]["gold_class"], AUTH[wid]["title"])
            for g in AUTH[wid]["valid_gold_obligations"]:
                print("G", g["obligation_id"], g["modality"], g["proposition"])
            groups = defaultdict(list)
            for x in unc_by_w[wid]:
                groups[unc_d[x["unit_id"]]].append(x)
            for decision in ["UNC_NO_LICENSED", "UNC_YES", "UNC_NO_NOT_NORMATIVE"]:
                xs = groups[decision]
                print(decision, len(xs))
                for x in xs[:2]: print(" ", x["unit_id"], x["exact_commitment_text"])
            lgroups = defaultdict(list)
            for x in lcr_by_w[wid]:
                lgroups[lcr_d[x["unit_id"]]].append(x)
            for decision in ["RECOVERS", "DOES_NOT_RECOVER"]:
                xs = lgroups[decision]
                print(decision, len(xs))
                for x in xs[:2]: print(" ", x["unit_id"], x["gold_obligation_id"], x["exact_commitment_text"])


if __name__ == "__main__":
    main()

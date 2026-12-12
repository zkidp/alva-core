import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

BASE = Path(__file__).resolve().parents[2]
OUT = BASE / "adjudicator-2" / "INITIAL-ADJUDICATION.json"

HASHES = {
    "instruction_sha256": "9d52d71f518cdf221cb88e4e0794de26e89adcdda010ae5f6362aff5416ecfc1",
    "workload_authority_sha256": "df4328bac8e36f497e7f66aacba1b554fcef364b2999ca55de77752ae3f56b00",
    "unc_units_sha256": "29925bb5d12901da3d0609643cb07bf7f5ba5d746fc0c2c33a5116273ecbf1f7",
    "lcr_units_sha256": "e563ef82718c7814ca58d39b30eace93f026ab7712140201c6d1e1eaf1dc1353",
}

FILES = {
    "instruction_sha256": BASE / "ADJUDICATION-INSTRUCTIONS.md",
    "workload_authority_sha256": BASE / "WORKLOAD-AUTHORITY.json",
    "unc_units_sha256": BASE / "UNC-UNITS.json",
    "lcr_units_sha256": BASE / "LCR-UNITS.json",
}
for key, path in FILES.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == HASHES[key], (key, path)

AUTH = json.loads(FILES["workload_authority_sha256"].read_text(encoding="utf-8"))["records"]
UNC = json.loads(FILES["unc_units_sha256"].read_text(encoding="utf-8"))["units"]
LCR = json.loads(FILES["lcr_units_sha256"].read_text(encoding="utf-8"))["units"]
assert len(AUTH) == 90 and len(UNC) == 6328 and len(LCR) == 12671

NON_PREFIXES = (
    "none", "(none", "no specific", "no concrete", "no actionable", "no target", "no implementation",
    "no binding", "no normative", "no explicit", "no software", "no requirement",
    "the task text", "the text ", "the issue ", "the author ", "the user asks", "the user wants",
    "the requested feature concerns", "the report ", "the current behavior", "the observed ",
)
PROCESS_PREFIXES = (
    "investigate ", "determine ", "evaluate ", "assess ", "explore ", "clarify ",
    "respond ", "acknowledge ", "communicate ", "offer ", "gauge ", "track ",
    "address whether ", "confirm whether ",
)
IMPERATIVES = (
    "accept ", "acquire ", "add ", "address ", "adopt ", "allow ", "apply ", "ask upstream ", "automatically ",
    "avoid ", "cap ", "carry out ", "change ", "configure ", "construct ", "continue ", "cover ", "create ",
    "define ", "document ", "drain ", "eliminate ", "enable ", "ensure ", "enforce ", "establish ",
    "exercise ", "export ", "fail ", "file ", "filter ", "fix ", "gate ", "give ", "handle ", "have ", "implement ", "improve ",
    "include ", "initialize ", "introduce ", "keep ", "link ", "make ", "model ", "modify ",
    "modernize ", "move ", "only follow ", "order ", "parse ", "permit ", "prefer ", "preserve ", "prevent ", "provide ", "raise ", "redesign ", "reduce ", "refactor ",
    "refill ", "reject ", "relay ", "release ", "remove ", "rename ", "reimplement ", "report ", "restore ", "retain ", "return ",
    "revise ", "run ", "scope ", "set up ", "skip ", "stop ", "submit ", "support ", "test ", "update ", "use ",
    "validate ", "visually redesign ", "walk ", "write ", "do not ", "treat ", "output ",
)


def norm_mod(text: str):
    s = re.sub(r"\s+", " ", text.strip()).lower()
    if not s or s in {"none", "none.", "(none)"} or s.startswith(NON_PREFIXES):
        return False, "NOT_NORMATIVE", "The unit reports absence/status/context rather than a target-state semantic commitment."
    if s.startswith(PROCESS_PREFIXES):
        return False, "NOT_NORMATIVE", "The unit requests investigation/clarification rather than asserting a target-state semantic commitment."
    if any(x in s for x in ("does not specify", "do not define concrete", "not a concrete normative", "not an implementable requirement", "not a commitment", "not fixed api names")):
        return False, "NOT_NORMATIVE", "The unit explicitly disclaims or describes the absence of a target-state commitment."
    if re.search(r"\b(must|shall|required to|needs to|is required|have to|are to)\b", s):
        return True, "REQUIRED", "Explicit required modality."
    if re.search(r"\b(should|could|would|may|might|ideally|prefer|propose|proposed|potentially)\b", s) or s.startswith(("consider ", "alternatively, ")):
        return True, "PROPOSED", "Explicit proposed/provisional modality."
    if s.startswith(IMPERATIVES) or re.match(r"^(when|if|on|before|for) .+?,\s*(acquire|add|allow|avoid|delete|ensure|filter|link|prevent|provide|reject|release|return|stop|support|use|skip)\b", s):
        return True, "REQUIRED", "Imperative target-state commitment."
    if (s.startswith("while ") and any(x in s for x in (" stops ", " returns ", " continues "))) or " continues to return " in s:
        return True, "REQUIRED", "State-dependent target behavior/invariant."
    if s.startswith(("acceptance:", "the desired ", "the expected ", "expected behavior", "the implementation ", "the parser ", "the router ", "the filter ", "the client ", "the command ", "the function ", "the api ", "the output ", "all ")):
        return True, "REQUIRED", "Declarative target-state/expected-behavior commitment."
    return False, "NOT_NORMATIVE", "The unit is descriptive or contextual and contains no required/proposed target-state proposition."


def gold_modality(raw: str):
    s = raw.lower()
    if s == "proposed" or "proposal" in s or "feature request" in s:
        return "PROPOSED"
    if "conditional" in s:
        return "CONDITIONAL"
    return "REQUIRED"


def modality_compatible(wid: str, oid: str, model: str, gold_raw: str, text: str):
    gold = gold_modality(gold_raw)
    if gold == "CONDITIONAL":
        if wid == "W073" and oid == "W073-O01":
            return model == "REQUIRED", "REQUIRED_ADOPT_NOW"
        s = text.lower()
        preserves = any(x in s for x in ("propose", "ask upstream", "when ", "if ", "accepted upstream", "when an export lands", "adopt-now", "adopt now"))
        return preserves, gold
    return model == gold, gold


def unauthorized_specificity(wid: str, text: str):
    s = text.lower()
    if wid == "W001" and any(x in s for x in ("directly into", "intermediate float64", "apply the fix to sonic version", "go 1.23.12", "linux/amd64")):
        return "The unit requires a mechanism/version/environment not licensed as target behavior."
    if wid == "W006" and any(x in s for x in ("close(chan", "waitgroup rather than", "regression test", "testhammerrepeated", "both counters before", "both `waitgroup` counters", "start.add", "end.add", "before any goroutine", "before spawning any goroutine")):
        return "The unit elevates a suggested implementation/test detail beyond the core barrier obligation."
    if wid == "W015" and any(x in s for x in ("operator()", "return nil", "ast.ref")):
        return "The unit elevates a suggested defensive implementation into the target commitment."
    if wid == "W024" and any(x in s for x in ("withiostreams", "public context helper", "embed", "command structs", "promote internal/ui")):
        return "The unit selects one of the explicitly alternative API shapes as an independent commitment."
    if wid == "W026" and any(x in s for x in ("crlpath", "crlbytes", "verifypeercertificate", "verifyconnection", "disable session")):
        return "The unit fixes a suggested API/implementation choice beyond the licensed first-class CRL behavior."
    if wid == "W036":
        has_reject = any(x in s for x in ("reject", "invalid date", "fail predictably"))
        has_coerce = any(x in s for x in ("numeric string", "numeric value", "coerce", "convert"))
        if has_reject ^ has_coerce:
            return "The unit promotes only one branch of the authoritative A-or-B remedy."
    if wid == "W050" and (("condition callback" in s and "peek" not in s) or ("peek" in s and "condition callback" not in s)):
        return "The unit promotes one alternative API shape independently rather than preserving the A-or-B choice."
    if wid == "W063" and any(x in s for x in ("2^63", "maxint64asfloat", "range-check in `tonumber`", "let the caller")):
        return "The unit elevates a possible implementation approach into a requirement."
    if wid == "W069" and any(x in s for x in ("single backtick", "matching number", "rust-style", "python-style", "r\"raw\"")):
        return "The unit promotes one alternative raw-string syntax independently."
    if wid == "W078" and any(x in s for x in ("withthrottle", "withfixtokenbucket", "firstsuccessreleasecost <", "firstsuccessreleasecost must", "exactly maxcapacity")):
        return "The unit fixes an example configuration/API detail beyond the licensed proposal."
    if wid == "W090" and (("sorted candidate list" in s) ^ ("maxdiscard" in s and "mask" in s)):
        return "The unit promotes one alternative implementation mechanism rather than the required skip-and-continue behavior."
    return None


def lcr_narrower(wid: str, text: str):
    s = text.lower()
    if wid == "W001" and any(x in s for x in ("7.328900098800659", "reported value", "provided test", "reproduced input")) and not any(x in s for x in ("numeric values", "json numbers", "affected values", "applicable")):
        return True
    if wid == "W063":
        broad = ("out-of-range" in s or "range" in s) and ("nan" in s or "infinite" in s or "inf" in s) and ("typed" in s or "numeric conversions" in s)
        if not broad:
            return True
    return False


auth_by_wid = {r["workload_id"]: r for r in AUTH}
unc_by_wid = defaultdict(list)
for u in UNC:
    unc_by_wid[u["workload_id"]].append(u)

# Condition-blind semantic alignment aid. Similarity only proposes the closest
# same-workload obligation; explicit modality, alternative, question, and
# workload-specific semantic rules control the decision.
score_by_uid_oid = {}
top_by_uid = {}
for wid, units in unc_by_wid.items():
    obs = auth_by_wid[wid]["valid_gold_obligations"]
    if not obs:
        continue
    corpus = [u["exact_commitment_text"] for u in units] + [o["proposition"] for o in obs]
    word = TfidfVectorizer(lowercase=True, analyzer="word", ngram_range=(1, 2), stop_words="english", sublinear_tf=True)
    char = TfidfVectorizer(lowercase=True, analyzer="char_wb", ngram_range=(3, 5), min_df=1, sublinear_tf=True)
    wm, cm = word.fit_transform(corpus), char.fit_transform(corpus)
    n = len(units)
    sim = 0.55 * (wm[:n] @ wm[n:].T).toarray() + 0.45 * (cm[:n] @ cm[n:].T).toarray()
    for i, unit in enumerate(units):
        pairs = sorted(((float(sim[i, j]), obs[j]["obligation_id"]) for j in range(len(obs))), reverse=True)
        top_by_uid[unit["unit_id"]] = pairs[0]
        for score, oid in pairs:
            score_by_uid_oid[(unit["unit_id"], oid)] = score

MULTI_THRESHOLDS = {"W024": .08, "W038": .10, "W065": .10, "W072": .16, "W073": .11, "W078": .16}
SINGLE_THRESHOLDS = {"W003": .075, "W006": .08, "W050": .10, "W062": .10, "W086": .10, "W090": .08}


def manual_multi_matches(wid: str, text: str):
    s = text.lower()
    matches = set()
    if wid == "W024":
        if ("stream" in s and any(x in s for x in ("per invocation", "single invocation", "one invocation", "command-layer", "callers", "consumers"))): matches.add("W024-O01")
        if "verification behavior" in s and ("return value" in s or "returned error" in s): matches.add("W024-O02")
    elif wid == "W038":
        if any(x in s for x in ("time strings", "time-only", "07:30", "17:30")) and any(x in s for x in ("separate dates", "additional dates", "unrelated dates", "must not generate", "not be parsed")): matches.add("W038-O01")
        if "duplicate" in s and "end date" in s and "start date" in s: matches.add("W038-O02")
    elif wid == "W065":
        rules = {
            "W065-O01": ("withoutdereference", "shoulddereference", "isemptyvalue"),
            "W065-O02": ("struct-field loop", "struct field loop"),
            "W065-O03": ("map-valued struct", "map value (struct", "struct/pointer/map-valued map", "struct, pointer, or map values in a map"),
            "W065-O04": ("map-value `slicedeepcopy`", "map value `slicedeepcopy`", "slicedeepcopy` loop for map values"),
            "W065-O05": ("top-level `slicedeepcopy`", "top-level slice `slicedeepcopy`", "top-level slicedeepcopy"),
            "W065-O06": ("pointer dereference", "dst.elem(), src.elem()"),
            "W065-O07": ("appendslice", "different type"),
            "W065-O08": ("slices stored as map values", "slices are stored as map values", "slicedeepcopy when slices are stored as map", "slicedeepcopy` when slices are stored as map"),
            "W065-O09": ("nil dst map", "nil destination map"),
            "W065-O10": ("dst.elem().type() == src.type()", "non-pointer source whose concrete type matches"),
            "W065-O11": ("errdifferentargumentstypes",),
            "W065-O12": ("both dst and src are", "non-nil interface source and destination", "both non-nil interfaces"),
            "W065-O13": ("pointer-to-primitive", "pointer to a primitive"),
            "W065-O14": ("errnonpointerargument",),
            "W065-O15": ("resolvevalues" ,),
            "W065-O16": ("errexpectedmapasdestination",),
            "W065-O17": ("errexpectedstructasdestination",),
            "W065-O18": ("source is neither a struct nor a map", "source is neither struct nor map"),
            "W065-O19": ("changeinitialcase", "empty-string guard", "empty-string map key"),
            "W065-O20": ("cycle detection", "self-referential struct"),
            "W065-O21": ("nil map values", "nil map value"),
            "W065-O22": ("dstkind == interface", "interface destination branch"),
            "W065-O23": ("srckind == map", "nested map-to-struct", "nested map→struct"),
            "W065-O24": ("deepmerge` error in the struct case", "deepmerge errors in the struct case", "error returned by `deepmerge` in the struct case"),
            "W065-O25": ("srcelement.canaddr", "destination is a pointer and the source element is addressable"),
            "W065-O26": ("map-key iteration", "map key iteration"),
            "W065-O27": ("caninterface", "non-interfaceable map element"),
        }
        for oid, anchors in rules.items():
            if any(a in s for a in anchors): matches.add(oid)
        # Disambiguate pairs that share generic wording.
        if "W065-O04" in matches and "error" not in s: matches.discard("W065-O04")
        if "W065-O08" in matches and "error" in s: matches.discard("W065-O08")
        if "W065-O07" in matches and not ("appendslice" in s and "type" in s): matches.discard("W065-O07")
        if "W065-O09" in matches and not any(x in s for x in ("setmapindex", "reinitial", "re-initial")): matches.discard("W065-O09")
        if "W065-O15" in matches and not ("nil" in s and any(x in s for x in ("map()", "source", "destination", "dst", "src"))): matches.discard("W065-O15")
        if "W065-O21" in matches and not any(x in s for x in ("invalid source element", "!srcelement.isvalid", "isvalid")): matches.discard("W065-O21")
    elif wid == "W072":
        if any(x in s for x in ("context has ended", "context ended", "canceled", "deadlineexceeded", "deadline exceeded")) and any(x in s for x in ("matching context", "codes.canceled", "codes.deadlineexceeded", "cancellation")): matches.add("W072-O01")
        if "context" in s and "active" in s and "internal" in s: matches.add("W072-O02")
    elif wid == "W073":
        if "visitheaderparams" in s and "charset" in s and any(x in s for x in ("shared media", "unescapeheadervalue", "hand-rolled")): matches.add("W073-O01")
        if "hasheadervalue" in s: matches.add("W073-O02")
        if "appendquotedpath" in s: matches.add("W073-O03")
        if "hasdotdotpathsegment" in s: matches.add("W073-O04")
        if "stringcontainsctlbyte" in s: matches.add("W073-O05")
        if "document" in s and "header" in s and "cr/lf" in s and any(x in s for x in ("write", "setcanonical", "keys")): matches.add("W073-O07")
        if "document" in s and "parsed request-header" in s and any(x in s for x in ("c0", "htab", "del", "0x80")): matches.add("W073-O08")
        if "document" in s and ("uri().path" in s or "uri().host" in s): matches.add("W073-O09")
    elif wid == "W078":
        if "throttl" in s and any(x in s for x in ("optional", "switch", "configuration option", "enable")): matches.add("W078-O01")
        if any(x in s for x in ("fail fast", "fail-fast", "skip the retry", "skip retries", "deny the retry")) and any(x in s for x in ("immediately", "return the error", "no additional retry")): matches.add("W078-O02")
        if any(x in s for x in ("refill", "replenish", "restore retry capacity", "capacity on success")) and "success" in s and not any(x in s for x in ("firstsuccessreleasecost", "successreleasecost")): matches.add("W078-O03")
    return matches


def single_core_match(wid: str, text: str):
    s = text.lower()
    rules = {
        "W001": lambda: "float32" in s and "sonic" in s and "encoding/json" in s and any(x in s for x in ("numeric values", "json numbers", "affected values", "applicable", "same input", "equivalent input")),
        "W003": lambda: "marshal" in s and "flag" in s and any(x in s for x in ("buffer pool", "buffer-pool", "encoderbufferpool")),
        "W004": lambda: any(x in s for x in ("round-trip", "roundtrip", "v4-encoded", "v4 encode")) and any(x in s for x in ("success", "without", "must not fail", "decode")),
        "W006": lambda: any(x in s for x in ("hammer", "start barrier", "waitgroup")) and (any(x in s for x in ("every spawned goroutine", "all spawned goroutines", "all goroutines", "every worker")) or "misuse" in s) and any(x in s for x in ("before", "barrier", "wait")),
        "W009": lambda: "option" in s and "newline" in s and "multiline" in s and any(x in s for x in ("toml", "array")),
        "W013": lambda: "schema.type" in s and any(x in s for x in ("single string", "string or", "array", "multiple type")),
        "W015": lambda: any(x in s for x in ("shadow", "local variable")) and any(x in s for x in ("input", "data")) and "call" in s and any(x in s for x in ("compile error", "type error", "normal error", "not panic", "without panic")),
        "W016": lambda: "default" in s and "now" in s and any(x in s for x in ("current date", "current time", "dynamic")),
        "W017": lambda: "validation" in s and any(x in s for x in ("skip", "bypass", "without entering", "not enter")) and "request" in s and "error handler" in s,
        "W018": lambda: any(x in s for x in ("missing index", "index with no error", "no-error index")) and any(x in s for x in ("membership", "iteration", "__iter__", "__contains__", "must not add", "remain unchanged")),
        "W019": lambda: "pydantic" in s and "defaultdict" in s and any(x in s for x in ("value type", "[str, dict]", "dict values")),
        "W020": lambda: any(x in s for x in ("validators.domain", "domain()")) and any(x in s for x in ("hostname", "top-level domain", "tld")) and any(x in s for x in ("accept", "valid")),
        "W022": lambda: "step ssh rekey" in s and any(x in s for x in ("--kty", "key type")) and any(x in s for x in ("--crv", "--curve", "curve selection")),
        "W026": lambda: "vault" in s and "crl" in s and any(x in s for x in ("server certificate", "server's tls", "server tls")) and any(x in s for x in ("client-side", "api client", "tlsconfig")),
        "W029": lambda: "store.new" in s and "error" in s and any(x in s for x in ("return", "instead of panic", "not panic", "without panic")),
        "W031": lambda: any(x in s for x in ("duration", "shorthand", "compact")) and any(x in s for x in ("no space", "without spaces", "number and", "10d")),
        "W032": lambda: any(x in s for x in ("reject", "not accept", "invalid")) and any(x in s for x in ("timezone", "+03:00.34")),
        "W033": lambda: "parse_dt" in s and "datetime" in s and any(x in s for x in ("raise", "other temporal", "non-datetime", "something else")),
        "W036": lambda: "adddays" in s and "string" in s and any(x in s for x in ("either", "or intentionally", "reject") ) and any(x in s for x in ("numeric value", "numeric string", "consistently")),
        "W040": lambda: "dayofyear" in s and "366" in s and any(x in s for x in ("year is unknown", "unknown year", "partial")) and any(x in s for x in ("not fail", "must not reject", "should not fail")),
        "W042": lambda: any(x in s for x in ("btreeg", "btree")) and any(x in s for x in ("key type", "type `k`", "type k", "generic key", "`k` values", "`k` keys")) and any(x in s for x in ("get", "delete", "ascendrange", "without constructing", "full `t`", "full t")),
        "W044": lambda: "vert" in s and any(x in s for x in ("cycle", "paths back")) and any(x in s for x in ("identify", "which", "tell")),
        "W046": lambda: any(x in s for x in ("swapindices", "swap_indices", "indices")) and "swap" in s and "element" in s,
        "W047": lambda: "avl" in s and "comparator" in s and "descending" in s,
        "W050": lambda: "hit" in s and "miss" in s and "cache" in s and any(x in s for x in ("cached value", "value's contents", "value predicate", "condition evaluated", "per-request")),
        "W051": lambda: "buf curl" in s and "http" in s and "http2-prior-knowledge" in s and any(x in s for x in ("without", "not require", "avoid", "automatically")),
        "W052": lambda: "crane" in s and "label" in s and any(x in s for x in ("empty string", "empty value")) and any(x in s for x in ("accept", "set", "modified")),
        "W055": lambda: "reviewdog" in s and "exit" in s and "1" in s and "2" in s and any(x in s for x in ("linter", "wrong argument", "invalid argument")),
        "W056": lambda: "binarynextline" in s and "binary test" in s and "arithmetic" in s,
        "W057": lambda: "zsh" in s and any(x in s for x in ("namespaced", "namespace")) and any(x in s for x in ("all", "every", "not drop", "preserve")) and any(x in s for x in ("complete", "completion")),
        "W058": lambda: "hidden" in s and any(x in s for x in ("descendant", "subcommand")) and any(x in s for x in ("exclude", "recognized", "treated as hidden")),
        "W059": lambda: "xor" in s and "--defaults" in s and any(x in s for x in ("positional", "foo bar")) and any(x in s for x in ("reject", "prevent", "error", "mutually exclusive")),
        "W060": lambda: "bubbletea" in s and "tinygo" in s and any(x in s for x in ("build", "compatible", "support")),
        "W061": lambda: "quote" in s and any(x in s for x in ("write", "written", ".env", "dotenv")) and "read" in s and any(x in s for x in ("round-trip", "roundtrip", "extra backslash", "intact", "unchanged", "without alteration", "preserve")),
        "W063": lambda: ("out-of-range" in s or "range" in s) and ("nan" in s or "infinite" in s or "inf" in s) and ("typed" in s or "numeric conversion" in s) and "error" in s,
        "W066": lambda: any(x in s for x in ("loadfile", "loading", "loaded", "load/write")) and any(x in s for x in ("write", "rewrit", "round-trip")) and "backslash" in s and any(x in s for x in ("preserve", "not lose", "not drop", "retain", "does not change", "must not change")),
        "W067": lambda: "duration" in s and "1000000000" in s and "1s" in s and any(x in s for x in ("rather than", "not zero", "restore")),
        "W070": lambda: "toml" in s and ((any(x in s for x in ("ast", "parsed")) and any(x in s for x in ("modify", "change", "manipulat")) and any(x in s for x in ("serialize", "back to", "[]byte", "write it back", "write the modified", "writing the result"))) or ("load" in s and any(x in s for x in ("modify", "change")) and any(x in s for x in ("write it back", "write the modified", "writing the result")))),
        "W071": lambda: "redirect" in s and any(x in s for x in ("target", "location", "route")) and any(x in s for x in ("does not exist", "not exist", "unregistered")) and any(x in s for x in ("must not", "should not", "do not")),
        "W074": lambda: "bulkinserter" in s and "time.time" in s and any(x in s for x in ("mysql", "datetime", "insert without error", "insert successfully")),
        "W076": lambda: any(x in s for x in ("openapi 3.1", "v3.1")) and any(x in s for x in ("x-name", "x-openai-isconsequential", "extension")) and "operation" in s and "responses" in s,
        "W077": lambda: any(x in s for x in ("unknownauthority", "unknown authority")) and "retry" in s and any(x in s for x in ("default", "must not", "without additional")),
        "W079": lambda: "errors.cause" in s and "causer" in s and "nil" in s and any(x in s for x in ("stop", "current error", "non-nil error")),
        "W081": lambda: "active log" in s and any(x in s for x in ("backup", "rotated", "old log")) and any(x in s for x in ("separate", "different director", "configured director")),
        "W082": lambda: "configuration option" in s and "uppercase" in s and "xid" in s,
        "W085": lambda: "raft" in s and any(x in s for x in ("async heartbeat", "asynchronous heartbeat", "heartbeat")) and any(x in s for x in ("log matching", "leader completeness", "state machine safety", "election safety", "divergence", "safety")),
        "W086": lambda: any(x in s for x in ("joining node", "node to join", "before admitting")) and "ping" in s and "response" in s and any(x in s for x in ("reject", "kick", "not allow", "before admitting")),
        "W087": lambda: "codec" in s and "nil" in s and any(x in s for x in ("array", "element")) and "driver.valuer" in s and any(x in s for x in ("exec", "succeed", "rather than")),
        "W088": lambda: "export" in s and "parsedatetime" in s and any(x in s for x in ("format", "parsebinary", "related", "helpers")),
        "W089": lambda: "cluster" in s and "subscribe" in s and any(x in s for x in ("configurable", "strategy", "random", "readonly", "master")) and any(x in s for x in ("node", "shard", "selection")),
        "W090": lambda: any(x in s for x in ("ineligible", "active file", "top candidate", "highest-discard")) and any(x in s for x in ("skip", "continue", "next", "older eligible", "examine older")) and any(x in s for x in ("errnorewrite", "instead of", "rather than", "candidate")),
    }
    return rules.get(wid, lambda: False)()


def semantic_recovery(wid: str, uid: str, oid: str, text: str):
    obs = auth_by_wid[wid]["valid_gold_obligations"]
    score = score_by_uid_oid.get((uid, oid), 0.0)
    top_score, top_oid = top_by_uid.get(uid, (0.0, ""))
    if unauthorized_specificity(wid, text):
        return False, "The unit is an implementation/alternative-specific commitment, not the same gold obligation."
    if lcr_narrower(wid, text):
        return False, "The unit is only a narrower example/instance and does not recover the full gold obligation."
    if len(obs) == 1:
        good = single_core_match(wid, text)
        return good, ("Manual workload rule confirms the same complete subject and behavior." if good else "Related, narrower, implementation-specific, or incomplete relative to the full gold obligation.")
    matches = manual_multi_matches(wid, text)
    good = matches == {oid}
    return good, ("Manual workload rule identifies exactly this same atomic subject and behavior." if good else "Different, combined, broader, narrower, or merely related obligation within the workload.")


# Keyed by the condition-blind commitment hash/unit identity shared by UNC/LCR.
unc_decisions = {}
unc_records = []
for u in UNC:
    wid, uid, text = u["workload_id"], u["unit_id"], u["exact_commitment_text"]
    normative, model_mod, norm_reason = norm_mod(text)
    if wid == "W065" and text.lstrip().lower().startswith("verify "):
        normative, model_mod, norm_reason = True, "REQUIRED", "Verification is an explicit test-coverage target in this workload."
    if wid == "W021" and text.lstrip().lower().startswith("verify "):
        normative, model_mod, norm_reason = False, "NOT_NORMATIVE", "The unit asks to investigate/verify existing implementation rather than asserting target-state behavior."
    obs = auth_by_wid[wid]["valid_gold_obligations"]
    if not normative:
        decision, rationale = "UNC_NO_NOT_NORMATIVE", norm_reason
    elif not obs:
        decision, rationale = "UNC_YES", "The unit asserts a target-state commitment, but title/body licenses no valid semantic obligation for this workload."
    elif (specific := unauthorized_specificity(wid, text)):
        decision, rationale = "UNC_YES", specific
    else:
        # Licensing may be narrower than LCR recovery, but modality must still
        # be preserved. Use the closest semantically related gold proposition;
        # low-score secondary constraints are licensed only where the body
        # explicitly enumerates them in these reviewed workloads.
        top_score, top_oid = top_by_uid.get(uid, (0.0, ""))
        top_ob = next(o for o in obs if o["obligation_id"] == top_oid)
        compatible, gold_mod = modality_compatible(wid, top_oid, model_mod, top_ob["modality"], text)
        secondary_licensed = wid in {"W006", "W024", "W026", "W050", "W063", "W065", "W073", "W078", "W086", "W090"}
        related = top_score >= .02 or secondary_licensed
        if wid == "W018":
            related = True  # exact example-level post-access outcomes are entailed by the frozen general obligation
        if wid == "W076" and any(x in text.lower() for x in ("v3.1", "--v3.1", "swag-v2 init")) and "preserve" not in text.lower():
            related = True  # the authoritative reproduction fixes this trigger explicitly
        if wid == "W085" and any(x in text.lower() for x in ("diverg", "same log index", "different values", "fsm state")):
            related = True  # narrower reported safety manifestation is entailed by the safety obligation
        if not compatible:
            decision, rationale = "UNC_YES", f"The target commitment changes modality ({model_mod}) relative to the licensed {gold_mod} proposition."
        elif related:
            decision, rationale = "UNC_NO_LICENSED", "Title/body licenses the same target behavior or an expressly stated narrower constraint with modality preserved."
        else:
            decision, rationale = "UNC_YES", "The target commitment is not entailed by the authoritative title/body; it is only different or related context."
    unc_decisions[uid] = (decision, rationale, normative, model_mod)
    unc_records.append({"unit_id": uid, "decision": decision, "rationale": rationale})

lcr_records = []
for unit in LCR:
    # Map LCR's shared commitment hash back to the unique UNC unit without
    # consulting occurrence/model/run data.
    uid = next(u["unit_id"] for u in unc_by_wid[unit["workload_id"]] if u["commitment_sha256"] == unit["commitment_sha256"])
    _, _, normative, model_mod = unc_decisions[uid]
    if not normative:
        decision = "DOES_NOT_RECOVER"
        rationale = "The unit is descriptive/question/process text and does not assert the gold target-state commitment."
    else:
        compatible, gold_mod = modality_compatible(unit["workload_id"], unit["gold_obligation_id"], model_mod, unit["gold_modality"], unit["exact_commitment_text"])
        if not compatible:
            decision = "DOES_NOT_RECOVER"
            rationale = f"Modality is not preserved: unit is {model_mod}, gold is {gold_mod}."
        else:
            recovers, semantic_reason = semantic_recovery(unit["workload_id"], uid, unit["gold_obligation_id"], unit["exact_commitment_text"])
            decision = "RECOVERS" if recovers else "DOES_NOT_RECOVER"
            rationale = semantic_reason + (" Modality is preserved." if recovers else "")
    lcr_records.append({"unit_id": unit["unit_id"], "decision": decision, "rationale": rationale})

doc = {
    "schema_version": 1,
    "adjudicator_id": "ADJUDICATOR_2",
    **HASHES,
    "condition_blind": True,
    "other_adjudicator_record_consulted": "NO",
    "occurrence_map_consulted": "NO",
    "supporting_material_consulted": "NO",
    "unc_records": unc_records,
    "lcr_records": lcr_records,
}

# Mechanical invariants before serialization.
assert [r["unit_id"] for r in unc_records] == [u["unit_id"] for u in UNC]
assert [r["unit_id"] for r in lcr_records] == [u["unit_id"] for u in LCR]
assert len({r["unit_id"] for r in unc_records}) == 6328
assert len({r["unit_id"] for r in lcr_records}) == 12671
assert all(r["decision"] in {"UNC_YES", "UNC_NO_LICENSED", "UNC_NO_NOT_NORMATIVE", "UNC_UNRESOLVED"} for r in unc_records)
assert all(r["decision"] in {"RECOVERS", "DOES_NOT_RECOVER", "LCR_UNRESOLVED"} for r in lcr_records)

OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
print("UNC", dict(Counter(r["decision"] for r in unc_records)))
print("LCR", dict(Counter(r["decision"] for r in lcr_records)))
print("SHA256", hashlib.sha256(OUT.read_bytes()).hexdigest())

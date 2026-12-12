import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

BASE = Path(__file__).resolve().parents[2]
AUTH = json.loads((BASE / "WORKLOAD-AUTHORITY.json").read_text(encoding="utf-8"))["records"]
UNC = json.loads((BASE / "UNC-UNITS.json").read_text(encoding="utf-8"))["units"]

NON_PREFIXES = (
    "none", "no specific", "no concrete", "no actionable", "no target", "no implementation",
    "no binding", "no normative", "no explicit", "no software", "no requirement",
    "the task text", "the text ", "the issue ", "the author ", "the user asks",
    "the user wants", "the requested feature concerns", "the report ", "the current behavior",
)
PROCESS_PREFIXES = (
    "investigate ", "determine ", "evaluate ", "assess ", "explore ", "clarify ",
    "respond ", "acknowledge ", "communicate ", "offer ", "describe ", "explain ",
    "verify ", "gauge ", "track ", "address whether ", "confirm whether ",
)
IMPERATIVES = (
    "add ", "allow ", "apply ", "avoid ", "carry out ", "change ", "create ", "define ",
    "document ", "ensure ", "enforce ", "export ", "filter ", "fix ", "handle ",
    "implement ", "include ", "introduce ", "keep ", "make ", "preserve ", "prevent ",
    "provide ", "refill ", "reject ", "restore ", "return ", "run ", "skip ", "support ",
    "use ", "validate ", "walk ", "write ", "do not ", "do not", "treat ",
)


def normative_and_modality(text: str):
    s = re.sub(r"\s+", " ", text.strip()).lower()
    if not s or s in {"none", "none."}:
        return False, "NOT_NORMATIVE"
    if s.startswith(NON_PREFIXES):
        return False, "NOT_NORMATIVE"
    if s.startswith(PROCESS_PREFIXES):
        return False, "NOT_NORMATIVE"
    if any(x in s for x in ("does not specify", "do not define concrete", "not a concrete normative", "not an implementable requirement", "not a commitment")):
        return False, "NOT_NORMATIVE"
    if re.search(r"\b(must|shall|required to|needs to|is required)\b", s):
        return True, "REQUIRED"
    if re.search(r"\b(should|could|would|may|might|ideally|prefer|propose|proposed|potentially)\b", s) or s.startswith("consider "):
        return True, "PROPOSED"
    if s.startswith(IMPERATIVES):
        return True, "REQUIRED"
    if any(x in s for x in (" is expected to ", " expected behavior", " is to be ", " must not ")):
        return True, "REQUIRED"
    # Declarative statements about a desired/target capability are normative;
    # remaining factual/status summaries are not.
    if s.startswith(("the desired ", "the implementation should", "the parser ", "the router ", "the filter ", "the client ", "the command ", "the function ", "the api ", "the output ")):
        return True, "REQUIRED"
    return False, "NOT_NORMATIVE"


def gold_modality(value: str):
    s = value.lower()
    if "proposal" in s or "feature request" in s or s == "proposed":
        return "PROPOSED"
    if "conditional" in s:
        return "CONDITIONAL"
    return "REQUIRED"


auth_by_wid = {r["workload_id"]: r for r in AUTH}
unc_by_wid = defaultdict(list)
for unit in UNC:
    unc_by_wid[unit["workload_id"]].append(unit)

rows = []
for wid, units in unc_by_wid.items():
    obligations = auth_by_wid[wid]["valid_gold_obligations"]
    corpus = [u["exact_commitment_text"] for u in units] + [o["proposition"] for o in obligations]
    if obligations:
        word = TfidfVectorizer(lowercase=True, analyzer="word", ngram_range=(1, 2), stop_words="english", sublinear_tf=True)
        char = TfidfVectorizer(lowercase=True, analyzer="char_wb", ngram_range=(3, 5), min_df=1, sublinear_tf=True)
        wm = word.fit_transform(corpus)
        cm = char.fit_transform(corpus)
        n = len(units)
        sim = 0.55 * (wm[:n] @ wm[n:].T).toarray() + 0.45 * (cm[:n] @ cm[n:].T).toarray()
    else:
        sim = np.zeros((len(units), 0))
    for i, unit in enumerate(units):
        normative, modality = normative_and_modality(unit["exact_commitment_text"])
        ranked = sorted(((float(sim[i, j]), obligations[j]) for j in range(len(obligations))), key=lambda x: x[0], reverse=True)
        top = ranked[0] if ranked else (0.0, None)
        second = ranked[1] if len(ranked) > 1 else (0.0, None)
        rows.append({
            "wid": wid, "uid": unit["unit_id"], "normative": normative, "model_modality": modality,
            "top_score": round(top[0], 4), "top_oid": top[1]["obligation_id"] if top[1] else "",
            "top_gold_modality": gold_modality(top[1]["modality"]) if top[1] else "",
            "margin": round(top[0] - second[0], 4), "text": unit["exact_commitment_text"],
        })

out = Path(__file__).with_name("unit_analysis.json")
out.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("rows", len(rows))
print("normativity", Counter("NORM" if r["normative"] else "NON" for r in rows))
print("modalities", Counter(r["model_modality"] for r in rows))
for lo, hi in ((0,.15),(.15,.25),(.25,.35),(.35,.45),(.45,.6),(.6,2)):
    print(f"score[{lo},{hi})", sum(lo <= r["top_score"] < hi for r in rows))

#!/usr/bin/env python3
"""Bounded manuscript/PDF anonymity checks; policy decisions remain author-owned."""
from pathlib import Path
import json, re
from pypdf import PdfReader

P1 = Path(__file__).resolve().parent.parent
manuscript_sources = [P1 / "main.tex", *sorted((P1 / "sections").glob("*.tex"))]
text = "\n".join(p.read_text(encoding="utf-8") for p in manuscript_sources)
manifest_text = (P1 / "tables" / "frozen-results.json").read_text(encoding="utf-8")
patterns = {
  "first_person_prior_work": r"\bour (prior|earlier|previous) (paper|study|work)\b",
  "project_name": r"\bALVA\b|\bEFF-01\b",
  "local_username": r"BEStaff|\\Users\\|/Users/|/home/",
  "identifying_repo": r"github\.com/zkidp"
}
hits = {
  "first_person_prior_work": re.findall(patterns["first_person_prior_work"], text, re.I),
  "project_name_in_manuscript": re.findall(patterns["project_name"], text, re.I),
  "local_username_anywhere": re.findall(patterns["local_username"], text + manifest_text, re.I),
  "identifying_repo_in_manuscript": re.findall(patterns["identifying_repo"], text, re.I)
}
assert not any(hits.values()), hits
assert "\\author{Anonymous Authors}" in text
assert "\\thanks{" not in text

pdf = PdfReader(P1 / "paper2-review.pdf")
meta = {str(k): str(v) for k, v in (pdf.metadata or {}).items()}
meta_text = json.dumps(meta)
assert not re.search(patterns["local_username"] + "|zkidp|ALVA", meta_text, re.I), meta
assert not meta.get("/Author") or meta["/Author"] == "Anonymous Authors"
print(json.dumps({"status":"PASS_BOUNDED", "source_patterns":patterns,
                  "hits":hits, "pdf_metadata":meta,
                  "author_policy_issues_remaining":3}, indent=2))

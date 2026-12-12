from __future__ import annotations
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any

class Lifecycle(str, Enum):
    ACTIVE_UNVERIFIED="ACTIVE_UNVERIFIED"; SATISFIED="SATISFIED"; VIOLATED="VIOLATED"; RETIRED="RETIRED"; UNKNOWN="UNKNOWN"
class Disposition(str, Enum):
    REUSABLE="REUSABLE"; STALE_REVERIFY="STALE_REVERIFY"; UNKNOWN="UNKNOWN"

@dataclass(frozen=True)
class SourceBinding:
    path: str; qualified_symbol: str; signature: str; mapping_status: str="RESOLVED"; mapping_basis: str="CURRENT_NAME"
@dataclass(frozen=True)
class Evidence:
    evidence_id: str; obligation_id: str; verifier_id: str; verifier_version_hash: str
    source_revision: str; dependency_fingerprint: str; result: str; evidence_sha256: str; order: int
@dataclass
class Obligation:
    obligation_id: str; obligation_class: str; authoritative_requirement_source: str; statement: str
    introduced_at_step: str; active_from_revision: str; lifecycle_state: str
    verifier_id: str; verifier_version_hash: str; current_binding: SourceBinding|None
    source_dependencies: list[str]; evidence_records: list[Evidence]=field(default_factory=list)
    current_evidence_disposition: str=Disposition.UNKNOWN.value; supersedes: list[str]=field(default_factory=list)
    superseded_by: str|None=None; retirement_step: str|None=None; retirement_reason: str|None=None
    history: list[dict[str,Any]]=field(default_factory=list)
    def json(self): return asdict(self)

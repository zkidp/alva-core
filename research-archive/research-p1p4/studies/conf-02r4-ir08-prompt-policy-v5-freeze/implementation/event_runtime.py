"""Host-observable CONF calibration event records and deterministic classifier."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

ALLOWED_EVENT_KEYS = {
    "provider_request", "accepted_mutation", "public_check", "public_verify",
    "support", "termination", "post_terminal_score", "infrastructure",
}
FORBIDDEN_KEYS = {"chain_of_thought", "reasoning", "hidden_reasoning"}


@dataclass
class RunState:
    max_requests: int
    max_total_tokens: int
    events: list[dict[str, Any]] = field(default_factory=list)
    requests: int = 0
    total_tokens: int = 0
    revisions: list[str] = field(default_factory=lambda: ["REVISION_000"])
    check_pass_seen: bool = False
    public_verify_pass_seen: bool = False
    current_check_revision: str | None = None
    current_check_pass: bool = False
    const_eligibility_ordinal: int | None = None
    behav_eligibility_ordinal: int | None = None
    support_generated: int = 0
    support_delivered: int = 0
    terminated: bool = False
    infrastructure_valid: bool = True
    post_terminal: dict[str, bool] | None = None
    terminal_reason: str | None = None
    provider_cost_telemetry_missing: bool = False

    def record(self, event: dict[str, Any]) -> None:
        if set(event) & FORBIDDEN_KEYS:
            raise ValueError("chain-of-thought fields are forbidden")
        kind = event.get("kind")
        if kind not in ALLOWED_EVENT_KEYS:
            raise ValueError(f"unknown event kind: {kind}")
        if self.terminated and kind not in {"post_terminal_score", "infrastructure"}:
            raise ValueError("non-scoring event after termination")
        self.events.append(dict(event))

    def provider_request(self, input_tokens: int, output_tokens: int) -> None:
        self.requests += 1
        self.total_tokens += input_tokens + output_tokens
        self.record({
            "kind": "provider_request", "ordinal": self.requests,
            "input_tokens": input_tokens, "output_tokens": output_tokens,
            "cumulative_total_tokens": self.total_tokens,
        })

    def accepted_mutation(self, before: str, after: str) -> None:
        if before != self.revisions[-1] or after == before:
            raise ValueError("invalid revision transition")
        self.revisions.append(after)
        self.record({"kind": "accepted_mutation", "before": before, "after": after})

    def prompt_rejected_request(self, usage: dict | None) -> None:
        """Count the attempted request without inventing missing provider usage."""
        self.requests += 1
        if usage is None:
            self.provider_cost_telemetry_missing = True
        else:
            self.total_tokens += usage['total_tokens']
        self.record({
            'kind': 'provider_request', 'ordinal': self.requests,
            'provider_disposition': 'PROMPT_POLICY_REJECTED',
            'input_tokens': usage['input_tokens'] if usage is not None else None,
            'output_tokens': usage['output_tokens'] if usage is not None else None,
            'total_tokens': usage['total_tokens'] if usage is not None else None,
            'cumulative_known_total_tokens': self.total_tokens,
            'cumulative_total_tokens': None if self.provider_cost_telemetry_missing else self.total_tokens,
            'provider_cost_telemetry_missing': self.provider_cost_telemetry_missing,
        })

    def check(self, revision: str, passed: bool, diagnostic_available: bool, *, source: str = "AUTO_POST_MUTATION", authoritative: bool = True) -> None:
        if revision != self.revisions[-1]:
            raise ValueError("stale check result")
        if source not in {"AUTO_POST_MUTATION", "MANUAL_TOOL"}:
            raise ValueError("unknown event source")
        if authoritative:
            self.check_pass_seen |= passed
            self.current_check_revision = revision
            self.current_check_pass = passed
        self.record({
            "kind": "public_check", "revision": revision, "status": "PASS" if passed else "FAIL",
            "diagnostic_available": diagnostic_available, "source": source, "authoritative": authoritative,
        })
        if authoritative and not passed and diagnostic_available and self.const_eligibility_ordinal is None:
            self.const_eligibility_ordinal = len(self.events)

    def public_verify(self, revision: str, passed: bool, evidence_available: bool, *, source: str = "AUTO_POST_MUTATION", authoritative: bool = True) -> None:
        if source not in {"AUTO_POST_MUTATION", "MANUAL_TOOL"}:
            raise ValueError("unknown event source")
        if (
            revision != self.revisions[-1] or self.current_check_revision != revision
            or not self.current_check_pass
        ):
            raise ValueError("public verifier lacks current check-pass state")
        if authoritative:
            self.public_verify_pass_seen |= passed
        self.record({
            "kind": "public_verify", "revision": revision, "status": "PASS" if passed else "FAIL",
            "evidence_available": evidence_available, "source": source, "authoritative": authoritative,
        })
        if authoritative and not passed and evidence_available and self.behav_eligibility_ordinal is None:
            self.behav_eligibility_ordinal = len(self.events)

    def support(self, generated: bool, delivered: bool, payload_bytes: int, payload_sha256: str) -> None:
        if delivered and not generated:
            raise ValueError("delivery without generation")
        self.support_generated += int(generated)
        self.support_delivered += int(delivered)
        if self.support_generated > 1 or self.support_delivered > 1:
            raise ValueError("more than one support payload")
        self.record({
            "kind": "support", "generated": generated, "delivered": delivered,
            "payload_bytes": payload_bytes, "payload_sha256": payload_sha256,
        })

    def headroom(self, eligibility_ordinal: int | None) -> dict[str, float | int | None]:
        if eligibility_ordinal is None:
            return {"eligibility_ordinal": None, "request_fraction": 0.0, "token_fraction": 0.0, "minimum": 0.0}
        request_fraction = max(0.0, (self.max_requests - self.requests) / self.max_requests)
        if self.provider_cost_telemetry_missing:
            return {'eligibility_ordinal': eligibility_ordinal, 'request_fraction': request_fraction,
                    'token_fraction': None, 'minimum': None}
        token_fraction = max(0.0, (self.max_total_tokens - self.total_tokens) / self.max_total_tokens)
        return {
            "eligibility_ordinal": eligibility_ordinal,
            "request_fraction": request_fraction,
            "token_fraction": token_fraction,
            "minimum": min(request_fraction, token_fraction),
        }

    def terminate(self, reason: str) -> None:
        self.record({"kind": "termination", "reason": reason})
        self.terminated = True
        self.terminal_reason = reason

    def score_post_terminal(self, hidden_acceptance: bool, regression: bool) -> None:
        if not self.terminated:
            raise ValueError("hidden scoring is post-terminal only")
        self.post_terminal = {"hidden_acceptance": hidden_acceptance, "regression": regression}
        self.record({"kind": "post_terminal_score", **self.post_terminal})

    def classify(self) -> str:
        if not self.terminated or self.post_terminal is None:
            raise ValueError("classification requires terminal scoring")
        if self.terminal_reason == 'PROVIDER_PROMPT_REJECTED':
            return 'OTHER_OPEN'
        if (
            self.check_pass_seen and self.public_verify_pass_seen
            and self.post_terminal["hidden_acceptance"] and self.post_terminal["regression"]
        ):
            return "END_TO_END_CORRECT"
        if not self.check_pass_seen:
            return "CONSTRUCTION_OPEN"
        if not self.public_verify_pass_seen:
            return "BEHAVIORAL_OPEN"
        return "OTHER_OPEN"

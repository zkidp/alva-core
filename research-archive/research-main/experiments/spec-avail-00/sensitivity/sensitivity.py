#!/usr/bin/env python3
"""SPEC-AVAIL-00 -- post-freeze sensitivity analysis.

POST-FREEZE. This script was written after the packet outcome was known. It
is a sensitivity analysis, not a preregistered hypothesis, and it does not
revise any frozen verdict. Nothing in `phase-*/` is read for anything except
the already-frozen coded field values transcribed below.

Every rule implemented here is transcribed from the frozen documents:

  CODING-TAXONOMY.md  : obligation -> bottleneck class
  DIAGNOSTIC-GATES.md : workload dominance, packet-level thresholds

The classification is a pure deterministic function of the coded fields.
Running this script under the frozen coding must reproduce the frozen result
(asserted at the bottom); the ablations then perturb exactly one input.

Usage:  python sensitivity.py
"""

# ---------------------------------------------------------------------------
# Frozen inputs, transcribed. Sources cited per block.
# ---------------------------------------------------------------------------

# phase-c/C1-SPECIFICATION-CODING.md -- "Adjudicable obligations, decisive
# fields" table, plus the closing line "W1-1, W5-1, W6-2 remain
# non-adjudicable."
ADJUDICABLE = {
    # obligation : machine_actionable_pre_T0
    "W2-1": "PARTIAL",
    "W3-1": "YES",
    "W3-2": "YES",
    "W4-1": "YES",
    "W4-2": "PARTIAL",
    "W5-2": "PARTIAL",
    "W6-1": "PARTIAL",
}

NON_ADJUDICABLE = ["W1-1", "W5-1", "W6-2"]  # SOURCE_AMBIGUOUS

# phase-c/C2-CHECKER-CODING.md -- all seven NO/NO against baseline cd73ae8.
VISIBLE = {o: "NO" for o in ADJUDICABLE}
RELATION = {o: "NO" for o in ADJUDICABLE}

# One workload per domain (phase-a-v2/PHASE-A-V2-FINAL-SELECTION.md).
WORKLOADS = ["W1", "W2", "W3", "W4", "W5", "W6"]
DOMAIN_OF = {w: w for w in WORKLOADS}


def workload_of(obligation):
    return obligation.split("-")[0]


# ---------------------------------------------------------------------------
# CODING-TAXONOMY.md -- bottleneck coding (mutually distinct)
# ---------------------------------------------------------------------------

def classify(actionable, visible, relation):
    """Frozen taxonomy. PARTIAL on a decisive field -> PARTIAL_UNRESOLVED,
    which by construction enters no positive numerator."""
    if actionable == "PARTIAL" or visible == "PARTIAL" or relation == "PARTIAL":
        return "PARTIAL_UNRESOLVED"
    if actionable == "NO":
        return "AVAILABILITY_BLOCKED"
    if visible == "NO":
        return "INGESTION_BLOCKED"
    if relation == "NO":
        return "CHECKING_CAPABILITY_BLOCKED"
    return "CURRENTLY_SUPPORTED"


POSITIVE_CLASSES = [
    "AVAILABILITY_BLOCKED",
    "INGESTION_BLOCKED",
    "CHECKING_CAPABILITY_BLOCKED",
]

DOMINANT_NAME = {
    "AVAILABILITY_BLOCKED": "AVAILABILITY_DOMINANT",
    "INGESTION_BLOCKED": "INGESTION_DOMINANT",
    "CHECKING_CAPABILITY_BLOCKED": "CHECKING_DOMINANT",
}

PACKET_NAME = {
    "AVAILABILITY_DOMINANT": "SPECIFICATION_AVAILABILITY_DOMINANT",
    "INGESTION_DOMINANT": "SPECIFICATION_INGESTION_DOMINANT",
    "CHECKING_DOMINANT": "CHECKING_CAPABILITY_DOMINANT",
}


# ---------------------------------------------------------------------------
# DIAGNOSTIC-GATES.md -- per-workload diagnosis
# ---------------------------------------------------------------------------

def diagnose_workload(classes):
    """`classes` = bottleneck classes of this workload's currently-uncovered
    adjudicable obligations. Strict majority (> 0.5 * n) is required."""
    if not classes:
        return "NON_CODEABLE"
    n = len(classes)
    for cls in POSITIVE_CLASSES:
        if classes.count(cls) > 0.5 * n:
            return DOMINANT_NAME[cls]
    return "MIXED"


def packet_outcome(diagnoses, threshold=4, min_domains=3):
    """DIAGNOSTIC-GATES.md packet-level thresholds. `diagnoses` maps workload
    to its diagnosis. Returns (outcome, detail)."""
    codeable = [w for w, d in diagnoses.items() if d != "NON_CODEABLE"]
    if len(codeable) < threshold:
        return "INSUFFICIENT_EVIDENCE", {"codeable": len(codeable)}

    detail = {"codeable": len(codeable)}
    for dom, packet in PACKET_NAME.items():
        hits = [w for w, d in diagnoses.items() if d == dom]
        domains = {DOMAIN_OF[w] for w in hits}
        detail[dom] = (len(hits), len(domains))
        if len(hits) >= threshold and len(domains) >= min_domains:
            return packet, detail
    return "MIXED", detail


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

def run(actionable_map, workloads=None, threshold=4):
    workloads = workloads or WORKLOADS
    obligations = {o: a for o, a in actionable_map.items()
                   if workload_of(o) in workloads}

    per_obligation = {
        o: classify(a, VISIBLE[o], RELATION[o])
        for o, a in obligations.items()
    }

    diagnoses = {}
    for w in workloads:
        cls = [c for o, c in per_obligation.items() if workload_of(o) == w]
        diagnoses[w] = diagnose_workload(cls)

    outcome, detail = packet_outcome(diagnoses, threshold=threshold)

    n_ambiguous = len([o for o in NON_ADJUDICABLE
                       if workload_of(o) in workloads])
    n_partial = list(per_obligation.values()).count("PARTIAL_UNRESOLVED")
    n_total = len(obligations) + n_ambiguous

    return {
        "per_obligation": per_obligation,
        "diagnoses": diagnoses,
        "outcome": outcome,
        "detail": detail,
        "unplaceable": n_ambiguous + n_partial,
        "total": n_total,
        "ambiguous": n_ambiguous,
        "partial": n_partial,
    }


def collapse(mapping, to):
    return {o: (to if a == "PARTIAL" else a) for o, a in mapping.items()}


def show(label, r):
    print(f"  {label:<34} {r['outcome']:<34} "
          f"unplaceable {r['unplaceable']}/{r['total']} "
          f"({r['ambiguous']} ambiguous + {r['partial']} partial)")


if __name__ == "__main__":
    frozen = run(ADJUDICABLE)

    print("=" * 92)
    print("FROZEN CODING (reproduction check)")
    print("=" * 92)
    for o in sorted(frozen["per_obligation"]):
        print(f"  {o}  actionable={ADJUDICABLE[o]:<8} "
              f"-> {frozen['per_obligation'][o]}")
    print()
    for w in WORKLOADS:
        print(f"  {w}  {frozen['diagnoses'][w]}")
    print(f"\n  packet outcome: {frozen['outcome']}")
    print(f"  unplaceable: {frozen['unplaceable']}/{frozen['total']}")

    # Fail-closed: the frozen result must reproduce exactly.
    assert frozen["outcome"] == "MIXED", frozen["outcome"]
    assert frozen["unplaceable"] == 7 and frozen["total"] == 10
    assert frozen["diagnoses"]["W3"] == "INGESTION_DOMINANT"
    assert frozen["diagnoses"]["W1"] == "NON_CODEABLE"
    assert list(frozen["per_obligation"].values()).count(
        "INGESTION_BLOCKED") == 3
    print("\n  [OK] frozen result reproduced")

    print()
    print("=" * 92)
    print("ABLATION 1 -- collapsing the ternary actionability coding")
    print("=" * 92)
    ab_yes = run(collapse(ADJUDICABLE, "YES"))
    ab_no = run(collapse(ADJUDICABLE, "NO"))
    show("proposed (ternary)", frozen)
    show("PARTIAL -> YES", ab_yes)
    show("PARTIAL -> NO", ab_no)

    print()
    print("=" * 92)
    print("ABLATION 2 -- packet threshold (frozen value is 4 of 6)")
    print("=" * 92)
    for t in (3, 4, 5):
        print(f"  threshold {t}/6")
        show("    ternary", run(ADJUDICABLE, threshold=t))
        show("    PARTIAL -> YES", run(collapse(ADJUDICABLE, "YES"), threshold=t))
        show("    PARTIAL -> NO", run(collapse(ADJUDICABLE, "NO"), threshold=t))

    print()
    print("=" * 92)
    print("ABLATION 3 -- leave one workload out (threshold held at 4)")
    print("=" * 92)
    for drop in WORKLOADS:
        kept = [w for w in WORKLOADS if w != drop]
        r = run(ADJUDICABLE, workloads=kept)
        ry = run(collapse(ADJUDICABLE, "YES"), workloads=kept)
        print(f"  drop {drop}   ternary -> {r['outcome']:<34}"
              f"PARTIAL->YES -> {ry['outcome']}")

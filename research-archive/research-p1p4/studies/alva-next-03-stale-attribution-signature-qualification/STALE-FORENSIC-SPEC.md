# Stale forensic specification

Primary classes are assigned from raw function-call arguments and host results:

- `HARNESS_REVISION_BINDING_DEFECT`: the runner itself supplied an obsolete value.
- `HOST_SIDE_REVISION_DRIFT`: host-only activity advanced authoritative state.
- `TASK_MATERIALIZATION_REVISION_DEFECT`: initial task revision disagreed with its tree.
- `TOOL_PROTOCOL_ENCODING_DEFECT`: a non-canonical revision argument passed the schema/envelope and was misreported as a stale conflict.
- `AGENT_REUSED_OBSOLETE_REVISION`: a canonical revision previously visible to the agent was reused after state advanced.
- `GENUINE_MULTI_EDIT_STALE_WRITE`: a canonical old revision was used during a multi-edit sequence.
- `EXPECTED_STALE_SAFETY_REJECTION`: an intentionally old canonical revision was correctly rejected.
- `UNKNOWN_STALE_CAUSE`: the trace cannot distinguish the above.

Canonical revisions are exactly 64 lowercase hexadecimal characters. The last
host-visible revision is reconstructed only from earlier tool results. No
chain-of-thought or psychological explanation is used.


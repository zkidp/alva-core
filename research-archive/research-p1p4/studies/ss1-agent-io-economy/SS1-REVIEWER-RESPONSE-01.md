# SS1 Reviewer Response 01

Status: `NARROW_REVISION_COMPLETE_PENDING_REVIEWER_RECHECK`

## Closed items

1. **Token effect role.** Ten percent is now the SESOI and minimum worthwhile
   reduction. Token PASS requires the one-sided 96% upper bound for the paired
   log ratio below `log(0.90)`. The design alternative is 20%; 15% remains a
   lower-effect sensitivity.
2. **Correctness margin utility.** A separate utility document grounds 0.075 as
   the maximum tolerable loss for a human-supervised developer-preview economy
   treatment, independently of the simulated power crossing.
3. **Provider token definition.** The primary uses provider-reported total
   exactly when available. Reasoning is recorded as a subset/detail and never
   added twice. Constructed totals require frozen mutually exclusive fields.
4. **Primary size.** The primary nominal alpha is 0.04. A separate 50,000-study
   boundary simulation produced correctness rejection 0.04110 and token-SESOI
   rejection 0.04172, both below the 0.05 admission cap.
5. **Mutation-rejection safety.** Safety failure now requires the one-sided 95%
   lower confidence bound for `rate_C - rate_V` to exceed 0.05. The former
   upper-bound/zero formulation is removed.
6. **Incident ceiling.** The formal denominator is 720 calls; incident reserve
   is 24 append-only calls. Smoke + pilot + formal + incident calls have an
   absolute ceiling of 820, enforced before call 821.

## Resulting design change

Because SESOI and alpha corrections reduce power, the formal target increases
from 104 to 120 tasks and from 624 to 720 formal sessions. At the design
alternative, simulated correctness power is 0.8416, token power is 0.9996, and
joint power is 0.8270–0.8378. At a 15% token reduction, joint power is only
0.6550–0.6652 and remains visible in the power report.

No model was called. No task was authored. No Substrate V1 behavior, E4/E5
evidence, schedule, or formal execution artifact was changed or created.

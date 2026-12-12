"""Task-independent trial of a conventional design-by-contract library."""

import icontract


@icontract.require(lambda low, high: low <= high)
@icontract.ensure(lambda result, low, high: low <= result <= high)
def clamp(value: int, low: int, high: int) -> int:
    return min(max(value, low), high)


assert clamp(5, 0, 10) == 5
try:
    clamp(5, 10, 0)
except icontract.ViolationError:
    print("PRECONDITION_REJECTED")
else:
    raise AssertionError("expected contract rejection")

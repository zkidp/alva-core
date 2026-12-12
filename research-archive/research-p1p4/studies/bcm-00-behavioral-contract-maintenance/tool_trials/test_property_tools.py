"""Small, task-independent trials of conventional executable specifications."""

from hypothesis import given, strategies as st


def clamp(value: int, low: int, high: int) -> int:
    return min(max(value, low), high)


def test_example_contract() -> None:
    assert clamp(5, 0, 10) == 5
    assert clamp(-1, 0, 10) == 0


@given(st.integers(), st.integers(), st.integers())
def test_property_contract(value: int, a: int, b: int) -> None:
    low, high = sorted((a, b))
    result = clamp(value, low, high)
    assert low <= result <= high

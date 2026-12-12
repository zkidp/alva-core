"""Public wrapper: only public descriptor and model-visible source tree."""
from contract_engine import run_cases
def verify(tree, descriptor): return run_cases(tree, descriptor)

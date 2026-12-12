"""Host-only post-terminal scorer over private executable descriptors."""
from contract_engine import run_cases
def score(tree, hidden, regression, *, terminal):
    if not terminal: raise ValueError('hidden scoring is post-terminal only')
    return {'hidden_acceptance':run_cases(tree,hidden),'regression':run_cases(tree,regression)}

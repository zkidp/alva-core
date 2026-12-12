"""Frozen lexical action accounting; overlapping flags, not inferred intent."""
import re

PATTERNS={
    'mutation_like_actions':r'(?:\b(?:apply_patch|tee|touch|mkdir|rm|mv|cp)\b|\bsed\s+[^\n]*-[^\s]*i|(?<![<>=])>{1,2}(?![=>])|\bwrite_(?:text|bytes)\s*\(|\.write\s*\(|\bgit\s+(?:apply|checkout|reset|add|commit)\b)',
    'test_check_actions':r'(?:\bpytest\b|\bunittest\b|\btox\b|\bpython\S*\s+-m\s+(?:compileall|py_compile)|\bmanage\.py\s+(?:test|check)|\bruntests\.py\b)',
    'git_inspections':r'\bgit\s+(?:status|diff|show|log)\b',
}

def action_counts(actions):
    commands=[a['action'].get('command','') for a in actions]
    return {name:sum(bool(re.search(pattern,c)) for c in commands) for name,pattern in PATTERNS.items()}

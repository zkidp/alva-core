# Semantic fact equivalence

`semantic_facts` deterministically canonicalizes every structured-slice field into sorted `{kind,key,value}` atoms. FACTS_TEXT renders exactly those atoms as neutral lines. STRUCTURED_SLICE renders the source object and embeds the SHA-256 of the same atoms.

Qualification re-derives atoms from the structured object and requires both arm derivations to equal the frozen canonical fact hash. Byte and provider-token differences remain costs; equivalence is about semantic fact atoms, not byte identity.

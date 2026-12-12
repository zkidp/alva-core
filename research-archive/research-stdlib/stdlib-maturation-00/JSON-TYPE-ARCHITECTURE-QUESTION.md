# JSON-TYPE-ARCHITECTURE-QUESTION

```text
status: NOT YET FROZEN
blocks: merge of feat/stdlib-json-v1 to main
```

## The question

The first stdlib slice added `Prim::Json` to the language core. The question
is whether future stdlib domain values — regex, URL, DateTime, UUID, HTTP
request, DB value, … — should each become a new `Prim`, or whether ALVA needs
a generic **opaque / foreign nominal type** bridge instead.

## Option A — `Prim::Json` (implemented spike)

```text
pros:  direct; type checker/codegen/AIR see one uniform prim; fastest path
cons:  every new domain type fattens the core (Prim::Regex, Prim::Url, …);
       core must learn domain semantics it should not own;
       conflicts with the small-core direction the evidence line defends
```

## Option B — generic opaque/foreign nominal type

```text
(extern-type Json (rust "serde_json::Value"))

alva.std.json.parse  : string -> result<Json, string>
alva.std.regex.Regex
alva.std.url.Url
alva.std.time.DateTime
```

```text
pros:  one generic core-facing contract; domain semantics stay in adapter/
       module; AIR still sees type_identity / module_identity / semantic
       signature; AEP/manifest still discover the typed surface; core stays
       small; mirrors the EvidenceRecord pattern (generic binding/provenance/
       routing, typed payload held by adapter)
cons:  more design work now; type equality/identity rules and AIR storage
       need a stable nominal identity scheme
```

## Decision

```text
NOT YET FROZEN
```

This record exists so the provisional status of `Prim::Json` is not
forgotten: the first stdlib module must not silently lock the architecture
for the next few dozen modules.

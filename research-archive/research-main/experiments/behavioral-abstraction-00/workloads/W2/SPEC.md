# W2 — Invoice Line-Item Normalizer

Domain specification only. This document defines what a correct program must
do; it says nothing about how any language should implement it.

## Task objective

Given heterogeneous raw invoice line items, produce canonical line records
and a list of rejected items with reasons. Normalization covers unit
synonyms, currency codes, quantity parsing, price rounding, and name
cleaning.

## Inputs and types

```text
items: list of raw line items
  id         : string (non-empty, unique within input)
  name       : string
  quantity   : string (numeric: integer or decimal, >= 0)
  unit       : string
  unit_price : string (decimal with 0-2 fractional digits)
  currency   : string
```

## Outputs and types

```text
{
  canonical: [ { id, name, quantity: number, unit, unit_price_cents: integer,
                 currency, total_cents: integer } ],
  rejected : [ { id, reason } ]
}
```

## Deterministic semantics (rules)

```text
R1  Unit normalization (exact match after trimming/lowercasing the raw
    unit; synonyms are NOT applied beyond this table):
      kg, kilogram, kilograms -> kg
      g, gram, grams          -> g
      l, liter, liters        -> l
      ml, milliliter          -> ml
      pcs, pc, piece, pieces  -> pcs
      box, boxes              -> box
    Any other unit -> rejected "unknown_unit".
R2  Currency normalization (case-insensitive; symbol synonyms accepted):
      usd, us$, $  -> USD
      eur          -> EUR
      gbp, £       -> GBP
    Any other currency -> rejected "unknown_currency".
R3  Quantity parse: trim; must be a decimal number (integer or decimal);
    quantity >= 0. Negative or unparseable -> rejected "invalid_quantity".
    Quantity is kept as a number (fractional part allowed).
R4  Unit price parse: trim; must be a decimal with at most 2 fractional
    digits. Otherwise -> rejected "invalid_unit_price".
    unit_price_cents = round_half_up(price * 100).
R5  total_cents = round_half_up(quantity * unit_price_cents).
    round_half_up(x) rounds half away from zero.
R6  Name cleaning: trim leading/trailing whitespace and collapse internal
    runs of whitespace to a single space. Empty after cleaning ->
    rejected "empty_name".
R7  A raw item is rejected on the FIRST failed rule in the order
    R6, R3, R4, R2, R1 (name, quantity, price, currency, unit).
R8  Empty items list -> canonical [] and rejected [].
R9  Every input id appears exactly once across canonical and rejected.
R10 Deterministic: identical input always produces identical output.
R11 Within `canonical` and `rejected`, records preserve their relative
    order from the input `items` list.
```

## Invariants

```text
I1  Partition: every input item is in exactly one of canonical / rejected.
I2  canonical ids preserve the original id; name/unit/currency are cleaned
    or canonicalized; quantity, unit_price_cents, total_cents are numeric.
I3  No acceptance case depends on implementation details; all expected
    values derive from R1-R9.
```

## Examples

```text
items: [{id:"1", name:"Steel rod", quantity:"2", unit:"kg",
         unit_price:"1.25", currency:"usd"}]
=> canonical: [{id:"1", name:"Steel rod", quantity:2, unit:"kg",
                unit_price_cents:125, currency:"USD", total_cents:250}]
   rejected: []
```

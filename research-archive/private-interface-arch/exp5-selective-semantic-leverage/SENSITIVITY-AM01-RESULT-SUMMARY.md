# P0-22 sensitivity execution result summary (Amendment-01)

> Date: 2026-08-31
> Status: **EXECUTION COMPLETE — FOR PROTOCOL-OWNER REVIEW**
> Binding: config `ca7b93c2...`, authorization `6ecddff`, selected N 120/48

## 1. Execution

```text
216 scenarios, all terminal
OK         = 138
INFEASIBLE =  78
phase      = sensitivity
config     = ca7b93c2...
selected   = 120 applicable / 48 neutral
```

## 2. Layer fragility summary

Point estimates are shown as min-max over feasible (OK) rows in the layer.

```text
layer     total  OK   INFEAS  detection      H1            breadth
high-het   72    54    18    0.000-1.000   0.000-1.000   0.071-1.000
rotated    48    24    24    0.994-1.000   0.512-0.952   0.880-0.994
icc        24    24     0    0.971-1.000   0.510-0.991   0.830-1.000
harm       18    12     6    0.990-0.997   0.512-0.522   0.518-0.528
asym       18    18     0    0.990-1.000   0.510-0.524   0.890-0.995
ceiling    36     6    30    1.000-1.000   0.516-0.993   0.948-1.000
```

## 3. Fragility observations

These are descriptive disclosures, not design re-selection. The frozen
N=120/48 is unchanged.

1. **harm layer** is the clearest fragility: the one-family -0.10 harm
   scenario keeps H1 around .51-.52 and breadth around .52 regardless of
   baseline/heterogeneity. This is expected for a harm-bearing design
   (breadth requires two families >= +.10 while one family is harmed), but it
   means the design is not robust to family-level harm near the -0.10
   boundary. It does not violate the core rule (harm scenarios are
   sensitivity-only).
2. **asym layer** shows H1 ~.51-.52 with breadth ~.89-.99: detection stays
   high but the asymmetric allocation lowers joint H1 because the +.05 family
   rarely reaches the practical threshold. Again sensitivity-only.
3. **rotated / icc / ceiling** keep H1 mostly >= .51 with breadth >= .83;
   ceiling at baseline .80 has 30/36 INFEASIBLE (structural probability
   support), consistent with the DGP.
4. **high-het** contains the widest spread (detection 0.000-1.000), including
   some near-zero rows under high stress; those are reported, not clipped.

## 4. No design change

```text
applicable = 120  FROZEN (unchanged)
neutral    =  48  FROZEN (unchanged)
core rule  =      unchanged
```

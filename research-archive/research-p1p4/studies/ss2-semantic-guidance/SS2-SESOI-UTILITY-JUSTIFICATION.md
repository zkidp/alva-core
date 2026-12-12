# SS2 Five-Point SESOI Utility Justification

Repair closure is not a free formatting change. It adds compiler analysis,
payload surface, provenance checks, maintenance burden, and the risk of noisy
or stale guidance. A correctness gain must therefore be large enough to justify
shipping and maintaining a new information product.

- Two percentage points is potentially useful evidence for future work, but
  means only about one additional successful task per fifty. In the scoped
  developer-preview setting it is too small to justify the added compiler and
  governance surface as the headline deployment benefit.
- Five percentage points means roughly one additional successful coordinated
  task per twenty. That is the minimum gain considered operationally material
  enough to justify serious deployment consideration.
- Ten percentage points would be clearly valuable, but setting it as the
  minimum would discard a practically meaningful five-to-nine-point benefit.

Therefore `Delta_R > 0.05` is the success-bearing threshold. This choice is a
scientific-utility judgment made before task authoring and independently of the
power curve. The 15-point simulation alternative is not the SESOI and does not
change the PASS boundary.

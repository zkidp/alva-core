# RR-01-I1 Incident 02

The amended schema was accepted and slot 001 received five complete provider responses. After the dialogue, the frozen runner attempted to evaluate `witness_holds(...)`, but `run_slot.py` had not imported that symbol. The resulting `NameError` occurred before `summary.json` and scientific terminalization. This is a reproducible common host defect, not a model/task failure. The raw attempt is preserved; it was not retried or replaced, slots 002–048 were not started, and no scientific effect was inspected.

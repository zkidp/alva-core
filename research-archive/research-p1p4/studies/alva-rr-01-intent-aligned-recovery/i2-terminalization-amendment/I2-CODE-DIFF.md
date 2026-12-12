# I2 Code Delta

The operative change is exactly `entry.runner.witness_holds = i2.witness_holds` in the additive I2 wrapper. The I1 wrapper and frozen runner remain unmodified. The bound function is the same `witness_holds` implementation already used by the frozen Host/public evaluator. The assignment only makes that symbol available after the model/tool loop when the frozen terminalization block executes.

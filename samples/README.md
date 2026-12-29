# Decision Lab

A dependency-free .NET 8 console exercise in [action ranking](Decision.cs) and [sequence prediction](DodgeHistory.cs). Use the commands in the [root README](../README.md) from the project root. The console test runner returns nonzero for any failed observation. See [checks](../tests/Checks.cs).

The [fixture](Program.cs) supplies two valid skills, one unavailable charge, twelve synthetic terminal rewards and fourteen alternating dodges. Its output illustrates why a small utility gap can matter.

```text
Controlled fixture | synthetic inputs | level 5 weights
Without experience: Sweep
Slam   utility 0.950   Q contribution 0.160   score 1.110
Sweep  utility 1.000   Q contribution 0.000   score 1.000
Before dodge 15: Left, confidence 89.3 %
```

The sample uses the level 5 update constants, a confidence-weighted local estimate and the four-category smoothing formula. The caller supplies feasibility, a numeric state and any prediction bonus. It omits the global skill prior, geometry, exploration, timed forecast expiry, sliding window, JSON and Unity components. Each history instance represents one target. BeginMatch clears recent context. Training counts remain until the instance is discarded. Use frozen observations to advance context without training.

The checks exercise masked bootstrapping with negative valid values, terminal updates, frozen learning, eligibility, sparse experience, backoff and cross-match boundaries. These fixtures cannot measure the Unity player's combat performance.

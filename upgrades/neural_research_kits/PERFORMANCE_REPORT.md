# Neural Upgrade Performance Report - B01_Zero_Drift_Surrogate_Engine

Host-local microbenchmark of the exact 2-state Q31 affine evaluation workload used by the
B01/B02 reference core. Only correctness (bit-exact parity) is part of stable upgrade results;
timings below are informational and can vary with host load.

- Workload source: `fixture_digest_derived_vectors`
- Vectors: 20 (fixture parity vectors: 20)
- Evaluations per trial: 30000 x 3 trials (median reported)
- Python: 3.15.2 on Windows-11-10.0.26300-SP0

| Evaluator | Median seconds | Evaluations/sec | Speedup vs baseline | Bit-exact parity |
|---|---:|---:|---:|---|
| Baseline generic term-loop evaluator | 0.042999 | 697689.0 | 1.000x | yes (20/20) |
| Compiled straight-line evaluator (uncached) | 0.019103 | 1570425.7 | 2.251x | yes (20/20) |
| Compiled evaluator + memo cache | 0.004345 | 6904646.8 | 9.896x | yes (20/20) |

The memo cache used at most 20 entries for the 20 distinct workload vectors; uncached compiled
speedup reflects specialization (loop/term-dispatch removal) and cached speedup reflects repeated
fixture-pattern reuse. These are host-local Python reference measurements; no native or hardware
acceleration is claimed.

# Neural Research Kit Upgrade - B01_Zero_Drift_Surrogate_Engine

Applied all 12 supplied neural research kits to this build location as an additive,
deterministic, offline upgrade layer. Original build files are unchanged.

## Summary

- Kit status: **12/12 PASS**
- Original files verified: **213** (mismatches: 0, missing: 0)
- Vendor files verified: **59/59**
- Affine evaluator parity: **20/20 bit-exact**
- Measured speedup (host-local): compiled **2.251x**, memoized **9.896x**

## Kits

| Kit | Experiment | Status | Checks | Capability |
|---|---|---|---:|---|
| K01_Formula_Neural | Experiment-02 | PASS | 4 | Exact integer polynomial compilation to square/linear neural arithmetic |
| K02_Sentence_Network | Experiment-03 | PASS | 7 | Sentence parsing, classification and committed transition memory |
| K03_Event_Memory | Experiment-05 | PASS | 2 | Learned event circuits and reversible/gated event application |
| K04_Neural_Memory_Discovery | Experiment-07 | PASS | 3 | Compiled memory-question circuit with exact historical scan parity |
| K05_Neural_Memory | Neural-Memory | PASS | 4 | Rank-limited recurrent memory with read/write association recall |
| K06_Question_Circuit | Experiment-08 | PASS | 5 | Question route selection and calibrated reader network evaluation |
| K07_Neural_Action | Experiment-09 | PASS | 4 | Board action parsing, learned action evaluation and teacher parity |
| K08_Neural_Connection | Experiment-10 | PASS | 8 | Compiled connection graph evaluation with scene-teacher parity |
| K09_Memory_Growth | Experiment-11 | PASS | 11 | Recurrent memory-growth graph and shared-transfer evaluation |
| K10_Neural_Variable | Experiment-13 | PASS | 8 | Induced-variable runtime evaluation across six learned graph variants |
| K11_Active_Neural | Experiment-12 | PASS | 8 | Active experiment selection, bounded audit model compilation and circuit runs |
| K12_Ownership_Neural | Experiment-14 | PASS | 5 | Ownership-language binding, operator analysis and owner inference |

## Files

- `upgrades/neural_research_kits/README.md` - upgrade layer guide
- `upgrades/neural_research_kits/ABILITY_REPORT.md` - per-kit applied evidence
- `upgrades/neural_research_kits/PERFORMANCE_REPORT.md` - benchmark methodology and results
- `upgrades/neural_research_kits/kit_application.json` - full per-kit witnesses and outputs
- `upgrades/neural_research_kits/upgrade_results.json` - stable correctness/integrity results
- `upgrades/neural_research_kits/performance_report.json` - host timing measurements
- `upgrades/neural_research_kits/vendor/` - vendored kit runtimes, data and provenance manifest
- `SHA256SUMS_NEURAL_UPGRADE.txt` - checksums for all added files (original `SHA256SUMS.txt` untouched)

Honest scope: bounded deterministic offline neural-circuit kits plus a bit-exact Python affine-law
specialization/memoization layer. No native/hardware acceleration or new gate compliance is claimed;
the original build's honest gates, 0 satisfied cards, and PRODUCTION HOLD remain unchanged.

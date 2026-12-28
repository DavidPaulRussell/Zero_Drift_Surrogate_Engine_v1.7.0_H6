# Repository Integration Matrix - B01_Zero_Drift_Surrogate_Engine

- Package version: `1.7.0` / release line `v1.7.0-neural-kits-hardened` / hardening revision `H6`
- Build profile: `B01` / fixture schema `build_specific_records` / 18 fixture records
- Sidecar payload: `upgrades/neural_research_kits/` (untouched canonical evidence)
- Default policy: all kit hooks are optional and opt-in; the original build path remains default.
- Original files, gates, 0-satisfied-card status and PRODUCTION HOLD remain unchanged.

## Kit mapping

| Build | Kit | Experiment | Integrated module | Entry point | Default | Test | Evidence |
|---|---|---|---|---|---|---|---|
| `B01_Zero_Drift_Surrogate_Engine` | K01_Formula_Neural | Experiment-02 | `upgrades/neural_research_kits/vendor/K01_Formula_Neural` | `neural_research_kits.apply_all` / kit adapter | optional | `tests/test_neural_kits.py::test_node_adapter_all_kits_pass` | `upgrades/neural_research_kits/kit_application.json` |
| `B01_Zero_Drift_Surrogate_Engine` | K02_Sentence_Network | Experiment-03 | `upgrades/neural_research_kits/vendor/K02_Sentence_Network` | `neural_research_kits.apply_all` / kit adapter | optional | `tests/test_neural_kits.py::test_node_adapter_all_kits_pass` | `upgrades/neural_research_kits/kit_application.json` |
| `B01_Zero_Drift_Surrogate_Engine` | K03_Event_Memory | Experiment-05 | `upgrades/neural_research_kits/vendor/K03_Event_Memory` | `neural_research_kits.apply_all` / kit adapter | optional | `tests/test_neural_kits.py::test_node_adapter_all_kits_pass` | `upgrades/neural_research_kits/kit_application.json` |
| `B01_Zero_Drift_Surrogate_Engine` | K04_Neural_Memory_Discovery | Experiment-07 | `upgrades/neural_research_kits/vendor/K04_Neural_Memory_Discovery` | `neural_research_kits.apply_all` / kit adapter | optional | `tests/test_neural_kits.py::test_node_adapter_all_kits_pass` | `upgrades/neural_research_kits/kit_application.json` |
| `B01_Zero_Drift_Surrogate_Engine` | K05_Neural_Memory | Neural-Memory | `upgrades/neural_research_kits/vendor/K05_Neural_Memory` | `neural_research_kits.apply_all` / kit adapter | optional | `tests/test_neural_kits.py::test_node_adapter_all_kits_pass` | `upgrades/neural_research_kits/kit_application.json` |
| `B01_Zero_Drift_Surrogate_Engine` | K06_Question_Circuit | Experiment-08 | `upgrades/neural_research_kits/vendor/K06_Question_Circuit` | `neural_research_kits.apply_all` / kit adapter | optional | `tests/test_neural_kits.py::test_node_adapter_all_kits_pass` | `upgrades/neural_research_kits/kit_application.json` |
| `B01_Zero_Drift_Surrogate_Engine` | K07_Neural_Action | Experiment-09 | `upgrades/neural_research_kits/vendor/K07_Neural_Action` | `neural_research_kits.apply_all` / kit adapter | optional | `tests/test_neural_kits.py::test_node_adapter_all_kits_pass` | `upgrades/neural_research_kits/kit_application.json` |
| `B01_Zero_Drift_Surrogate_Engine` | K08_Neural_Connection | Experiment-10 | `upgrades/neural_research_kits/vendor/K08_Neural_Connection` | `neural_research_kits.apply_all` / kit adapter | optional | `tests/test_neural_kits.py::test_node_adapter_all_kits_pass` | `upgrades/neural_research_kits/kit_application.json` |
| `B01_Zero_Drift_Surrogate_Engine` | K09_Memory_Growth | Experiment-11 | `upgrades/neural_research_kits/vendor/K09_Memory_Growth` | `neural_research_kits.apply_all` / kit adapter | optional | `tests/test_neural_kits.py::test_node_adapter_all_kits_pass` | `upgrades/neural_research_kits/kit_application.json` |
| `B01_Zero_Drift_Surrogate_Engine` | K10_Neural_Variable | Experiment-13 | `upgrades/neural_research_kits/vendor/K10_Neural_Variable` | `neural_research_kits.apply_all` / kit adapter | optional | `tests/test_neural_kits.py::test_node_adapter_all_kits_pass` | `upgrades/neural_research_kits/kit_application.json` |
| `B01_Zero_Drift_Surrogate_Engine` | K11_Active_Neural | Experiment-12 | `upgrades/neural_research_kits/vendor/K11_Active_Neural` | `neural_research_kits.apply_all` / kit adapter | optional | `tests/test_neural_kits.py::test_node_adapter_all_kits_pass` | `upgrades/neural_research_kits/kit_application.json` |
| `B01_Zero_Drift_Surrogate_Engine` | K12_Ownership_Neural | Experiment-14 | `upgrades/neural_research_kits/vendor/K12_Ownership_Neural` | `neural_research_kits.apply_all` / kit adapter | optional | `tests/test_neural_kits.py::test_node_adapter_all_kits_pass` | `upgrades/neural_research_kits/kit_application.json` |
| `B01_Zero_Drift_Surrogate_Engine` | Affine evaluator specialization | reference layer | `neural_research_kits.affine` | `from neural_research_kits import CompiledAffineLaw` | optional opt-in | `tests/test_neural_kits.py::test_affine_compiled_and_memoized_parity` | `upgrades/neural_research_kits/performance_report.json` |

## Domain hook notes

Each kit's candidate hook is recorded in `neural_research_kits.bindings.KIT_HOOKS`.
Hooks are bounded deterministic adapters; enabling one in a runtime path requires
build-specific parity tests against the existing mechanism and its own evidence record.

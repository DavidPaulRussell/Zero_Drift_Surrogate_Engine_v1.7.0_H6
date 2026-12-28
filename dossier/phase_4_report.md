# Phase 4 Report — QG1-QG4, OVPP, Benchmarks, WNT1

- Gate 4: **PARTIAL: QG2,QG3,QG4 pass; QG1 Windows replay pending and Linux target unexecuted** (`gate4_pass=False`).
- QG2 PASS=True (4/4 controls E_closure, T14 fixture rejected, false promotions=[]).
- QG3 PASS=True (measured 4.602e-07 < ceiling 4.771e-07).
- QG4 PASS=True (Penrose exact=True, Woodbury exact=True).
- QG1: Windows 3x replay all_equal=True; Linux NOT_EXECUTED; gate bit=False; status=PARTIAL.
- WNT1: 96 B, qg_bits={'QG1': False, 'QG2': True, 'QG3': True, 'QG4': True}, signature verified=True, SHA-256 `f01a087ad10cb0ec44f7e9d501b76f0704d0b583f4432fefd30614e612403f3d`.
- OVPP strict descent=True.
- Benchmarks: single 9,190,644 ns/tick exact vs float64 13,480 ns/tick; 14-process aggregate 1,664,354 ns/tick; cache miss rate NOT measured.
- SCA76 stress: 128 states, 100000 ticks, peak 521 bits, L_K=0.95232.
- Evidence: `validation/phase_4.json`, `validation/qg1_replay.json`, `artifacts/WNT1.bin/.sig/.pub`.

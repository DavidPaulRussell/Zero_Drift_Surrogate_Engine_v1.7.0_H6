# Hardened Location Audit - B01_Zero_Drift_Surrogate_Engine

- Package version: **1.7.0** / release line **`v1.7.0-neural-kits-hardened`** / hardening revision **H6**
- Audit schema: **`neural-kit-audit/v7`**
- Audit result: **PASS**
- Blocking issues: **0**; warnings: **43**
- Files audited: **288** (3,123,565 bytes; 288 file records; **94,137** text lines)
- Manifest file accounting: **288/288** files covered by checksum manifests or declared manifest-root/generated artifacts; unaccounted **0**
- Per-file SHA-256 digests recorded: **288** (hash algorithm: `sha256`)
- Encoding detail: UTF-16 text logs line-audited: 9; binary/other skipped: 35
- Line metrics: trailing-whitespace lines 35, non-ASCII lines 251, zero-width-character lines 0, max line length 1,005
- Text parse totals: JSON 100, JSONL 19 (339 records), Python 28 (28 byte-compiled), JavaScript 26/26, YAML 1/1 (unique-key loader), Markdown 57, CSV 0, SHA manifests 4
- Security scan (AST Python + comment-aware JS + secrets): **2** finding(s)

## Integrity checks

| Check | Result |
|---|---|
| Vendor manifest (59 files / 12 kits) | PASS |
| Sidecar evidence and manifests | PASS |
| Original build SHA256SUMS.txt | PASS |
| Cross-document version consistency | PASS |
| Full file accounting (all files covered) | PASS |
| File-level/per-line audit + per-file SHA-256 | PASS |

### SHA-256 manifests verified

| Manifest | Entries | Files checked | Ephemeral skipped | Result | Problems |
|---|---:|---:|---:|---|---|
| `SHA256SUMS.txt` | 213 | 198 | 15 | PASS |  |
| `SHA256SUMS_NEURAL_UPGRADE.txt` | 70 | 70 | 0 | PASS |  |
| `SHA256SUMS_REPO_INTEGRATION.txt` | 17 | 17 | 0 | PASS |  |
| `upgrades/neural_research_kits/SHA256SUMS_UPGRADE.txt` | 68 | 68 | 0 | PASS |  |

## Line-by-line totals by kind

| Kind | Files | Bytes | Lines | Trail ws lines | Non-ASCII lines | Zero-width lines | Max line | Files with issues | Files with warnings |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `bak` | 1 | 880 | 4 | 0 | 0 | 0 | 219 | 0 | 0 |
| `bin` | 7 | 672 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `gitignore` | 1 | 207 | 14 | 0 | 0 | 0 | 63 | 0 | 0 |
| `h` | 1 | 2,565 | 71 | 0 | 4 | 0 | 85 | 0 | 0 |
| `js` | 26 | 142,605 | 3,223 | 0 | 15 | 0 | 240 | 0 | 0 |
| `json` | 100 | 1,326,664 | 80,091 | 0 | 1 | 0 | 423 | 0 | 0 |
| `jsonl` | 19 | 299,215 | 339 | 0 | 12 | 0 | 1,005 | 0 | 7 |
| `log` | 12 | 23,044 | 120 | 32 | 0 | 0 | 455 | 0 | 0 |
| `md` | 57 | 241,052 | 2,625 | 3 | 149 | 0 | 674 | 0 | 0 |
| `npy` | 7 | 673,568 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `pnrg1` | 7 | 2,052 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `pub` | 7 | 224 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `py` | 28 | 331,635 | 6,501 | 0 | 70 | 0 | 527 | 0 | 2 |
| `sig` | 7 | 448 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `txt` | 7 | 76,934 | 1,088 | 0 | 0 | 0 | 143 | 0 | 0 |
| `yml` | 1 | 1,785 | 61 | 0 | 0 | 0 | 88 | 0 | 0 |

## Line-by-line file audit

Every file present at audit time is listed with its size, line count, line-ending style, encoding,
line metrics (tabs, trailing whitespace, max line length), per-line NUL/control-character checks,
parser/syntax result, flags, full SHA-256 digest and manifest accounting coverage.

| File | Kind | Bytes | Lines | Endings | Enc | Tabs | Trail ws | Max len | Status | Covered by | SHA-256 | Flags |
|---|---|---:|---:|---|---|---:|---:|---:|---|---|---|---|
| `.github/workflows/ci.yml` | yml | 1,785 | 61 | lf | utf-8 | 0 | 0 | 88 | ok | integration | 39589d124419a936c114559ab5ffb95f8449019fadd8f01b82b3441d37230443 |  |
| `.gitignore` | gitignore | 207 | 14 | lf | utf-8 | 0 | 0 | 63 | ok | integration | 03b4c04ccd4ac1a40a06b1046c677fe391df1b4d2207539d9475b474b9837b0c |  |
| `CHANGELOG.md` | md | 9,445 | 187 | lf | utf-8 | 0 | 0 | 111 | ok | integration | 8e200b46e5401ffc8596bcec08064979f915263f178d536637946e0b4b2a66a4 |  |
| `COPYRIGHT` | txt | 1,332 | 23 | lf | utf-8 | 0 | 0 | 85 | ok | integration | 7c25878a0aa21b8f344d03be5977e2e84b1313d8cc586f135bb13268a5eb74c5 |  |
| `LICENSE` | txt | 35,149 | 674 | lf | utf-8 | 0 | 0 | 78 | ok | integration | 3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986 |  |
| `NEURAL_UPGRADE.md` | md | 3,021 | 44 | lf | utf-8 | 0 | 0 | 128 | ok | sidecar-root | f4f50e6b59fa2811e8d8778ffbed55bb83ca1a87e8b50c6dd28d08c4bb68f6d8 |  |
| `NOTICE` | txt | 1,215 | 23 | lf | utf-8 | 0 | 0 | 80 | ok | integration | 55db5e6d7f413923af9a9bed26421e4ae19ecfea0b5211f37601b408b141b00d |  |
| `README.md` | md | 2,013 | 37 | lf | utf-8 | 0 | 0 | 252 | ok | original | 52fcfe66a6a92e39bb15f3ecceeee6b49215f6c262636976cb913dd2b1eada33 |  |
| `README_RELEASE.md` | md | 2,957 | 48 | lf | utf-8 | 0 | 3 | 330 | ok | integration | 2cc74f41fcf21570ffd74059fedb02283132da6995cc8330bd7ddf7b3329abc4 |  |
| `SHA256SUMS.txt` | txt | 21,623 | 213 | crlf | utf-8 | 0 | 0 | 127 | ok | manifest-root | 2df6a32ad2acf34bcda22adbf94c48046441891446861ef9c62052a9e33eae41 |  |
| `SHA256SUMS_NEURAL_UPGRADE.txt` | txt | 9,159 | 70 | lf | utf-8 | 0 | 0 | 143 | ok | manifest-root | ea4f2f9f86992a0ef09995167073cad73441033f53c6f978ca689a16ac9f95a3 |  |
| `SHA256SUMS_REPO_INTEGRATION.txt` | txt | 1,540 | 17 | lf | utf-8 | 0 | 0 | 108 | ok | manifest-root | d369ca9669a0aa789c1545802f156536b91d065b2a49f42db3713526e1f444e2 |  |
| `abi/__init__.py` | py | 0 | 0 | none | utf-8 | 0 | 0 | 0 | ok | original | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |  |
| `abi/abi.py` | py | 6,461 | 204 | lf | utf-8 | 0 | 0 | 107 | ok | original | ba9d0549df691c470478fe7320f8e24e62e28214734464ee0651cae0bc35cb03 |  |
| `abi/umf_abi.h` | h | 2,565 | 71 | lf | utf-8 | 0 | 0 | 85 | ok | original | aed52427231e645257202bc024e598174a3cbe188aee04605e8092f5403fb415 |  |
| `artifacts/WNT1.bin` | bin | 96 | - | - | binary | - | - | - | binary-skipped | original | f01a087ad10cb0ec44f7e9d501b76f0704d0b583f4432fefd30614e612403f3d |  |
| `artifacts/WNT1.pub` | pub | 32 | - | - | binary | - | - | - | binary-skipped | original | b98562f184ed608555200e4680e50f24b2519617c562f424d258140e68aab8e8 |  |
| `artifacts/WNT1.sig` | sig | 64 | - | - | binary | - | - | - | binary-skipped | original | db098428910b6200678ab51dee809656a85f3e2aa56b27b085beca569804fe0d |  |
| `artifacts/law.pnrg1` | pnrg1 | 324 | - | - | binary | - | - | - | binary-skipped | original | c4879f73ea7601ae6f3c8a1a8de0c75da585619ddbd8c65914df1970be3eb2e5 |  |
| `artifacts/law_umf.json` | json | 6,340 | 356 | lf | utf-8 | 0 | 0 | 43 | ok | original | fa234b9b57cb304ec54faa6d425b2d0b27a978bcec47479283dbe328b03a2bc2 |  |
| `artifacts/qjournal_1k.jsonl` | jsonl | 20,000 | 20 | lf | utf-8 | 0 | 0 | 1002 | warning | original | 59b9c50085f66cb47024010a5e289bc75567d7271995e11e4d7152f98dd584ff | line 19: 1002 chars (threshold 1000) |
| `artifacts/qjournal_monitor.jsonl` | jsonl | 5,997 | 6 | lf | utf-8 | 0 | 0 | 1001 | warning | original | 8d3fc49dbb909ea128d4559977e996de5e9023af98b83ccd38a94fbdc9b13d4a | line 2: 1001 chars (threshold 1000) |
| `artifacts_digest.json` | json | 17,395 | 584 | lf | utf-8 | 0 | 0 | 210 | ok | original | 282aa5d20610e4c4307484217fc932b5742763b80d53188b8cd1df2904911a8d |  |
| `benchmarks/__init__.py` | py | 0 | 0 | none | utf-8 | 0 | 0 | 0 | ok | original | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |  |
| `benchmarks/datasets.py` | py | 8,011 | 179 | lf | utf-8 | 0 | 0 | 151 | ok | original | 5cf199dff0c50991013f696029e8e8900a1c38f0ec2c0646a9f067fb579a3287 |  |
| `benchmarks/datasets/control_gaussian_iid.npy` | npy | 128,256 | - | - | binary | - | - | - | binary-skipped | original | 84758248b42fcc12af16df48831cc73c4d84ab236ee58530dc1e930c62022f77 |  |
| `benchmarks/datasets/control_nonautonomous_rank1_drift.npy` | npy | 128,256 | - | - | binary | - | - | - | binary-skipped | original | 224aa94319cf18ef639617aef6e6504fedceba2679afbd38d5edcdeb61759ffb |  |
| `benchmarks/datasets/control_quadratic_closure_obstruction.npy` | npy | 128,256 | - | - | binary | - | - | - | binary-skipped | original | d75a5ab3e8635d54d7ea586b56aaba03a702d4aa5205e37647c994126fcde8af |  |
| `benchmarks/datasets/control_shuffled_time.npy` | npy | 128,256 | - | - | binary | - | - | - | binary-skipped | original | b227e588e743372a56b5606ab1069d210e83df06a841285f6c98d76d6c50a88d |  |
| `benchmarks/datasets/positive_u.npy` | npy | 8,136 | - | - | binary | - | - | - | binary-skipped | original | 963738a8dfb387703d89745e505d6a3171f151e25e84c62e7b5a82a4353fc75c |  |
| `benchmarks/datasets/positive_y.npy` | npy | 24,152 | - | - | binary | - | - | - | binary-skipped | original | 15b61fc5ba3465cd2279d135f19c6a283c7fcf6b1951549938d708523bc9334e |  |
| `benchmarks/datasets/positive_z.npy` | npy | 128,256 | - | - | binary | - | - | - | binary-skipped | original | c23d74c25e2c37842f4995423a088aee8035cb8e16534891fd2395547f9059ca |  |
| `benchmarks/manifest.json` | json | 4,043 | 195 | lf | utf-8 | 0 | 0 | 91 | ok | original | 832dedfa46996d998413481efd0f62260d401cd7b7dcaad90152a992dfea51a1 |  |
| `build-receipt.json` | json | 4,425 | 96 | lf | utf-8 | 0 | 0 | 101 | ok | original | e4555d29afd8b9d325bd25a0bdca70cd63e714074424f5e47857abb566966a5f |  |
| `component-run.json` | json | 780 | 23 | lf | utf-8 | 0 | 0 | 86 | ok | original | 948c6a8a3293c052bc7d12ff971b7d3bd6e78b32d32f7383eb6af51ea5eed503 |  |
| `config.json` | json | 1,977 | 65 | lf | utf-8 | 0 | 0 | 114 | ok | original | c4f1e1e487b1c025b10b64f3c510c78dd13e42e222c63816d7eb17d52f708cf0 |  |
| `contract/boundary.schema.json` | json | 3,767 | 50 | lf | utf-8 | 0 | 0 | 228 | ok | original | 1d73302e14a0571b691d97407a98848e74d4a12b5d210c22d0dc9da49840874b |  |
| `contract/errors.json` | json | 2,651 | 20 | lf | utf-8 | 0 | 0 | 245 | ok | original | 1bf48fbb3ff816e1ac6b51fe6228e36892f1ea1f7a8f861be5ac8132325d0cf8 |  |
| `decisions.md` | md | 7,514 | 28 | lf | utf-8 | 0 | 0 | 514 | ok | original | 5a54e6651dca13f85a743909137ce2b435b0ecff7640b37d282bbfa2da6876c2 |  |
| `dossier/README.md` | md | 1,224 | 18 | lf | utf-8 | 0 | 0 | 199 | ok | original | f34733d8d053fb15a48fcd77281bcbd3d6455ff45226a0fa2c6c540197f83b43 |  |
| `dossier/artifacts_digest.json` | json | 17,395 | 584 | lf | utf-8 | 0 | 0 | 210 | ok | original | 282aa5d20610e4c4307484217fc932b5742763b80d53188b8cd1df2904911a8d |  |
| `dossier/component-run.json` | json | 780 | 23 | lf | utf-8 | 0 | 0 | 86 | ok | original | 948c6a8a3293c052bc7d12ff971b7d3bd6e78b32d32f7383eb6af51ea5eed503 |  |
| `dossier/failure-cards.md` | md | 6,957 | 68 | lf | utf-8 | 0 | 0 | 300 | ok | original | 65d3600b7b8ce469908a3d75cbc842ba1b7179abb7a0289b8d0c152c8774d595 |  |
| `dossier/ff_triage.md` | md | 7,283 | 20 | lf | utf-8 | 0 | 0 | 535 | ok | original | 06ff7aefae2b7f4c4ec64b418f4556ad28c0a1066f9960b4724916762110a786 |  |
| `dossier/hardening.md` | md | 1,579 | 12 | lf | utf-8 | 0 | 0 | 259 | ok | original | 00b4bfe77021150c3eee8ad444d540b137fa43fddbbabcf75c4adaceb7741039 |  |
| `dossier/limitations.md` | md | 3,315 | 18 | lf | utf-8 | 0 | 0 | 355 | ok | original | 867db1f14820078e61c07e896a8a762aa481ba03bae4e1d721a4cf9b23de0257 |  |
| `dossier/phase_0.json` | json | 2,554 | 115 | lf | utf-8 | 0 | 0 | 91 | ok | original | 5ee413a8ef786e5d9c83147611616d230d7aef2240259e1384f07ac9d2bacdc0 |  |
| `dossier/phase_0_report.md` | md | 708 | 8 | lf | utf-8 | 0 | 0 | 164 | ok | original | f2e2bdf58c0ede8261aca60864079dac1088196ea4267cb2e094029a3d239bff |  |
| `dossier/phase_1.json` | json | 11,429 | 401 | lf | utf-8 | 0 | 0 | 129 | ok | original | 0ded6fea266aeed1260e28bcbd2d5bdd48eaf947824f6963435c24a20138c1d7 |  |
| `dossier/phase_1_report.md` | md | 549 | 7 | lf | utf-8 | 0 | 0 | 176 | ok | original | b52b879ea35e9bd60c8ddf6020dc53da7db01cf363181ad7636e090275c90c1e |  |
| `dossier/phase_2.json` | json | 8,025 | 353 | lf | utf-8 | 0 | 0 | 83 | ok | original | 82c06c4f65602a3d4785594e7b1cd5166e9edaeede01d4456cca788523a3d569 |  |
| `dossier/phase_2_report.md` | md | 550 | 9 | lf | utf-8 | 0 | 0 | 130 | ok | original | 20e765b1ca2a67d1cbc9607fce0edd444f059b38693be0b780d0e71083e9384a |  |
| `dossier/phase_3.json` | json | 4,094 | 166 | lf | utf-8 | 0 | 0 | 143 | ok | original | cec70b74b4aa56d72da69e87a5cdefa16b626112341c6cbff012e1a677dc4fd2 |  |
| `dossier/phase_3_report.md` | md | 691 | 8 | lf | utf-8 | 0 | 0 | 161 | ok | original | 49552bab5652a602150d88ad3502eed46a6d6105958f929844039d95ad7eaec2 |  |
| `dossier/phase_4.json` | json | 6,330 | 222 | lf | utf-8 | 0 | 0 | 211 | ok | original | e1d8ff308d715cc401990aa1d12314fbd35fec7ba2fdbce388cb4a7a214776f4 |  |
| `dossier/phase_4_report.md` | md | 986 | 12 | lf | utf-8 | 0 | 0 | 177 | ok | original | b7f0b285ffaeb67ad878429b07375fa92e1c9e3c97d6083349b9d5e37b27fc37 |  |
| `dossier/phase_5.json` | json | 3,224 | 105 | lf | utf-8 | 0 | 0 | 196 | ok | original | 213ee4b87064c3a940810af5cd3c156fba4dd22ed1e381a0d6c9173caed21e26 |  |
| `dossier/phase_5_report.md` | md | 665 | 8 | lf | utf-8 | 0 | 0 | 219 | ok | original | 58618ddd6614b44d8f5ff5f7efd3b096755402c2f292829e01ccb999b045ae2a |  |
| `dossier/qg1_replay.json` | json | 2,683 | 43 | lf | utf-8 | 0 | 0 | 423 | ok | original | 730d952eee161a2d1560ad34e040870819ce4bb24f5d2131bca48472768bd088 |  |
| `dossier/report.json` | json | 3,149 | 111 | lf | utf-8 | 0 | 0 | 222 | ok | original | ef10393bc29a88423a9fad3d8d6631313e7f6892ab80f56143807f4375896069 |  |
| `dossier/results.md` | md | 12,157 | 169 | lf | utf-8 | 0 | 0 | 418 | ok | original | 59aed6d5e9b0ce95c1d57012e94941f22add7114be4d2612f4ea1e35011b76dd |  |
| `dossier/rollback-register.md` | md | 1,401 | 10 | lf | utf-8 | 0 | 0 | 258 | ok | original | 0af1ad146d6d302ccabfbb1ca28b57b28a679e91cf83844b5085d5773fdcc95e |  |
| `dossier/threat-model.md` | md | 2,551 | 14 | lf | utf-8 | 0 | 0 | 325 | ok | original | d91bc590c65c0cd340b61133ee31f310c94e03086f9b9e71d42d8155d25304ef |  |
| `failure-cards.md` | md | 6,957 | 68 | lf | utf-8 | 0 | 0 | 300 | ok | original | 65d3600b7b8ce469908a3d75cbc842ba1b7179abb7a0289b8d0c152c8774d595 |  |
| `ff_triage.md` | md | 7,283 | 20 | lf | utf-8 | 0 | 0 | 535 | ok | original | 06ff7aefae2b7f4c4ec64b418f4556ad28c0a1066f9960b4724916762110a786 |  |
| `fixtures/expected.jsonl` | jsonl | 3,649 | 18 | lf | utf-8 | 0 | 0 | 265 | ok | original | e6c8383fd02cfc8e90424f97bf64e2bb0865e77231f1a717e2e883cdc74686b9 |  |
| `handoff.md` | md | 2,599 | 31 | lf | utf-8 | 0 | 0 | 252 | ok | original | a2cf62904cce0e21c7e81948312661dcf9202b4973f5f1c3320c7c90ced85057 |  |
| `hardening.md` | md | 1,579 | 12 | lf | utf-8 | 0 | 0 | 259 | ok | original | 00b4bfe77021150c3eee8ad444d540b137fa43fddbbabcf75c4adaceb7741039 |  |
| `limitations.md` | md | 3,315 | 18 | lf | utf-8 | 0 | 0 | 355 | ok | original | 867db1f14820078e61c07e896a8a762aa481ba03bae4e1d721a4cf9b23de0257 |  |
| `logs/final_run.log` | log | 7,646 | 37 | crlf | utf-16-le | 0 | 16 | 427 | ok | original | f0364a8013bf160c2e68bfbb09a3877fde540f7b545e7de90a4defab1ab2be2e |  |
| `logs/hardening.log` | log | 1,288 | 9 | crlf | utf-16-le | 0 | 2 | 107 | ok | original | 640e9d1d44f5d053cfb762063e752dc85723f0500c122ab285738c5b067cf969 |  |
| `logs/preflight.log` | log | 1,508 | 10 | crlf | utf-16-le | 0 | 2 | 166 | ok | original | 1a7701f0e3a02c25dc43e99642ed999649344df7f8a515e062099369f9494a87 |  |
| `logs/pytest.log` | log | 1,308 | 10 | crlf | utf-16-le | 0 | 2 | 107 | ok | original | 2b76a4d2b9cabce58538867734d3eacf02f015442f6b21ff38928b60de353c9c |  |
| `logs/qg1_replay.log` | log | 2,138 | 12 | crlf | utf-16-le | 0 | 2 | 236 | ok | original | 8508501b0f8b3076679242541d23600138469463b9b0a7da54f2eab9ba364d71 |  |
| `logs/reports.log` | log | 1,154 | 9 | crlf | utf-16-le | 0 | 2 | 107 | ok | original | cf1b765686be163f92ab64fce846665925ad8faebddb4d8a2924f5c7f11536f1 |  |
| `logs/smoke1.log` | log | 2,012 | 9 | crlf | utf-16-le | 0 | 2 | 452 | ok | original | c8cf1c2e048b014b6ef343b112db05af38444aeda42eb3d7dc8c086a9e381800 |  |
| `logs/smoke2.log` | log | 2,010 | 9 | crlf | utf-16-le | 0 | 2 | 451 | ok | original | 311f6b7670833b703a521a48782aa7ea101c8da6c81c1f8b48a4c0465733797b |  |
| `logs/smoke3.log` | log | 2,006 | 9 | crlf | utf-16-le | 0 | 2 | 449 | ok | original | d2fa27cac1842d85f5c1added13ee0b1004225cf95bbd126867ec526139256f1 |  |
| `mechanism-design.md` | md | 3,285 | 40 | lf | utf-8 | 0 | 0 | 201 | ok | original | 7fbd42057d08d5c4ba12eb3a31788ec094c23edb0df4c4b722aea5f2431920b7 |  |
| `neural_research_kits/INTEGRATION_MATRIX.md` | md | 5,045 | 31 | lf | utf-8 | 0 | 0 | 330 | ok | integration | ace1ebb577045822571fe507be1c7ee2a8eb6bb298c19461448a7c5c9da475e5 |  |
| `neural_research_kits/PROVENANCE.md` | md | 9,726 | 152 | lf | utf-8 | 0 | 0 | 172 | ok | integration | 345eaef2e63540254b0222c944eb23009a25b1d13ba1bd8ad528bb338514863e |  |
| `neural_research_kits/README.md` | md | 6,370 | 136 | lf | utf-8 | 0 | 0 | 147 | ok | integration | 5243888dcf23ef183f89d759cdb85e145b061bed65dc67919e17de605b3462a2 |  |
| `neural_research_kits/__init__.py` | py | 1,782 | 58 | lf | utf-8 | 0 | 0 | 85 | ok | integration | 91963a62ce8448a8cea3cd82cd917161b972d2269d0cfb077c6de056165a7c60 |  |
| `neural_research_kits/__main__.py` | py | 5,657 | 140 | lf | utf-8 | 0 | 0 | 109 | ok | integration | c2b0c64571d1b3ad2929314f69a954de2ba7bdab5ea492f639dbeb9a198329bc |  |
| `neural_research_kits/affine.py` | py | 11,701 | 329 | lf | utf-8 | 0 | 0 | 98 | ok | integration | 257d6c626e594a7cf7cfdf189b40a42c7ccf29f1ca9209e0fd7d596f291738cc |  |
| `neural_research_kits/audit.py` | py | 40,466 | 842 | lf | utf-8 | 0 | 0 | 318 | ok | integration | 99c2bcd4fe772676329e6acb38e2ad028f308176b968cae688c8e78f05285f33 |  |
| `neural_research_kits/bindings.py` | py | 7,527 | 176 | lf | utf-8 | 0 | 0 | 116 | ok | integration | a0e3470a6bc3d067eded62cf0d044416e0bc52518c3058bec598f3a4db4aefd5 |  |
| `neural_research_kits/runner.py` | py | 20,341 | 466 | lf | utf-8 | 0 | 0 | 105 | ok | integration | 5ee8fbfcc56c6d6dd359bebc5de7987b24f03a16560770d0feece4c92aea5d2a |  |
| `next-iteration-plan.md` | md | 1,464 | 11 | lf | utf-8 | 0 | 0 | 275 | ok | original | 89e680eda4e3dc65889c9486e133e57e55b3256a65a373df963c4ca45c72398d |  |
| `plane2_crystallizer/__init__.py` | py | 0 | 0 | none | utf-8 | 0 | 0 | 0 | ok | original | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |  |
| `plane2_crystallizer/crystallizer.py` | py | 11,946 | 272 | lf | utf-8 | 0 | 0 | 150 | ok | original | 8fe4fee2a65f34b53543cda596f1ad44d62b408700b40274b4003827f7c26ecb |  |
| `plane3_kernel/__init__.py` | py | 0 | 0 | none | utf-8 | 0 | 0 | 0 | ok | original | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |  |
| `plane3_kernel/kernel.py` | py | 11,924 | 296 | lf | utf-8 | 0 | 0 | 123 | ok | original | 6114dd96f19dbc936add721608949eff64ef742aba7c7d30f7708150d53e1747 |  |
| `plane4_mf31rp/__init__.py` | py | 0 | 0 | none | utf-8 | 0 | 0 | 0 | ok | original | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |  |
| `plane4_mf31rp/mf31rp.py` | py | 11,731 | 269 | lf | utf-8 | 0 | 0 | 151 | ok | original | 91c0c3df7bc307ee40364c09f72bd14713cbf9d504d09ba98485ecd7a90b976c |  |
| `plane5_gates/__init__.py` | py | 0 | 0 | none | utf-8 | 0 | 0 | 0 | ok | original | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |  |
| `plane5_gates/gates.py` | py | 10,497 | 227 | lf | utf-8 | 0 | 0 | 158 | ok | original | 7ef6836396030fdc9cd7938c0a49e3f38dd16404f90f53b51cd75167a2c6a0cc |  |
| `preflight/report.json` | json | 3,149 | 111 | lf | utf-8 | 0 | 0 | 222 | ok | original | ef10393bc29a88423a9fad3d8d6631313e7f6892ab80f56143807f4375896069 |  |
| `rail_classifier/__init__.py` | py | 0 | 0 | none | utf-8 | 0 | 0 | 0 | ok | original | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |  |
| `rail_classifier/classifier.py` | py | 12,705 | 264 | lf | utf-8 | 0 | 0 | 139 | ok | original | 9a6eda465f6deab8e7e7319a8c19c63c72625d19672ca9aa3aa87999d41bdb2c |  |
| `registry/source-register.md` | md | 5,920 | 40 | lf | utf-8 | 0 | 0 | 189 | ok | original | d3190bdde7f75762aba7ab516774997ed666247dbe84f6b85c3d0a9d12f36d01 |  |
| `registry/sources.jsonl` | jsonl | 16,465 | 32 | lf | utf-8 | 0 | 0 | 696 | ok | original | cccb33b8114dba28146fa9e67841a24349cd624db316bba9e41158d9caba48c9 |  |
| `results.md` | md | 12,157 | 169 | lf | utf-8 | 0 | 0 | 418 | ok | original | 59aed6d5e9b0ce95c1d57012e94941f22add7114be4d2612f4ea1e35011b76dd |  |
| `resume.md` | md | 1,644 | 22 | lf | utf-8 | 0 | 0 | 250 | ok | original | 75561b5fdc228bc396c374cfd53d684225b87c7c95986e00f6a4e7a15766cb64 |  |
| `rollback-register.md` | md | 1,401 | 10 | lf | utf-8 | 0 | 0 | 258 | ok | original | 0af1ad146d6d302ccabfbb1ca28b57b28a679e91cf83844b5085d5773fdcc95e |  |
| `spec-scope.md` | md | 5,063 | 45 | lf | utf-8 | 0 | 0 | 375 | ok | original | 376d3299aa012dcf3b5d52c386b13344fd40b5717adfdac08b3ba8e647334091 |  |
| `src/hardening_b01.py` | py | 7,213 | 147 | lf | utf-8 | 0 | 0 | 152 | ok | original | dcb505f5b479b85981c19cb062a0f6b708bf4db3ed148f90746aa2a3693c744c |  |
| `src/preflight_b01.py` | py | 5,374 | 110 | lf | utf-8 | 0 | 0 | 125 | ok | original | 99c6448cf75b8ddb4dab7e2863def30380f698af18f31427dd2892d97fbff03a |  |
| `src/qg1_replay.py` | py | 2,932 | 63 | lf | utf-8 | 0 | 0 | 121 | ok | original | b2b20b2287803653da2a0569af3689bf5ebfcae905a7e309e16d6b59a0e23e3c |  |
| `src/run_b01.py` | py | 17,493 | 304 | lf | utf-8 | 0 | 0 | 147 | ok | original | 0c594f22426c15a9b235b7886275601c46e56306fec604dd341520ae18e0f1f1 |  |
| `src/write_reports.py` | py | 80,230 | 821 | lf | utf-8 | 0 | 0 | 527 | ok | original | f2f23aee31243096a08b6152e0da908b652830bca37c47a8bfbbcbe9dbfc5de6 |  |
| `task-evidence.md` | md | 17,691 | 119 | lf | utf-8 | 0 | 0 | 372 | ok | original | e438af49d9a7493ac5c65d1bc425916f889895dce7d81f82c6d87c2fdb444ed9 |  |
| `tests/test_b01.py` | py | 9,694 | 216 | lf | utf-8 | 0 | 0 | 134 | warning | original | 08a6c7262c98ba855e0480ab38f82e573e80239e30da70130fda17ec38752478 | line 66: dynamic __import__() |
| `tests/test_neural_kits.py` | py | 19,954 | 502 | lf | utf-8 | 0 | 0 | 106 | ok | integration | 2e9f515fa03bfeea07b097cc4f2e7a7965c6b461470bf8884fcf28283a352a05 |  |
| `threat-model.md` | md | 2,551 | 14 | lf | utf-8 | 0 | 0 | 325 | ok | original | d91bc590c65c0cd340b61133ee31f310c94e03086f9b9e71d42d8155d25304ef |  |
| `upgrades/neural_research_kits/ABILITY_REPORT.md` | md | 6,278 | 60 | lf | utf-8 | 0 | 0 | 322 | ok | sidecar-root, sidecar-inner | 71c434f8f63ff6115b4ef81050aecabe00c9fbb71890395cd2ebf9fee223300f |  |
| `upgrades/neural_research_kits/PERFORMANCE_REPORT.md` | md | 1,213 | 21 | lf | utf-8 | 0 | 0 | 97 | ok | sidecar-root, sidecar-inner | c729f4ffd131e6a4b4382ee9095ee3e8d7eedefe9658bd0ce9bd61a4570fe7c2 |  |
| `upgrades/neural_research_kits/README.md` | md | 3,001 | 57 | lf | utf-8 | 0 | 0 | 94 | ok | sidecar-root, sidecar-inner | 83ab55b3ba9d8f6bc7bbd1ec0843fac9b2becde5dffb7a583641b7787ba370c3 |  |
| `upgrades/neural_research_kits/SHA256SUMS_UPGRADE.txt` | txt | 6,916 | 68 | lf | utf-8 | 0 | 0 | 113 | ok | sidecar-root | 034031c7d906243ba03c2ee4485a3e2eda899bda84d06c0b1c0975b3a66b443f |  |
| `upgrades/neural_research_kits/apply_kits.js` | js | 22,693 | 605 | lf | utf-8 | 0 | 0 | 114 | ok | sidecar-root, sidecar-inner | ff64da4aaaa4dbb44a6e0ca97c85b63fe70e5759991d39a58069e5ed0afe4817 |  |
| `upgrades/neural_research_kits/apply_kits.py` | py | 27,996 | 616 | lf | utf-8 | 0 | 0 | 198 | warning | sidecar-root, sidecar-inner | 3449fcfa49fda5973d87da2930275852a48cc5be75622eb47ea5dea618a91428 | line 176: use of exec() |
| `upgrades/neural_research_kits/kit_application.json` | json | 12,187 | 527 | lf | utf-8 | 0 | 0 | 100 | ok | sidecar-root, sidecar-inner | 836da3697a0ea0e5599d8ac82d0720e1602f431176a6de5d4fb71892001118e6 |  |
| `upgrades/neural_research_kits/performance_report.json` | json | 1,192 | 42 | lf | utf-8 | 0 | 0 | 95 | ok | sidecar-root, sidecar-inner | 0d26faaf65d20bc437391b3dd3420417750a66e83d58f03bb6702b83989bfd5a |  |
| `upgrades/neural_research_kits/upgrade_results.json` | json | 11,880 | 512 | lf | utf-8 | 0 | 0 | 114 | ok | sidecar-root, sidecar-inner | 109ca7003ddd2e12c389420d2b141fbaa35a00eb69932b6a84e9596fd36a1a71 |  |
| `upgrades/neural_research_kits/vendor/K01_Formula_Neural/README.md` | md | 4,184 | 46 | lf | utf-8 | 0 | 0 | 583 | ok | sidecar-root, sidecar-inner | a2a94305a87620d59bf2671728af88b08c31fd07b818100f896d54c691d361eb |  |
| `upgrades/neural_research_kits/vendor/K01_Formula_Neural/network.js` | js | 12,495 | 279 | crlf | utf-8 | 0 | 0 | 197 | ok | sidecar-root, sidecar-inner | 7ba5d9120d5df516d82913daaef0bc467e89160d2f8a58c8252526331b033b97 |  |
| `upgrades/neural_research_kits/vendor/K02_Sentence_Network/README.md` | md | 3,878 | 45 | lf | utf-8 | 0 | 0 | 435 | ok | sidecar-root, sidecar-inner | 9893dad4b80a8752efd581a04ac7a1b3903d639fc76169821680183babc80395 |  |
| `upgrades/neural_research_kits/vendor/K02_Sentence_Network/fabric.js` | js | 10,672 | 207 | crlf | utf-8 | 0 | 0 | 240 | ok | sidecar-root, sidecar-inner | f4571ddc79fa6507a6ab65946872573568583b0dce2a0e35e87d1ebad97fbd10 |  |
| `upgrades/neural_research_kits/vendor/K03_Event_Memory/README.md` | md | 6,604 | 74 | lf | utf-8 | 0 | 0 | 584 | ok | sidecar-root, sidecar-inner | 1df988af1ea0d3d772d631ceef511588a539fe506d731a0f89988afd6e60941e |  |
| `upgrades/neural_research_kits/vendor/K03_Event_Memory/circuits.json` | json | 27,051 | 1976 | lf | utf-8 | 0 | 0 | 25 | ok | sidecar-root, sidecar-inner | d32fd7ecb505295ca83e92e321f95325daa1c27aa81dd5b7b2ba0344b5fc50d8 |  |
| `upgrades/neural_research_kits/vendor/K03_Event_Memory/events.js` | js | 7,174 | 150 | lf | utf-8 | 0 | 0 | 136 | ok | sidecar-root, sidecar-inner | 878cc77e429cf37d877c465f3f468612e1ca410870a0a18fe6174117d14b7b22 |  |
| `upgrades/neural_research_kits/vendor/K03_Event_Memory/world.js` | js | 2,324 | 47 | lf | utf-8 | 0 | 0 | 140 | ok | sidecar-root, sidecar-inner | fb60f99ef3f37f77e8550629b1486544573bf3bacfba94fef753533b0b555646 |  |
| `upgrades/neural_research_kits/vendor/K04_Neural_Memory_Discovery/README.md` | md | 5,039 | 53 | lf | utf-8 | 0 | 0 | 515 | ok | sidecar-root, sidecar-inner | fdfb1eab305130a5b402c2534e1d7dd72d939400e15e311138e19a793b60f995 |  |
| `upgrades/neural_research_kits/vendor/K04_Neural_Memory_Discovery/answers.js` | js | 915 | 24 | lf | utf-8 | 0 | 0 | 102 | ok | sidecar-root, sidecar-inner | 879b51eacc3883042b38c29120125de781a1444e32019efd952231e792b1b093 |  |
| `upgrades/neural_research_kits/vendor/K04_Neural_Memory_Discovery/compile.js` | js | 5,426 | 130 | lf | utf-8 | 0 | 0 | 109 | ok | sidecar-root, sidecar-inner | c409bae5fd934373a7ec5ff6d6ed00fe401f2747d86af3c22cd87dae19f0a189 |  |
| `upgrades/neural_research_kits/vendor/K04_Neural_Memory_Discovery/graphs.json` | json | 231,392 | 16838 | lf | utf-8 | 0 | 0 | 25 | ok | sidecar-root, sidecar-inner | 32f295aab0e8998ecf419eae37ff0cf214b31259fc6d67ea8355fc2801b778ab |  |
| `upgrades/neural_research_kits/vendor/K04_Neural_Memory_Discovery/learn.js` | js | 3,425 | 89 | lf | utf-8 | 0 | 0 | 91 | ok | sidecar-root, sidecar-inner | c1b27991060746780bde7b081462a422f2a5303ef3965ad64990a866817c3b4c |  |
| `upgrades/neural_research_kits/vendor/K05_Neural_Memory/README.md` | md | 5,889 | 56 | lf | utf-8 | 0 | 0 | 674 | ok | sidecar-root, sidecar-inner | 417d9f958016568641adf6c0312ec2ec2357063def3808b660e66b2410feb1ff |  |
| `upgrades/neural_research_kits/vendor/K05_Neural_Memory/network.js` | js | 11,873 | 271 | crlf | utf-8 | 0 | 0 | 169 | ok | sidecar-root, sidecar-inner | 4cd3b92b2ccb2978c38d6043a3625d6c727aa6ced712820f1a4153dac672a2a5 |  |
| `upgrades/neural_research_kits/vendor/K05_Neural_Memory/results.json` | json | 5,717 | 334 | lf | utf-8 | 0 | 0 | 37 | ok | sidecar-root, sidecar-inner | ce87fb5cd17a0b6fe389cf336b4e14ad639784019c953e9f1086888827131261 |  |
| `upgrades/neural_research_kits/vendor/K06_Question_Circuit/README.md` | md | 5,918 | 58 | lf | utf-8 | 0 | 0 | 464 | ok | sidecar-root, sidecar-inner | 659a76cba5dd66eea9cf9cc9e1f1d7fba3e5665f641dd499d57c8d1bea27ba1e |  |
| `upgrades/neural_research_kits/vendor/K06_Question_Circuit/compile.js` | js | 5,426 | 130 | lf | utf-8 | 0 | 0 | 109 | ok | sidecar-root, sidecar-inner | c409bae5fd934373a7ec5ff6d6ed00fe401f2747d86af3c22cd87dae19f0a189 |  |
| `upgrades/neural_research_kits/vendor/K06_Question_Circuit/model.json` | json | 83,782 | 6734 | lf | utf-8 | 0 | 0 | 25 | ok | sidecar-root, sidecar-inner | 4c9f33c83bd7dcad097bfe9f8119bef100781fd7022626b07c30bbcd375eeed6 |  |
| `upgrades/neural_research_kits/vendor/K06_Question_Circuit/network.js` | js | 2,371 | 45 | lf | utf-8 | 0 | 0 | 101 | ok | sidecar-root, sidecar-inner | 66291c060eaaf3328e2ad5ee77f9b5f4f635122cf2a283881afe38b3bdbe32fc |  |
| `upgrades/neural_research_kits/vendor/K06_Question_Circuit/reader.js` | js | 5,015 | 104 | lf | utf-8 | 0 | 0 | 191 | ok | sidecar-root, sidecar-inner | 10189c621f6952544e0ca4214c60dba4deae80102c53ac9635c32cff5734c6b0 |  |
| `upgrades/neural_research_kits/vendor/K06_Question_Circuit/scenes.json` | json | 1,411 | 114 | lf | utf-8 | 0 | 0 | 13 | ok | sidecar-root, sidecar-inner | 0298e454494e6fc7ffa460fddb663d92dd2b8b9cd761763636f2145b6f235424 |  |
| `upgrades/neural_research_kits/vendor/K06_Question_Circuit/test-questions.json` | json | 40,889 | 2972 | lf | utf-8 | 0 | 0 | 73 | ok | sidecar-root, sidecar-inner | 8bd8f9ee3aba84f928ce0d09034a6df4797470b074a954f15a824662505b0111 |  |
| `upgrades/neural_research_kits/vendor/K07_Neural_Action/README.md` | md | 5,687 | 50 | lf | utf-8 | 0 | 0 | 431 | ok | sidecar-root, sidecar-inner | 7836fb9b3c5cfb1fc2fc851c1b93f976fcee08286d42518071b2dd0e030281a1 |  |
| `upgrades/neural_research_kits/vendor/K07_Neural_Action/action-model.json` | json | 8,095 | 857 | lf | utf-8 | 0 | 0 | 25 | ok | sidecar-root, sidecar-inner | e9812082ac21faa26a75137934154e9477e70750dfb3a13452689bc234d6a849 |  |
| `upgrades/neural_research_kits/vendor/K07_Neural_Action/actions.js` | js | 5,913 | 124 | lf | utf-8 | 0 | 0 | 185 | ok | sidecar-root, sidecar-inner | d11696688e09c76976ca0816e68bf3db0df63f9da7b6558b5f6e4aec700d8fab |  |
| `upgrades/neural_research_kits/vendor/K07_Neural_Action/examples.json` | json | 3,908 | 326 | lf | utf-8 | 0 | 0 | 44 | ok | sidecar-root, sidecar-inner | 50179dbd8f2c3ea8fee11fe8266aca25f588005aeff5434aab3ee19e794424f9 |  |
| `upgrades/neural_research_kits/vendor/K07_Neural_Action/teacher.js` | js | 2,388 | 54 | crlf | utf-8 | 0 | 0 | 127 | ok | sidecar-root, sidecar-inner | 62ab7293901db710b782793bd4f98aa22d1f496d92bb12bf4943c895951f684f |  |
| `upgrades/neural_research_kits/vendor/K08_Neural_Connection/README.md` | md | 6,173 | 49 | lf | utf-8 | 0 | 0 | 465 | ok | sidecar-root, sidecar-inner | 6d3d95a6844293fb6ee1d5e0833e47d6e313553ed5b19a3e43e08c786cca8d81 |  |
| `upgrades/neural_research_kits/vendor/K08_Neural_Connection/discover.js` | js | 5,043 | 116 | crlf | utf-8 | 0 | 0 | 115 | ok | sidecar-root, sidecar-inner | 31706d5747c827ac593ac9b4f5f7a2213a09b39b6f6c934c0402d505cfe585b3 |  |
| `upgrades/neural_research_kits/vendor/K08_Neural_Connection/graph.js` | js | 2,922 | 63 | lf | utf-8 | 0 | 0 | 165 | ok | sidecar-root, sidecar-inner | 2ce5525cdfa47775e2f20d1cc95babea6cf04cdf96e56246b5d5f79fed90ba7a |  |
| `upgrades/neural_research_kits/vendor/K08_Neural_Connection/model.json` | json | 5,352 | 463 | lf | utf-8 | 0 | 0 | 30 | ok | sidecar-root, sidecar-inner | 524ca681b1db3943a0374d75aa698063d2a504ea4d556ce7da9788d7e57e0891 |  |
| `upgrades/neural_research_kits/vendor/K08_Neural_Connection/scenes.js` | js | 1,476 | 26 | crlf | utf-8 | 0 | 0 | 128 | ok | sidecar-root, sidecar-inner | 613d8bd7063c50f12ab4d5af51143a1dc0dbbcceeee74fe54365dc82ebc8eb40 |  |
| `upgrades/neural_research_kits/vendor/K09_Memory_Growth/README.md` | md | 5,369 | 92 | lf | utf-8 | 0 | 0 | 408 | ok | sidecar-root, sidecar-inner | 9c2188a0a505f7f4532407e06a646b8f7346c88816a4fe80d98fd2cc83d5afe0 |  |
| `upgrades/neural_research_kits/vendor/K09_Memory_Growth/discover.js` | js | 5,043 | 116 | crlf | utf-8 | 0 | 0 | 115 | ok | sidecar-root, sidecar-inner | 31706d5747c827ac593ac9b4f5f7a2213a09b39b6f6c934c0402d505cfe585b3 |  |
| `upgrades/neural_research_kits/vendor/K09_Memory_Growth/graph.js` | js | 2,922 | 63 | lf | utf-8 | 0 | 0 | 165 | ok | sidecar-root, sidecar-inner | 2ce5525cdfa47775e2f20d1cc95babea6cf04cdf96e56246b5d5f79fed90ba7a |  |
| `upgrades/neural_research_kits/vendor/K09_Memory_Growth/model.json` | json | 9,490 | 815 | lf | utf-8 | 0 | 0 | 52 | ok | sidecar-root, sidecar-inner | cdbdb8d888011fd6ee306da8be9ffc197994ce1c3ade7bbaeae6ed17de146ef1 |  |
| `upgrades/neural_research_kits/vendor/K09_Memory_Growth/recurrent.js` | js | 5,040 | 104 | crlf | utf-8 | 0 | 0 | 124 | ok | sidecar-root, sidecar-inner | a1a24a1f297e78eb85ce99d87a7ee01cef20e75f7e226bd3f6f72e029488929c |  |
| `upgrades/neural_research_kits/vendor/K09_Memory_Growth/share.js` | js | 2,397 | 60 | lf | utf-8 | 0 | 0 | 112 | ok | sidecar-root, sidecar-inner | 002557e782912e9e844a7c32765c1e20f1345dedc2ef1f82e53d2521bcbda657 |  |
| `upgrades/neural_research_kits/vendor/K09_Memory_Growth/shared.json` | json | 5,889 | 590 | lf | utf-8 | 0 | 0 | 23 | ok | sidecar-root, sidecar-inner | 17d202a658d482422b0c5ea93941f3bf5548bbed527ac3c09ce9cadcf50db680 |  |
| `upgrades/neural_research_kits/vendor/K10_Neural_Variable/README.md` | md | 6,162 | 92 | lf | utf-8 | 0 | 0 | 586 | ok | sidecar-root, sidecar-inner | b2854d02204a27444f22944f146f3fc942bed20b947a6981a52f9dc9802bfadf |  |
| `upgrades/neural_research_kits/vendor/K10_Neural_Variable/clear.json` | json | 11,214 | 1136 | lf | utf-8 | 0 | 0 | 32 | ok | sidecar-root, sidecar-inner | 33b337fce57d146f2d1dbe7aae0502c2ee995cf50a2ded773bca7b3247932331 |  |
| `upgrades/neural_research_kits/vendor/K10_Neural_Variable/moved.json` | json | 8,999 | 911 | lf | utf-8 | 0 | 0 | 32 | ok | sidecar-root, sidecar-inner | 4eac70e0efb33e0e9e31a0cad37df6133fc3bf86acb75e7e29646aa9bb0c6f26 |  |
| `upgrades/neural_research_kits/vendor/K10_Neural_Variable/original.json` | json | 8,847 | 895 | lf | utf-8 | 0 | 0 | 32 | ok | sidecar-root, sidecar-inner | 63f7f5359f36ebbaba01e1c683abae0ae5b205796aa0bfd2d02952cad857fd6d |  |
| `upgrades/neural_research_kits/vendor/K10_Neural_Variable/pair.json` | json | 10,302 | 1043 | lf | utf-8 | 0 | 0 | 32 | ok | sidecar-root, sidecar-inner | 09b271c4eb51f497afdd4cb0f5e9e19bf070da3565cda01104c538eb8992ba2d |  |
| `upgrades/neural_research_kits/vendor/K10_Neural_Variable/rare.json` | json | 23,497 | 2388 | lf | utf-8 | 0 | 0 | 32 | ok | sidecar-root, sidecar-inner | 2dd7b7a490d52ab8c923fc83c8f89266d8103bca9f5f0f425050bb5b4cd40c5a |  |
| `upgrades/neural_research_kits/vendor/K10_Neural_Variable/runtime.js` | js | 1,626 | 33 | crlf | utf-8 | 0 | 0 | 131 | ok | sidecar-root, sidecar-inner | 4b738918fb87424b043a410f08cc6b16f6ffd77a5c4e75e6dd9f96e57f2a58e3 |  |
| `upgrades/neural_research_kits/vendor/K10_Neural_Variable/xor.json` | json | 11,432 | 1159 | lf | utf-8 | 0 | 0 | 32 | ok | sidecar-root, sidecar-inner | 17024f7d4e0d5fa28427edb18e3e5c8a066043734d1eb0b41107c1f96341c4be |  |
| `upgrades/neural_research_kits/vendor/K11_Active_Neural/README.md` | md | 5,683 | 80 | lf | utf-8 | 0 | 0 | 500 | ok | sidecar-root, sidecar-inner | c809a11bb2885aab4da1f94889afb26045af47c1427963791b5e8c8bed3ae034 |  |
| `upgrades/neural_research_kits/vendor/K11_Active_Neural/base-model.json` | json | 5,352 | 463 | lf | utf-8 | 0 | 0 | 30 | ok | sidecar-root, sidecar-inner | 524ca681b1db3943a0374d75aa698063d2a504ea4d556ce7da9788d7e57e0891 |  |
| `upgrades/neural_research_kits/vendor/K11_Active_Neural/expand.js` | js | 3,255 | 73 | crlf | utf-8 | 0 | 0 | 92 | ok | sidecar-root, sidecar-inner | a196cbee74349e83c65e117a68f1a9c291c83fd759a5552c276aae053129d18c |  |
| `upgrades/neural_research_kits/vendor/K11_Active_Neural/learner.js` | js | 4,934 | 109 | crlf | utf-8 | 0 | 0 | 137 | ok | sidecar-root, sidecar-inner | 42f878abb3945b4df7bf158e5b06778dbe53a1d8b2e85a41ef10be63056c3a68 |  |
| `upgrades/neural_research_kits/vendor/K11_Active_Neural/network.js` | js | 4,978 | 103 | lf | utf-8 | 0 | 0 | 132 | ok | sidecar-root, sidecar-inner | c39620de03f992c0b0d31edcfbe7ba61c98e53699d07534448fe8e25656bc9d1 |  |
| `upgrades/neural_research_kits/vendor/K11_Active_Neural/thrice.json` | json | 6,659 | 669 | lf | utf-8 | 0 | 0 | 32 | ok | sidecar-root, sidecar-inner | b409e0cdfeccf94070671fb4cad15d5e0d3b08228972ed09b1a53ee66e1f3abb |  |
| `upgrades/neural_research_kits/vendor/K11_Active_Neural/twice.json` | json | 5,961 | 597 | lf | utf-8 | 0 | 0 | 32 | ok | sidecar-root, sidecar-inner | 598866f1aab0ebf8b9868965e8908036a2c8e40039ad9a571930a6ebf78661c7 |  |
| `upgrades/neural_research_kits/vendor/K12_Ownership_Neural/README.md` | md | 6,209 | 77 | lf | utf-8 | 0 | 0 | 567 | ok | sidecar-root, sidecar-inner | 8ea4e201a82baf93ab974e1b78136808c6c77ad584764a82f9da1174b89f539c |  |
| `upgrades/neural_research_kits/vendor/K12_Ownership_Neural/claim.json` | json | 149,231 | 9798 | lf | utf-8 | 0 | 0 | 27 | ok | sidecar-root, sidecar-inner | 370d11c1951ad9397dad86f83e6b35930eddc07222b9c4b67b99f9494c6e642a |  |
| `upgrades/neural_research_kits/vendor/K12_Ownership_Neural/model.json` | json | 146,875 | 9641 | lf | utf-8 | 0 | 0 | 27 | ok | sidecar-root, sidecar-inner | 445bb2080f249803fc73d0bdb99ebc531e40e7d69c9f0714788038712e147eb6 |  |
| `upgrades/neural_research_kits/vendor/K12_Ownership_Neural/runtime.js` | js | 4,859 | 98 | crlf | utf-8 | 0 | 0 | 144 | ok | sidecar-root, sidecar-inner | 2017d66ae3a56eed0e1e5e279aad6607550a9785ab7422953f9b8af1719259a3 |  |
| `upgrades/neural_research_kits/vendor/vendor_manifest.json` | json | 19,435 | 482 | lf | utf-8 | 0 | 0 | 115 | ok | sidecar-root, sidecar-inner | 031c4067075ec7464202c1eb6b6bb892cb20ad9fb7b3abd71b55bb01305d3ad9 |  |
| `validation/phase_0.json` | json | 2,554 | 115 | lf | utf-8 | 0 | 0 | 91 | ok | original | 5ee413a8ef786e5d9c83147611616d230d7aef2240259e1384f07ac9d2bacdc0 |  |
| `validation/phase_0_report.md` | md | 708 | 8 | lf | utf-8 | 0 | 0 | 164 | ok | original | f2e2bdf58c0ede8261aca60864079dac1088196ea4267cb2e094029a3d239bff |  |
| `validation/phase_1.json` | json | 11,429 | 401 | lf | utf-8 | 0 | 0 | 129 | ok | original | 0ded6fea266aeed1260e28bcbd2d5bdd48eaf947824f6963435c24a20138c1d7 |  |
| `validation/phase_1_report.md` | md | 549 | 7 | lf | utf-8 | 0 | 0 | 176 | ok | original | b52b879ea35e9bd60c8ddf6020dc53da7db01cf363181ad7636e090275c90c1e |  |
| `validation/phase_2.json` | json | 8,025 | 353 | lf | utf-8 | 0 | 0 | 83 | ok | original | 82c06c4f65602a3d4785594e7b1cd5166e9edaeede01d4456cca788523a3d569 |  |
| `validation/phase_2_report.md` | md | 550 | 9 | lf | utf-8 | 0 | 0 | 130 | ok | original | 20e765b1ca2a67d1cbc9607fce0edd444f059b38693be0b780d0e71083e9384a |  |
| `validation/phase_3.json` | json | 4,094 | 166 | lf | utf-8 | 0 | 0 | 143 | ok | original | cec70b74b4aa56d72da69e87a5cdefa16b626112341c6cbff012e1a677dc4fd2 |  |
| `validation/phase_3_report.md` | md | 691 | 8 | lf | utf-8 | 0 | 0 | 161 | ok | original | 49552bab5652a602150d88ad3502eed46a6d6105958f929844039d95ad7eaec2 |  |
| `validation/phase_4.json` | json | 6,330 | 222 | lf | utf-8 | 0 | 0 | 211 | ok | original | e1d8ff308d715cc401990aa1d12314fbd35fec7ba2fdbce388cb4a7a214776f4 |  |
| `validation/phase_4_report.md` | md | 986 | 12 | lf | utf-8 | 0 | 0 | 177 | ok | original | b7f0b285ffaeb67ad878429b07375fa92e1c9e3c97d6083349b9d5e37b27fc37 |  |
| `validation/phase_5.json` | json | 3,224 | 105 | lf | utf-8 | 0 | 0 | 196 | ok | original | 213ee4b87064c3a940810af5cd3c156fba4dd22ed1e381a0d6c9173caed21e26 |  |
| `validation/phase_5_report.md` | md | 665 | 8 | lf | utf-8 | 0 | 0 | 219 | ok | original | 58618ddd6614b44d8f5ff5f7efd3b096755402c2f292829e01ccb999b045ae2a |  |
| `validation/qg1_replay.json` | json | 2,683 | 43 | lf | utf-8 | 0 | 0 | 423 | ok | original | 730d952eee161a2d1560ad34e040870819ce4bb24f5d2131bca48472768bd088 |  |
| `verification/crash_injection/journal_crashkill.jsonl` | jsonl | 660 | 3 | lf | utf-8 | 0 | 0 | 219 | ok | original | 4edc7e23065009252ede04aa69158cf3c6e3436e2fc1f96e31d6b49b3cddb4f9 |  |
| `verification/crash_injection/journal_tamper.jsonl` | jsonl | 880 | 4 | lf | utf-8 | 0 | 0 | 219 | ok | original | 9ab27aa4ae8880a20c97a7b20452e78fa6cab7118313510851d6c0603c55027f |  |
| `verification/crash_injection/journal_tamper.jsonl.bak` | bak | 880 | 4 | lf | utf-8 | 0 | 0 | 219 | ok | original | 9ab27aa4ae8880a20c97a7b20452e78fa6cab7118313510851d6c0603c55027f |  |
| `verification/crash_injection/journal_torn.jsonl` | jsonl | 1,320 | 6 | lf | utf-8 | 0 | 0 | 219 | ok | original | e305790878441c99609722f58200c6695be009d2947de8075097a6235d7a48fb |  |
| `verification/replay/run1.log` | log | 658 | 2 | crlf | utf-8 | 0 | 0 | 455 | ok | original | 6d9edb2c896cc922e8453550b91dd1f787db2b672eb403c30072023d1bb52bb2 |  |
| `verification/replay/run1/artifacts/WNT1.bin` | bin | 96 | - | - | binary | - | - | - | binary-skipped | original | f01a087ad10cb0ec44f7e9d501b76f0704d0b583f4432fefd30614e612403f3d |  |
| `verification/replay/run1/artifacts/WNT1.pub` | pub | 32 | - | - | binary | - | - | - | binary-skipped | original | b98562f184ed608555200e4680e50f24b2519617c562f424d258140e68aab8e8 |  |
| `verification/replay/run1/artifacts/WNT1.sig` | sig | 64 | - | - | binary | - | - | - | binary-skipped | original | db098428910b6200678ab51dee809656a85f3e2aa56b27b085beca569804fe0d |  |
| `verification/replay/run1/artifacts/law.pnrg1` | pnrg1 | 324 | - | - | binary | - | - | - | binary-skipped | original | c4879f73ea7601ae6f3c8a1a8de0c75da585619ddbd8c65914df1970be3eb2e5 |  |
| `verification/replay/run1/artifacts/law_umf.json` | json | 6,340 | 356 | lf | utf-8 | 0 | 0 | 43 | ok | original | fa234b9b57cb304ec54faa6d425b2d0b27a978bcec47479283dbe328b03a2bc2 |  |
| `verification/replay/run1/artifacts/qjournal_1k.jsonl` | jsonl | 20,000 | 20 | lf | utf-8 | 0 | 0 | 1002 | warning | original | 59b9c50085f66cb47024010a5e289bc75567d7271995e11e4d7152f98dd584ff | line 19: 1002 chars (threshold 1000) |
| `verification/replay/run1/artifacts/qjournal_monitor.jsonl` | jsonl | 5,997 | 6 | lf | utf-8 | 0 | 0 | 1001 | warning | original | 8d3fc49dbb909ea128d4559977e996de5e9023af98b83ccd38a94fbdc9b13d4a | line 2: 1001 chars (threshold 1000) |
| `verification/replay/run1/artifacts_digest.json` | json | 17,395 | 584 | lf | utf-8 | 0 | 0 | 210 | ok | original | 282aa5d20610e4c4307484217fc932b5742763b80d53188b8cd1df2904911a8d |  |
| `verification/replay/run1/component-run.json` | json | 781 | 23 | lf | utf-8 | 0 | 0 | 86 | ok | original | d29282d496b54f47c36df07c53ea44b26b36e9733b75c56f2ce838ba01ee9d9a |  |
| `verification/replay/run1/validation/phase_0.json` | json | 2,554 | 115 | lf | utf-8 | 0 | 0 | 91 | ok | original | 5ee413a8ef786e5d9c83147611616d230d7aef2240259e1384f07ac9d2bacdc0 |  |
| `verification/replay/run1/validation/phase_1.json` | json | 11,429 | 401 | lf | utf-8 | 0 | 0 | 129 | ok | original | 0ded6fea266aeed1260e28bcbd2d5bdd48eaf947824f6963435c24a20138c1d7 |  |
| `verification/replay/run1/validation/phase_2.json` | json | 8,025 | 353 | lf | utf-8 | 0 | 0 | 83 | ok | original | 82c06c4f65602a3d4785594e7b1cd5166e9edaeede01d4456cca788523a3d569 |  |
| `verification/replay/run1/validation/phase_3.json` | json | 4,094 | 166 | lf | utf-8 | 0 | 0 | 143 | ok | original | cec70b74b4aa56d72da69e87a5cdefa16b626112341c6cbff012e1a677dc4fd2 |  |
| `verification/replay/run1/validation/phase_4.json` | json | 5,003 | 178 | lf | utf-8 | 0 | 0 | 211 | ok | original | 71f13d71bbbe264fabcb28db1500ba22edd1946a9a62824a05dae27812de0714 |  |
| `verification/replay/run2.log` | log | 658 | 2 | crlf | utf-8 | 0 | 0 | 455 | ok | original | e53f0a73b83fa27b96bf668b322466847233f71cb86702a2a66e323f08d338c5 |  |
| `verification/replay/run2/artifacts/WNT1.bin` | bin | 96 | - | - | binary | - | - | - | binary-skipped | original | f01a087ad10cb0ec44f7e9d501b76f0704d0b583f4432fefd30614e612403f3d |  |
| `verification/replay/run2/artifacts/WNT1.pub` | pub | 32 | - | - | binary | - | - | - | binary-skipped | original | b98562f184ed608555200e4680e50f24b2519617c562f424d258140e68aab8e8 |  |
| `verification/replay/run2/artifacts/WNT1.sig` | sig | 64 | - | - | binary | - | - | - | binary-skipped | original | db098428910b6200678ab51dee809656a85f3e2aa56b27b085beca569804fe0d |  |
| `verification/replay/run2/artifacts/law.pnrg1` | pnrg1 | 324 | - | - | binary | - | - | - | binary-skipped | original | c4879f73ea7601ae6f3c8a1a8de0c75da585619ddbd8c65914df1970be3eb2e5 |  |
| `verification/replay/run2/artifacts/law_umf.json` | json | 6,340 | 356 | lf | utf-8 | 0 | 0 | 43 | ok | original | fa234b9b57cb304ec54faa6d425b2d0b27a978bcec47479283dbe328b03a2bc2 |  |
| `verification/replay/run2/artifacts/qjournal_1k.jsonl` | jsonl | 20,000 | 20 | lf | utf-8 | 0 | 0 | 1002 | warning | original | 59b9c50085f66cb47024010a5e289bc75567d7271995e11e4d7152f98dd584ff | line 19: 1002 chars (threshold 1000) |
| `verification/replay/run2/artifacts/qjournal_monitor.jsonl` | jsonl | 5,997 | 6 | lf | utf-8 | 0 | 0 | 1001 | warning | original | 8d3fc49dbb909ea128d4559977e996de5e9023af98b83ccd38a94fbdc9b13d4a | line 2: 1001 chars (threshold 1000) |
| `verification/replay/run2/artifacts_digest.json` | json | 17,395 | 584 | lf | utf-8 | 0 | 0 | 210 | ok | original | 282aa5d20610e4c4307484217fc932b5742763b80d53188b8cd1df2904911a8d |  |
| `verification/replay/run2/component-run.json` | json | 781 | 23 | lf | utf-8 | 0 | 0 | 86 | ok | original | 6e8de969e98c33e5a3bf0ee40b76e3fdf3e191115f45dca30dfb9bf300b3c94c |  |
| `verification/replay/run2/validation/phase_0.json` | json | 2,554 | 115 | lf | utf-8 | 0 | 0 | 91 | ok | original | 5ee413a8ef786e5d9c83147611616d230d7aef2240259e1384f07ac9d2bacdc0 |  |
| `verification/replay/run2/validation/phase_1.json` | json | 11,429 | 401 | lf | utf-8 | 0 | 0 | 129 | ok | original | 0ded6fea266aeed1260e28bcbd2d5bdd48eaf947824f6963435c24a20138c1d7 |  |
| `verification/replay/run2/validation/phase_2.json` | json | 8,025 | 353 | lf | utf-8 | 0 | 0 | 83 | ok | original | 82c06c4f65602a3d4785594e7b1cd5166e9edaeede01d4456cca788523a3d569 |  |
| `verification/replay/run2/validation/phase_3.json` | json | 4,094 | 166 | lf | utf-8 | 0 | 0 | 143 | ok | original | cec70b74b4aa56d72da69e87a5cdefa16b626112341c6cbff012e1a677dc4fd2 |  |
| `verification/replay/run2/validation/phase_4.json` | json | 5,003 | 178 | lf | utf-8 | 0 | 0 | 211 | ok | original | a57badfd7500aeb88a99293cd5b1a3b2163df831bc22a6c4fc52e2e57206990d |  |
| `verification/replay/run3.log` | log | 658 | 2 | crlf | utf-8 | 0 | 0 | 455 | ok | original | a26812ac79176b30e5a43be99feca2276e7631339560e42267817ed1b92d1af8 |  |
| `verification/replay/run3/artifacts/WNT1.bin` | bin | 96 | - | - | binary | - | - | - | binary-skipped | original | f01a087ad10cb0ec44f7e9d501b76f0704d0b583f4432fefd30614e612403f3d |  |
| `verification/replay/run3/artifacts/WNT1.pub` | pub | 32 | - | - | binary | - | - | - | binary-skipped | original | b98562f184ed608555200e4680e50f24b2519617c562f424d258140e68aab8e8 |  |
| `verification/replay/run3/artifacts/WNT1.sig` | sig | 64 | - | - | binary | - | - | - | binary-skipped | original | db098428910b6200678ab51dee809656a85f3e2aa56b27b085beca569804fe0d |  |
| `verification/replay/run3/artifacts/law.pnrg1` | pnrg1 | 324 | - | - | binary | - | - | - | binary-skipped | original | c4879f73ea7601ae6f3c8a1a8de0c75da585619ddbd8c65914df1970be3eb2e5 |  |
| `verification/replay/run3/artifacts/law_umf.json` | json | 6,340 | 356 | lf | utf-8 | 0 | 0 | 43 | ok | original | fa234b9b57cb304ec54faa6d425b2d0b27a978bcec47479283dbe328b03a2bc2 |  |
| `verification/replay/run3/artifacts/qjournal_1k.jsonl` | jsonl | 20,000 | 20 | lf | utf-8 | 0 | 0 | 1002 | warning | original | 59b9c50085f66cb47024010a5e289bc75567d7271995e11e4d7152f98dd584ff | line 12: 1002 chars (threshold 1000) |
| `verification/replay/run3/artifacts/qjournal_monitor.jsonl` | jsonl | 5,997 | 6 | lf | utf-8 | 0 | 0 | 1001 | ok | original | 8d3fc49dbb909ea128d4559977e996de5e9023af98b83ccd38a94fbdc9b13d4a |  |
| `verification/replay/run3/artifacts_digest.json` | json | 17,395 | 584 | lf | utf-8 | 0 | 0 | 210 | ok | original | 282aa5d20610e4c4307484217fc932b5742763b80d53188b8cd1df2904911a8d |  |
| `verification/replay/run3/component-run.json` | json | 781 | 23 | lf | utf-8 | 0 | 0 | 86 | ok | original | 9ebe240f0c80acff60eae8e42f72ed1f039d0c9b77269da439cc0a329355e11f |  |
| `verification/replay/run3/validation/phase_0.json` | json | 2,554 | 115 | lf | utf-8 | 0 | 0 | 91 | ok | original | 5ee413a8ef786e5d9c83147611616d230d7aef2240259e1384f07ac9d2bacdc0 |  |
| `verification/replay/run3/validation/phase_1.json` | json | 11,429 | 401 | lf | utf-8 | 0 | 0 | 129 | ok | original | 0ded6fea266aeed1260e28bcbd2d5bdd48eaf947824f6963435c24a20138c1d7 |  |
| `verification/replay/run3/validation/phase_2.json` | json | 8,025 | 353 | lf | utf-8 | 0 | 0 | 83 | ok | original | 82c06c4f65602a3d4785594e7b1cd5166e9edaeede01d4456cca788523a3d569 |  |
| `verification/replay/run3/validation/phase_3.json` | json | 4,094 | 166 | lf | utf-8 | 0 | 0 | 143 | ok | original | cec70b74b4aa56d72da69e87a5cdefa16b626112341c6cbff012e1a677dc4fd2 |  |
| `verification/replay/run3/validation/phase_4.json` | json | 5,003 | 178 | lf | utf-8 | 0 | 0 | 211 | ok | original | 2c947d7b14c487850a743154c796a4ac534cdd7ce5caa02dd180178b90b43961 |  |
| `verification/smoke1/artifacts/WNT1.bin` | bin | 96 | - | - | binary | - | - | - | binary-skipped | original | c3eec394672af1a29ee0ee615bfbec5003ff087bb33b65276a0bb043fb188563 |  |
| `verification/smoke1/artifacts/WNT1.pub` | pub | 32 | - | - | binary | - | - | - | binary-skipped | original | 239160e6fea8d010658e84e64e179c84229cdad1e32cb4877fa4e6fe2f863531 |  |
| `verification/smoke1/artifacts/WNT1.sig` | sig | 64 | - | - | binary | - | - | - | binary-skipped | original | 97000bf18b5a8240de6309e186c27d0ef7fd0660cde22a8f9e0baf6d44d2236c |  |
| `verification/smoke1/artifacts/law.pnrg1` | pnrg1 | 108 | - | - | binary | - | - | - | binary-skipped | original | 53ad0cce41ac453499392d742f63ce470ca651fcd9fd31ce372fa32c73393fde |  |
| `verification/smoke1/artifacts/law_umf.json` | json | 3,687 | 191 | lf | utf-8 | 0 | 0 | 42 | ok | original | b39fe8f5a668cb1fc559bf66b9105fb28baea361babe423bcb69b6c4984f0b91 |  |
| `verification/smoke1/artifacts/qjournal_1k.jsonl` | jsonl | 100,161 | 100 | lf | utf-8 | 0 | 0 | 1005 | ok | original | 9e8e330873dce29ce45716fe8cbb9c5ec6774f0c7c9a09aa88b26d0d5f7f42ae |  |
| `verification/smoke1/artifacts/qjournal_monitor.jsonl` | jsonl | 997 | 1 | lf | utf-8 | 0 | 0 | 996 | ok | original | 6209df286a0d8e7216800319748c0dc14528477f9bdea27d87a27d54622a3fe8 |  |
| `verification/smoke1/artifacts_digest.json` | json | 15,835 | 534 | lf | utf-8 | 0 | 0 | 210 | ok | original | 07e4e865f42426edd5b1991cf793a09f82b215446d4aefcb14dec1d60469db3b |  |
| `verification/smoke1/component-run.json` | json | 783 | 23 | lf | utf-8 | 0 | 0 | 86 | ok | original | aa9cde66e079086feae77ff8e5e751d5ff82e0fef5499d08fce2c9d4598c8fe5 |  |
| `verification/smoke1/validation/phase_0.json` | json | 2,596 | 115 | lf | utf-8 | 0 | 0 | 91 | ok | original | f64ed6a18ebbbc41235a85bf322325afed31d26087da8d1d38544a6991829d9d |  |
| `verification/smoke1/validation/phase_1.json` | json | 10,719 | 376 | lf | utf-8 | 0 | 0 | 129 | ok | original | 2a5a6e627966a4f4df7e94a35f48f12e642c1e9084544892a620bda1f479d3a8 |  |
| `verification/smoke1/validation/phase_2.json` | json | 6,477 | 262 | lf | utf-8 | 0 | 0 | 83 | ok | original | 8ee0cbf79763ce01d58bf8991e45449863c1944844184dfb11f8099dc604e134 |  |
| `verification/smoke1/validation/phase_3.json` | json | 4,866 | 210 | lf | utf-8 | 0 | 0 | 85 | ok | original | 02aaea10b5863172305e761762b14808461a0b224ae22e2f8353e2b2bb75ce3d |  |
| `verification/smoke1/validation/phase_4.json` | json | 5,112 | 184 | lf | utf-8 | 0 | 0 | 211 | ok | original | 61b0b3b925f9186e5538d1682bb4bf707f06e42c37dfcf0186884f8da2c66a99 |  |
| `verification/smoke2/artifacts/WNT1.bin` | bin | 96 | - | - | binary | - | - | - | binary-skipped | original | b515464fa389918a40b2ac9595115b9c89fbc7c38687fe302f5690a4c1c3f77f |  |
| `verification/smoke2/artifacts/WNT1.pub` | pub | 32 | - | - | binary | - | - | - | binary-skipped | original | 239160e6fea8d010658e84e64e179c84229cdad1e32cb4877fa4e6fe2f863531 |  |
| `verification/smoke2/artifacts/WNT1.sig` | sig | 64 | - | - | binary | - | - | - | binary-skipped | original | cdc0b51dda5fb44619cd78f7fa1d4edc8495eb6f4e028c47c79fbeebd0057cd8 |  |
| `verification/smoke2/artifacts/law.pnrg1` | pnrg1 | 324 | - | - | binary | - | - | - | binary-skipped | original | c4879f73ea7601ae6f3c8a1a8de0c75da585619ddbd8c65914df1970be3eb2e5 |  |
| `verification/smoke2/artifacts/law_umf.json` | json | 6,340 | 356 | lf | utf-8 | 0 | 0 | 43 | ok | original | fa234b9b57cb304ec54faa6d425b2d0b27a978bcec47479283dbe328b03a2bc2 |  |
| `verification/smoke2/artifacts/qjournal_1k.jsonl` | jsonl | 40,085 | 40 | lf | utf-8 | 0 | 0 | 1004 | ok | original | aab4aa9146cd34f8d3bfacfbfd07d86d39b895a94874a6a4db0af7da184e8a95 |  |
| `verification/smoke2/artifacts/qjournal_monitor.jsonl` | jsonl | 5,013 | 5 | lf | utf-8 | 0 | 0 | 1003 | ok | original | 0c92d6e4043817088694b54222810e9605f686a20198dedb55855e5f4723c326 |  |
| `verification/smoke2/artifacts_digest.json` | json | 17,128 | 577 | lf | utf-8 | 0 | 0 | 210 | ok | original | 36577892a27f15b43754f498912c601cfd3f6f8731ec620ceec292e07ed5dcdd |  |
| `verification/smoke2/component-run.json` | json | 782 | 23 | lf | utf-8 | 0 | 0 | 86 | ok | original | 2ac9b72aece1da6c0ad128708f7e15a3d9527437d6bf4f074fb0779eff98ac54 |  |
| `verification/smoke2/validation/phase_0.json` | json | 2,554 | 115 | lf | utf-8 | 0 | 0 | 91 | ok | original | 5ee413a8ef786e5d9c83147611616d230d7aef2240259e1384f07ac9d2bacdc0 |  |
| `verification/smoke2/validation/phase_1.json` | json | 11,429 | 401 | lf | utf-8 | 0 | 0 | 129 | ok | original | 0ded6fea266aeed1260e28bcbd2d5bdd48eaf947824f6963435c24a20138c1d7 |  |
| `verification/smoke2/validation/phase_2.json` | json | 8,026 | 353 | lf | utf-8 | 0 | 0 | 83 | ok | original | f2557e4e6d4451fb797d5112584ace290bc1902790b6d3089cd3ece6ab352934 |  |
| `verification/smoke2/validation/phase_3.json` | json | 4,225 | 178 | lf | utf-8 | 0 | 0 | 85 | ok | original | 9b66ed91829c22e7cd2563d7fde5993903b6c86f62d951c581d21a1588e91167 |  |
| `verification/smoke2/validation/phase_4.json` | json | 5,006 | 178 | lf | utf-8 | 0 | 0 | 211 | ok | original | 62a0bf37dbfbf34e4e74c5b54388fad915b90310a34372a344a4796abc729156 |  |
| `verification/smoke3/artifacts/WNT1.bin` | bin | 96 | - | - | binary | - | - | - | binary-skipped | original | f01a087ad10cb0ec44f7e9d501b76f0704d0b583f4432fefd30614e612403f3d |  |
| `verification/smoke3/artifacts/WNT1.pub` | pub | 32 | - | - | binary | - | - | - | binary-skipped | original | b98562f184ed608555200e4680e50f24b2519617c562f424d258140e68aab8e8 |  |
| `verification/smoke3/artifacts/WNT1.sig` | sig | 64 | - | - | binary | - | - | - | binary-skipped | original | db098428910b6200678ab51dee809656a85f3e2aa56b27b085beca569804fe0d |  |
| `verification/smoke3/artifacts/law.pnrg1` | pnrg1 | 324 | - | - | binary | - | - | - | binary-skipped | original | c4879f73ea7601ae6f3c8a1a8de0c75da585619ddbd8c65914df1970be3eb2e5 |  |
| `verification/smoke3/artifacts/law_umf.json` | json | 6,340 | 356 | lf | utf-8 | 0 | 0 | 43 | ok | original | fa234b9b57cb304ec54faa6d425b2d0b27a978bcec47479283dbe328b03a2bc2 |  |
| `verification/smoke3/artifacts/qjournal_1k.jsonl` | jsonl | 20,000 | 20 | lf | utf-8 | 0 | 0 | 1002 | ok | original | 59b9c50085f66cb47024010a5e289bc75567d7271995e11e4d7152f98dd584ff |  |
| `verification/smoke3/artifacts/qjournal_monitor.jsonl` | jsonl | 5,997 | 6 | lf | utf-8 | 0 | 0 | 1001 | ok | original | 8d3fc49dbb909ea128d4559977e996de5e9023af98b83ccd38a94fbdc9b13d4a |  |
| `verification/smoke3/artifacts_digest.json` | json | 17,441 | 585 | lf | utf-8 | 0 | 0 | 210 | ok | original | be57f570bb1e6b660b5c87b8fcc0b8595941499117119acb331fb5394ecb37ba |  |
| `verification/smoke3/component-run.json` | json | 781 | 23 | lf | utf-8 | 0 | 0 | 86 | ok | original | 2ab7dbe39c2a1c758f6170a12b6d58269dc91e29c80b0f7e30e6f0393a506425 |  |
| `verification/smoke3/validation/phase_0.json` | json | 2,554 | 115 | lf | utf-8 | 0 | 0 | 91 | ok | original | 5ee413a8ef786e5d9c83147611616d230d7aef2240259e1384f07ac9d2bacdc0 |  |
| `verification/smoke3/validation/phase_1.json` | json | 11,429 | 401 | lf | utf-8 | 0 | 0 | 129 | ok | original | 0ded6fea266aeed1260e28bcbd2d5bdd48eaf947824f6963435c24a20138c1d7 |  |
| `verification/smoke3/validation/phase_2.json` | json | 8,025 | 353 | lf | utf-8 | 0 | 0 | 83 | ok | original | 82c06c4f65602a3d4785594e7b1cd5166e9edaeede01d4456cca788523a3d569 |  |
| `verification/smoke3/validation/phase_3.json` | json | 4,094 | 166 | lf | utf-8 | 0 | 0 | 143 | ok | original | cec70b74b4aa56d72da69e87a5cdefa16b626112341c6cbff012e1a677dc4fd2 |  |
| `verification/smoke3/validation/phase_4.json` | json | 5,004 | 178 | lf | utf-8 | 0 | 0 | 211 | ok | original | 17d6480370e65caa74c504ee3af116601eb5784a29fd472f4a5fd48775d94c41 |  |

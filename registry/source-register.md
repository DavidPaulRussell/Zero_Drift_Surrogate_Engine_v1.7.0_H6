# B01 — Source Register (RG1)

Total sources: 32 (1 spec, 1 atlas, 1 fixture, 1 config, 27 paired vault locations, 1 locator policy).

| ID | Classification | Type | Reference | Verification |
|---|---|---|---|---|
| SRC-SPEC-001 | source-stated | institutional_master_prompt | 01_Modular_Master_Prompts_001_041/01_Zero_Drift_Surrogate_Engine_Maste | file hash verified against attachment MANIFEST.json |
| SRC-ATLAS-001 | source-stated | portfolio_index | 00_Atlas_and_Index/00_Master_Portfolio_Index_Dependency_Matrix_UMF_8S_ | verified in v2.0 package manifest |
| SRC-FIXTURE-B01 | implementation-choice | authored_synthetic_fixture | benchmarks/datasets.py | content hashes recorded in benchmarks/manifest.json and verified at preflight |
| SRC-CONFIG-B01 | implementation-choice | versioned_configuration | config.json | hashed in preflight/report.json and component-run.json |
| SRC-PV-P06334 | vault-context | prompt_workflow_vault_location | P06334 | cards read in v2.0 portfolio build; external locators inside cards NOT dereferenced (PRIMA |
| SRC-PV-P03817 | vault-context | prompt_workflow_vault_location | P03817 | cards read in v2.0 portfolio build; external locators inside cards NOT dereferenced (PRIMA |
| SRC-FF-D00333 | vault-context (archive-reported) | finished_future_programme | D00333 | all 12 component cards read during v2.0 portfolio build; archive-reported verdict NOT used |
| SRC-FF-D00097 | vault-context (archive-reported) | finished_future_programme | D00097 | all 12 component cards read during v2.0 portfolio build; archive-reported verdict NOT used |
| SRC-FF-D00324 | vault-context (archive-reported) | finished_future_programme | D00324 | all 12 component cards read during v2.0 portfolio build; archive-reported verdict NOT used |
| SRC-FF-D00257 | vault-context (archive-reported) | finished_future_programme | D00257 | all 12 component cards read during v2.0 portfolio build; archive-reported verdict NOT used |
| SRC-PV-P01021 | vault-context | prompt_workflow_vault_location | P01021 | cards read in v2.0 portfolio build; external locators inside cards NOT dereferenced (PRIMA |
| SRC-FF-D00076 | vault-context (archive-reported) | finished_future_programme | D00076 | all 12 component cards read during v2.0 portfolio build; archive-reported verdict NOT used |
| SRC-FF-D00357 | vault-context (archive-reported) | finished_future_programme | D00357 | all 12 component cards read during v2.0 portfolio build; archive-reported verdict NOT used |
| SRC-FF-D00328 | vault-context (archive-reported) | finished_future_programme | D00328 | all 12 component cards read during v2.0 portfolio build; archive-reported verdict NOT used |
| SRC-FF-D00084 | vault-context (archive-reported) | finished_future_programme | D00084 | all 12 component cards read during v2.0 portfolio build; archive-reported verdict NOT used |
| SRC-PV-P08119 | vault-context | prompt_workflow_vault_location | P08119 | cards read in v2.0 portfolio build; external locators inside cards NOT dereferenced (PRIMA |
| SRC-FF-D00337 | vault-context (archive-reported) | finished_future_programme | D00337 | all 12 component cards read during v2.0 portfolio build; archive-reported verdict NOT used |
| SRC-FF-D00093 | vault-context (archive-reported) | finished_future_programme | D00093 | all 12 component cards read during v2.0 portfolio build; archive-reported verdict NOT used |
| SRC-FF-D00197 | vault-context (archive-reported) | finished_future_programme | D00197 | all 12 component cards read during v2.0 portfolio build; archive-reported verdict NOT used |
| SRC-PV-P02269 | vault-context | prompt_workflow_vault_location | P02269 | cards read in v2.0 portfolio build; external locators inside cards NOT dereferenced (PRIMA |
| SRC-PV-P11515 | vault-context | prompt_workflow_vault_location | P11515 | cards read in v2.0 portfolio build; external locators inside cards NOT dereferenced (PRIMA |
| SRC-PV-P09231 | vault-context | prompt_workflow_vault_location | P09231 | cards read in v2.0 portfolio build; external locators inside cards NOT dereferenced (PRIMA |
| SRC-FF-D00433 | vault-context (archive-reported) | finished_future_programme | D00433 | all 12 component cards read during v2.0 portfolio build; archive-reported verdict NOT used |
| SRC-PV-P05132 | vault-context | prompt_workflow_vault_location | P05132 | cards read in v2.0 portfolio build; external locators inside cards NOT dereferenced (PRIMA |
| SRC-PV-P10840 | vault-context | prompt_workflow_vault_location | P10840 | cards read in v2.0 portfolio build; external locators inside cards NOT dereferenced (PRIMA |
| SRC-PV-P01813 | vault-context | prompt_workflow_vault_location | P01813 | cards read in v2.0 portfolio build; external locators inside cards NOT dereferenced (PRIMA |
| SRC-PV-P08118 | vault-context | prompt_workflow_vault_location | P08118 | cards read in v2.0 portfolio build; external locators inside cards NOT dereferenced (PRIMA |
| SRC-PV-P02607 | vault-context | prompt_workflow_vault_location | P02607 | cards read in v2.0 portfolio build; external locators inside cards NOT dereferenced (PRIMA |
| SRC-PV-P11513 | vault-context | prompt_workflow_vault_location | P11513 | cards read in v2.0 portfolio build; external locators inside cards NOT dereferenced (PRIMA |
| SRC-PV-P07084 | vault-context | prompt_workflow_vault_location | P07084 | cards read in v2.0 portfolio build; external locators inside cards NOT dereferenced (PRIMA |
| SRC-PV-P11522 | vault-context | prompt_workflow_vault_location | P11522 | cards read in v2.0 portfolio build; external locators inside cards NOT dereferenced (PRIMA |
| SRC-LOCATOR-POLICY | observed | verification_status |  | PRIMARY_SOURCE_UNVERIFIED for external URLs in vault cards (no network dereference perform |

All external locators embedded in Prompt-Vault and Finished-Future cards are flagged `PRIMARY_SOURCE_UNVERIFIED`; none were dereferenced in this run.

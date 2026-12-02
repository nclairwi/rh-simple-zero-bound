# RH-conditional simple-zero certificate refinement

**Nik Clair-Williams, with GPT-6.2 Astra (OpenAI) through Codex.**

Research checkpoint: 29 November 2026 (Pacific). Public repository prepared 2 December 2026.

**This is a certificate refinement, not a current leaderboard-record claim.** The project source ledger inspected on 2 December 2026 contains Knausgård's higher **71.4626%** entry. See the [dated source-ledger snapshot](docs/LEADERBOARD_SNAPSHOT_2026-12-02.json) and [newer submission metadata](docs/NEWER_UPSTREAM_SUBMISSION.json). The historical 71.46% comparison in the proof is a fixed baseline, not a live record. RH remains an explicit assumption.

**Current status: the complete RH-conditional asymptotic theorem has passed Lean, and the independent exact-statement comparison passed.** All 26 main modules and the final counting statements compiled successfully. The two conditional conclusions depend only on `propext`, `Classical.choice`, and `Quot.sound`; RH is an explicit hypothesis. The additional standalone Lean and Nanoda full-export replays were terminated with SIGKILL before either returned a verdict. A memory-conscious Nanoda retry was also terminated. These interrupted runs are not counted as successful verification; the full-export replay step remains unfinished.

The proved statement is an RH-conditional asymptotic lower bound of **71.46088%** for simple zeros. A new Gram-factor certificate supports the target using the **original analytic framework and residual estimate**. This removes the need for the unintegrated median/diagonal estimate from the earlier attempt.

The exact finite distinct-zero bound is 0.8573168446744711…; applying the elementary inequality `N_s ≥ 2 N_d − N` gives 0.7146336893489422…. We retain the more conservative target **893261 / 1250000 = 0.7146088**.

Read [the proof note](formal/PROOF_NOTE.md) for the precise theorem, attribution, finite inequality, normalizations, and status limits. The compact proof source is [Candidate.lean](formal/Candidate.lean). The current attempt inherits Knausgård's analytic argument; its contribution is a numerical certificate refinement.

## Attribution

**GPT-6.2 Astra**, used through **OpenAI Codex** in collaboration with **Nik Clair-Williams**, is credited for the numerical refinement, code and proof integration, verification work, and documentation. The analytic framework remains **Kristian Muri Knausgård's**, with direct mathematical inputs from **Yuanda Xu** and **H. M. Bui and D. R. Heath-Brown**.

[ACKNOWLEDGMENTS.md](ACKNOWLEDGMENTS.md) credits the direct mathematical sources, earlier foundations, formal-proof and numerical-software communities, and upstream AI assistance. [NOTICE](NOTICE), [LICENSE](LICENSE), and the original source preserve the upstream attribution and Apache-2.0 license. The recorded proof-source hashes are unchanged by publication. Attribution does not imply review or endorsement by the credited parties.

The results below are preserved evidence from the original research run, not a new successful replay performed by publishing this repository. The separate `formal/work/StatementReference.lean` contains specification-only axioms for the comparator; it is never imported into the actual proof, whose axiom closure is audited independently.

## Checks completed

- All 26 original expanded source chunks matched their upstream checksums.
- Revised factors were rounded to exact 32-bit dyadic rationals.
- Every residual and trace in the finite bound was evaluated exactly.
- All **174,881** symmetric Gram entries matched an independent integer dot-product calculation.
- The compact source decoded exactly into all **1,428** revised factor rows.
- All eleven numerical matrix proofs, their combined certificate, all 26 main modules, and both final RH-conditional counting statements passed Lean. `formal/work/SourceTail.log` records the final axiom-dependency output.
- The final statements with the exact rational constant written directly in their types also passed. `formal/lean_elaboration_receipt.json` records that completed statement and axiom audit.
- The independent matcher accepted both exact target statements, their primitive definitions, and the permitted axiom closure. `formal/matched_export_manifest.json` records the fingerprints and exit-zero result; `formal/work/statement_match.log` contains the verdict.
- Standalone full-export replay did not finish: `formal/lean_export_replay_result.json` and `formal/nanoda_export_replay_result.json` each record termination by signal 9. No successful both-kernel `formal/verification_receipt.json` was produced. The process measurements suggest resource pressure, but signal 9 alone does not establish why the processes were killed.
- Latest build results are in `formal/build_serial_transport.log` and `formal/work/build_results.json`. Earlier logs preserve completed numerical checks and unsuccessful memory, module-layout, and reference-format attempts.

The frozen earlier experiment and its failed larger SDP search are preserved in `EARLIER_ATTEMPT.md` and the original research files. They are separate from the revised certificate.

## Reproduce

The key proof sources, acknowledgments, and verification receipts are browsable in this repository. **The downloadable archives are prepared in a draft release and are not yet public.** Publication of the complete expanded sources, numerical research caches, historical logs, and frozen exports is awaiting the owner's explicit approval. When published on the [Releases page](https://github.com/nclairwi/rh-simple-zero-bound/releases), extract **RH_Simple_Zero_Public_Source.zip** into a separate directory and run the commands below from its `rh-simple-zero-bound` directory. The companion frozen proof-export archive will support replay without rebuilding the source modules.

Python 3.11 or later, NumPy, SciPy, and zstandard are needed. The pinned Lean runtime downloads several gigabytes and requires substantial scratch space.

Install the packages in `requirements.txt`. Completion within any challenge worker's resource limits has not been established. The compact source is **2,042,585 bytes**; submission size and resource limits must be checked against the platform's current contract. The locally checked headline theorems retain RH explicitly; unconditional board wrappers also require the board's foundation linking and replay.

```bash
python3 formal/setup_runtime.py
python3 formal/configure_runtime.py
python3 formal/expand_source.py
python3 formal/make_candidate.py
python3 formal/prepare_noinfo.py
python3 formal/split_numeric_run.py
python3 formal/prepare_numeric_core.py
python3 formal/prepare_noinfo.py
python3 formal/adapt_transport_modules.py
python3 formal/split_command_sections.py
python3 formal/audit_modular_source.py
python3 formal/build_serial.py
python3 formal/replay.py
```

The bundle includes the exact revised certificate and baseline caches. To regenerate the numerical search and checks:

```bash
python3 formal/polish_factors.py
python3 formal/check_polished.py
python3 formal/check_gram_independently.py
```

The numerical search is not a proof. Only exact certificate evaluation, successful elaboration, axiom checks, and independent replay support the corresponding verification claims. `formal/replay.py` exports the explicitly RH-conditional statements, with the exact rational constant written directly in their types.

`formal/replay_existing_export.py` is the recovery workflow used after correcting the independent reference declaration format. It verifies the unchanged candidate export against `formal/candidate_export_manifest.json`, re-exports the reference, and still runs the full statement matcher and both proof kernels. It requires that existing local export; fresh reproduction uses the complete pipeline above. The reference file's unproved specification axioms are never imported by the candidate proof.

`formal/check_export_kernel.py` runs one complete, previously matched export with resource monitoring. Its Nanoda retry uses documented glibc allocator settings to return freed memory sooner; the pinned checker and strict three-axiom policy are unchanged. The retry still did not finish.

The companion `RH_Simple_Zero_Proof_Exports.tar.gz` preserves both complete exported environments, fingerprints, logs, and a portable replay helper. It allows another reviewer to attempt the independent checks with more resources without rebuilding the proof modules. Its README describes the exact completed and unfinished checks.

No upstream submission or claim of external acceptance has been made in this update. The 72% target and almost-all simplicity are not established.

The large `.ndjson` exports and downloaded runtime are not included in Git; their fingerprints are preserved in the manifests. Python pickle files are research caches, not kernel proof objects: load only trusted copies. Cite this work using [CITATION.cff](CITATION.cff) and credit the upstream mathematical authors.

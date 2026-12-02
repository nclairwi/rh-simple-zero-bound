# A refined certificate for simple zeta zeros

Prepared for Nik Clair-Williams, 29 November 2026.

**Validation status:** Lean has accepted the complete RH-conditional theorem, including all eleven matrix calculations, the combined certificate checks (`cert_check` and `cert_finalOK'`), all 26 main modules, and the two final counting statements. The final counting statements report only `propext`, `Classical.choice`, and `Quot.sound` as axiom dependencies, with RH supplied explicitly as a hypothesis. The independent exact-statement, primitive-definition, and actual-axiom comparison also passed. Additional standalone Lean and Nanoda full-export replays were terminated by SIGKILL without a verdict; a memory-conscious Nanoda retry was also terminated. Those replays remain unfinished and are not claimed as successful checks.

## Precise target

Assuming the Riemann hypothesis, for every real ε > 0, all sufficiently large T satisfy

\[
\left(\frac{893261}{1250000}-\varepsilon\right)N(T,2T)
\le N_s(T,2T),
\]

and the same inequality holds with the intervals (0,T]. Here N counts nontrivial zeta zeros with multiplicity, while N_s counts simple zeros. The rational constant is 0.7146088, or **71.46088%**. This is an asymptotic statement; it is not a claim about every finite interval.

## What closes the previous analytic gap

The earlier candidate used a sharper residual estimate that had not been connected to the complete analytic proof. The new candidate uses the **original residual estimate** in the existing proof. It changes the numerical Gram factors and the rational threshold, while retaining the moment identities, admissible functions, localization constraints, and analytic transfer theorems.

The starting point is Kristian Muri Knausgård's repository-listed 71.46% certificate:

- Repository: https://github.com/josusanmartin/riemann
- Source: `submissions/knausgard-rh-hat16-simple-7146/proof/Solution.lean`
- Pinned commit: `cf8b7c25f199e3f535a0d823c0fdbc012420b0fd`
- Original source SHA-256: `1b38e9f8b7bca087a71ea1e242a95afa366c759931303cb077039c6b39a9ed75`

The analytic work and its attribution remain Knausgård's, including the use of Xu's mixed moments and the Bui–Heath-Brown mollified moments. Our contribution is a small numerical refinement of the certificate and its verification work. This is not a new proof of the Riemann hypothesis.

## The finite inequality

The existing framework splits normalized zero moments into three multiplicity classes. Write the real moment coordinates as I_c(k), c = 0,1,2. For known total moments,

\[
I_0(k)+I_1(k)+I_2(k)=O_k,
\qquad |I_c(k)|\le B_k.
\]

These are identities and bounds at the limiting moment stage. The upstream analytic theorem handles the asymptotic errors when returning to zero counts.

After subtracting the nonnegative matrix and scalar terms, the finite objective is bounded below by a trace term plus \(\sum_{k,c}v_c(k)I_c(k)\). For known total moments, use the identity

\[
\sum_c v_cI_c
=v_2O+(v_0-v_2)I_0+(v_1-v_2)I_1.
\]

Therefore

\[
\sum_c v_cI_c\ge v_2O-
B\bigl(|v_0-v_2|+|v_1-v_2|\bigr).
\]

For a coordinate whose total moment is unavailable, the ordinary triangle inequality gives

\[
\sum_c v_cI_c\ge-B\sum_c|v_c|.
\]

Summing these inequalities gives exactly the original checker's bound

\[
\kappa_d\le\beta-E.
\]

No median envelope or additional diagonal-positivity lemma is needed for the revised certificate.

## Exact numerical certificate

Each matrix is represented as \(F_jF_j^\top\), with every entry of F_j an integer divided by \(2^{32}\). Thus positive semidefiniteness follows algebraically. There are 11 blocks, of sizes

135, 157, 157, 45, 45, 45, 36, 36, 36, 368, 368.

The three nonnegative scalar multipliers are unchanged from the upstream certificate. The factor grids, moment normalizations, factor-of-two conventions for symmetric coordinates, and the class weights (1, 1/2, 0) are retained.

A numerical least-squares step was used only to *find* new factors. The factors were then rounded to integers and all block coefficients, traces, and residual penalties were recalculated using exact integers and rational numbers. The optimizer's reported objective is not part of the proof.

The exact finite calculation, with decimals shown only for readability, is:

| Quantity | Value |
|---|---:|
| Trace contribution | 0.1463861573417841 |
| Known-moment correction | 0.7109310041097886 |
| Residual penalty E | 0.0000003167771015812999 |
| Certified finite distinct-zero lower bound β−E | 0.8573168446744711 |
| Distinct-zero target | 0.8573044 |
| Simple-zero value obtained from the finite bound | 0.7146336893489422 |
| Claimed simple-zero target | 0.7146088 |

The exact fractions are in `polished_exact.json`; no conclusion relies on these rounded decimal displays. The original residual penalty was about 0.00001709787020964925. The revised penalty is roughly 54 times smaller.

The compact source has also been decoded back into all 1,428 factor rows and compared exactly to the checked data. The original 26 source chunks were reconstructed and their byte lengths and FNV checksums matched before modification. A SHA-256 manifest records the revised source and chunks.

## Returning to zeros of the zeta function

The upstream theorem `Distinct67.verification_lemma`, together with its verified moment and admissibility hypotheses, turns a valid certificate at

\[
\kappa_d=\frac{8573044}{10000000}
\]

into the asymptotic distinct-zero bound. The theorem `Distinct67.record_of_bound` supplies the dyadic and cumulative interval statements under RH.

For every zero of multiplicity m, its contribution satisfies

\[
2\le m+\mathbf{1}_{m=1}.
\]

Summing gives \(2N_d\le N+N_s\). The critical-line distinct count is at most N_d, so the same conversion applies to the upstream count. Applying the distinct bound with ε/2 gives

\[
N_s\ge\left(2\kappa_d-1-\varepsilon\right)N
=\left(\frac{893261}{1250000}-\varepsilon\right)N.
\]

The final Lean statements `conditional_simple_bound` and `conditional_simple_bound_cumulative` explicitly take `hRH : RiemannHypothesis`. Both compiled successfully and report only the three standard Lean axioms listed above. The board-format wrappers additionally reference the upstream RH foundation interface; checking those wrappers unconditionally requires linking and replaying that foundation, as the board's verifier does.

## Verification files and reproducibility

- `Candidate.lean`: complete, compact board-format source, with original attribution retained.
- `work/SourceTail.lean`: explicit RH-conditional conclusions for the modular build.
- `work/FinalAudit.lean`: final proved statements with the rational constant written directly in their types, followed by axiom-dependency output.
- `work/StatementReference.lean`: expected signatures for the independent statement matcher. The comparator requires theorem-shaped targets, so reference-only axioms supply the expected statements to theorem wrappers. These specifications are deliberately separate, are never imported by the candidate proof, and are not offered as proofs. The actual candidate's axiom closure is checked independently against the three permitted standard axioms.
- `polished_factors.npz`: the numerical search output before integer rounding.
- `polished_certificate.pkl`: the exact rounded factors and reconstructed block coefficients; Python pickle is a local research cache, not a kernel proof format.
- `polished_exact.json`: exact rational finite result and target comparison.
- `encoding_roundtrip.json`: exact source-data round-trip result.
- `candidate_source_manifest.json`: source and chunk fingerprints.
- `work/expansion_integrity.json`: checksums matched to the original source.
- `build_serial.py`: sequential modular Lean build. Helper visibility changes from private to public to accommodate splitting the monolithic source; proof types and bodies are unchanged.
- `work/NoInfoRun.lean`: the upstream command-loading technique, which suppresses editor information while retaining proof elaboration and kernel checks. Each loaded body is checked against its recorded byte length and checksum.
- `split_numeric_run.py`: separates the eleven numerical block proofs so each can be checked with less live data.
- `prepare_numeric_core.py`: moves the unchanged analytic import header to the start of the analytic chain; integer-only modules use Lean core. This avoids loading analytic libraries while checking large matrix calculations.
- `split_command_sections.py`: loads the same source body as successive sections within a module, retaining the exact concatenated mathematical text and making progress visible between sections.
- `adapt_transport_modules.py`: updates the upstream theorem-transport utility's module-name filter to recognize the split `Base00`–`Base25` modules. The original filter recognizes the monolithic `Solution.Candidate` module. This preserves the set of source dependencies eligible for transport; every resulting declaration is still checked by Lean's kernel.
- `source_change_audit.json`: comparison of every expanded mathematical declaration with the complete candidate, allowing only the documented import, helper-visibility, loader, and diagnostic changes.
- `work/build_results.json`, when present: actual per-module build outcomes.
- `lean_elaboration_receipt.json`, only after success: the complete conditional theorem has elaborated, with an explicit audit of its axiom dependencies.
- `candidate_export_manifest.json`: fingerprint of the successfully exported candidate proof and the source/axiom-audit receipt that produced it.
- `matched_export_manifest.json`: fingerprints of both exports and the successful independent statement/primitive/axiom comparison. The matcher returned exit code 0.
- `replay_existing_export.py`: a recovery runner that preserves the unchanged, fingerprinted candidate export while repairing the reference format, then runs the full statement matcher and both kernels. No proof check is bypassed.
- `check_export_kernel.py`: standalone full-export replay with resource monitoring. The Nanoda retry sets `MALLOC_ARENA_MAX=1`, `MALLOC_TRIM_THRESHOLD_=131072`, and `MALLOC_MMAP_THRESHOLD_=131072` to reclaim freed allocations sooner. These are process-local allocator controls, not changes to proof checking. See the GNU C Library's [malloc parameter documentation](https://sourceware.org/glibc/manual/latest/html_node/Malloc-Tunable-Parameters.html).
- `lean_export_replay_result.json`, `nanoda_export_replay_result.json`: actual interrupted standalone results, each with status -9. Neither contains a successful kernel verdict. The sampled memory measurements are recorded; the precise cause of SIGKILL was not established.
- `verification_receipt.json`, only after success: exact statement matching and independent replay have completed with both kernels.
- `package_exports.py`, `verify_frozen_exports.py`: preserve and replay the complete exported proof and the separate reference specification without rebuilding the source modules. The companion export archive includes the actual status and logs, not a fabricated successful receipt.

The missing mathematical connection is now present in the complete Lean source proof. Successful source elaboration and exact statement matching are established; independent full-export replay and external acceptance are not. No claim of a new world record is made. The comparison with the repository's observed 71.46% ledger entry is recorded separately in `benchmark_comparison.json`.

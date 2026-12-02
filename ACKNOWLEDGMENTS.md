# Acknowledgments and mathematical lineage

This project stands on prior mathematics and formal-proof software. Its contribution is a small numerical certificate refinement and integration into an existing proof. Credit for the analytic framework remains with its original authors.

## This collaboration

- **Nik Clair-Williams (`nclairwi`)** initiated and directed the research project and its public release.
- **GPT-6.2 Astra (OpenAI), through Codex**, assisted with numerical search, exact certificate reconstruction, Lean integration, source and axiom audits, verification orchestration, and documentation. This attribution describes AI assistance, not independent human peer review or institutional endorsement.

## Direct mathematical and formal sources

1. **Kristian Muri Knausgård** supplied the localized matrix inequalities, 1/16-grid certificate framework, original Lean proof, and analytic transfer to zero counts. The starting point is [the 71.46% submission](https://github.com/josusanmartin/riemann/blob/cf8b7c25f199e3f535a0d823c0fdbc012420b0fd/submissions/knausgard-rh-hat16-simple-7146/proof/Solution.lean). See [Distinct zeros of the Riemann zeta function beyond 6/7](https://www.alphaxiv.org/abs/2611.riemann-zeta-distinct-zeros). The original source and notices are preserved under `upstream/`.
2. **Yuanda Xu** developed the local multiplicity test, long mixed-moment inputs, and relaxation extended by the inherited framework. See [Simple zeros of the Riemann zeta-function: a local multiplicity test and long mixed moments](https://arxiv.org/abs/2611.34546).
3. **H. M. Bui and D. R. Heath-Brown** supplied the RH-only mollified-derivative moment input used by the inherited argument. See [On simple zeros of the Riemann zeta-function](https://arxiv.org/abs/1302.5018), *Bulletin of the London Mathematical Society* 45 (2013), 953–961, [doi:10.1112/blms/bdt026](https://doi.org/10.1112/blms/bdt026).
4. **J. B. Conrey, A. Ghosh, and S. M. Gonek** developed the earlier mollified-derivative approach underlying this line of work, as described in the Xu and Bui–Heath-Brown papers.
5. **H. L. Montgomery** supplied the pair-correlation and multiplicity tradition underlying the local explicit-formula argument, as described in Xu's paper. We also acknowledge **Bernhard Riemann** for the foundational zeta-function problem motivating this research.

These are direct inputs and historical foundations, not claims that earlier authors produced this project's revised numerical data or that this project originated their analytic work.

## Formal mathematics, infrastructure, and numerical software

- **The Lean team and Lean FRO**, the [Lean 4](https://github.com/leanprover/lean4), export/checker, and [comparator](https://github.com/leanprover/comparator) contributors.
- **The Mathlib community**, for the underlying formal mathematical library: [mathlib4](https://github.com/leanprover-community/mathlib4).
- **Anthropic and the Zeta23 contributors**, for the imported zeta-function formalization and counting definitions: [zeta-23-lean](https://github.com/anthropics/zeta-23-lean). Upstream runtime revisions are documented in [THIRD_PARTY_NOTICES.md](upstream/THIRD_PARTY_NOTICES.md).
- **Josu San Martin and contributors to the Riemann zeta challenge project**, for the public contract, starter, pinned runtimes, source ledger, and verification infrastructure: [josusanmartin/riemann](https://github.com/josusanmartin/riemann).
- **Levent Alpöge and the upstream compact RH formalization contributors, including `lsernau/grh-lean`**, as acknowledged in the challenge's [foundation documentation](https://github.com/josusanmartin/riemann/blob/cf8b7c25f199e3f535a0d823c0fdbc012420b0fd/challenge/foundation/README.md). Our locally checked conclusions retain RH explicitly; this repository does not claim an independent replay of that foundation.
- **The Nanoda contributors**, for an independent Lean proof checker: [ammkrn/nanoda_lib](https://github.com/ammkrn/nanoda_lib). This project's interrupted Nanoda runs are not reported as successful verification.
- **The Python, NumPy, SciPy, CVXPY, SCS, and Zstandard communities**, for certificate search, exact reconstruction, and reproducibility tools. Numerical search is kept separate from proof validation.

## Upstream AI assistance

Knausgård's [pinned metadata](upstream/submission.json) credits **Claude Opus 5.5 and GPT-6.2 Astra**, with earlier modules also using **Claude Fable 5.2**, through Claude and Codex. Those credits remain attached to the inherited work. This project's GPT-6.2 Astra credit is additional, not a replacement for upstream attribution.

The primary references and their bibliographies record the wider mathematical lineage. No credited person, project, or organization is represented as having endorsed this repository.

# RH-based simple-zero research attempt

Prepared for Nik Clair-Williams on 29 November 2026 (Pacific time).

**Status: candidate improvement; the open simplicity problem is not solved.**

We reproduced the exact arithmetic underlying the posted 71.46% simple-zero
certificate and found a small stronger candidate, **71.46088%**. Two exact
rational evaluations agree on the finite optimization bound. The elementary
residual inequalities compile in Lean. The complete implication for zeta zeros,
including all data identifications and the analytic foundation, has not been
independently replayed in Lean. This bundle is a research checkpoint, not a
publication or a verified record submission.

## What was actually established in this attempt

| Item | Result |
|---|---|
| Published certificate used | Knausgård's grid-1/16 certificate, 135 coordinates and 11 matrix blocks |
| Source integrity | SHA-256 pinned; decompressed table checksum verified; reconstructed 22,469,549-byte block-output text matches the upstream checksum |
| Original arithmetic reproduced | Distinct-objective lower bound 0.8573000634429423…; its simple-zero conversion is 0.7146001268858847… |
| Restricted numerical search | Nonnegative reweighting of the 11 existing positive semidefinite matrices and 3 scalar inequalities |
| Exact finite candidate | 0.7146088061663636… after rounding weights to exact dyadic rationals |
| Conservative candidate threshold | 893261 / 1250000 = 0.7146088 = **71.46088%** |
| Exact margin above that threshold | Approximately 0.00000000616636; the full rational margin is in `candidate_verification.json` |
| Lean results | `residual_bound` and `diagonal_bound` compiled with only `propext`, `Classical.choice`, and `Quot.sound` |
| Full zeta theorem replay | **Not completed** |
| 72% target / almost-all simplicity | **Not established** |

The full-cone experiment had 38,886 variables, 184,064 constraints, and eleven
PSD blocks, the largest two of size 368. Its first inaccurate objective was
about 72.09%. A further 1,525 iterations brought the objective to about 71.46%,
still with significant residuals. After conversion to exact dyadic Gram
factors and charging the exact residual penalty, that larger experiment gave
only **71.2417589643…%**. It therefore does not improve the baseline and was
rejected. The 71.46088% candidate comes from the separate restricted search.

The improvement over the posted 71.46% threshold is **0.00088 percentage
points**, or 8.8 per million in the asymptotic proportion. This is a statement
about a limiting lower bound, not a claim about every finite set of one million
zeros. It would be incremental progress if the full argument is validated.

## Why the small improvement appears

For each polynomial moment, split the zero population into three classes:
multiplicity one, multiplicity two, and multiplicity at least three. Write the
three real class moments as x, y, z. For a known total moment we have

    x + y + z = O,    |x|, |y|, |z| <= B.

If the remaining certificate coefficients are a, b, c, then for any q,

    a*x + b*y + c*z >= q*O - (|a-q|+|b-q|+|c-q|)*B.

The posted arithmetic uses the third coefficient as the common coefficient.
Choosing the median of a, b, c gives at least as good an estimate. For diagonal
moments, all three class moments are nonnegative, so the stronger estimate is

    a*x + b*y + c*z >= min(a,b,c)*O.

The Python search combines these estimates with nonnegative weights on the
existing matrix inequalities. It directly targets the multiplicity-one class.
It introduces no numerical samples of zeta zeros as proof evidence.

The generic inequalities are proved in `ResidualBounds.lean`. Their novelty is
not claimed: they are elementary inequalities. The potential contribution is
the resulting stricter finite certificate for this particular analytic setup.
The posted ledger was the comparison baseline; a stronger unpublished or
unrounded result in another source has not been ruled out.

## Exact finite implication and remaining analytic obligation

Let x[c,k] denote each real class moment. The extracted data specify:

1. Known total moments, sum_c x[c,k] = O[k].
2. Bounds |x[c,k]| <= B[k], and nonnegativity for diagonal moments.
3. Eleven positive semidefinite matrix inequalities, with the first moment
   matrix bounded below by M = L^T D^(-1) L.
4. Three scalar localization inequalities h[c] dot x[c] <= 0.

For nonnegative matrix weights w[j] and scalar weights lambda[c], define

    v[c,k] = 1_{c=0,k=0} - sum_{j in class c} w[j]*B[j,k]
             + lambda[c]*h[c,k].

Here B[j,k] is the coefficient of the original matrix certificate, distinct
from the absolute moment bound B[k]. The finite inequalities imply

    x[0,0] >= w[0]*trace(Z0*M) + sum_k lower_bound(v[:,k], O[k], B[k]).

The exact evaluator computes the right side. For known off-diagonal moments,
the lower-bound formula is median(v)*O - (max(v)-min(v))*B. For known diagonal
moments it is min(v)*O. For unknown off-diagonal moments it is -B*sum(abs(v)).
Unknown diagonal moments use B*sum(min(v,0)). A separate vertex enumeration
evaluates the same expressions independently and agrees exactly.

To turn this into a new zeta theorem, one must verify that every extracted
moment, class indicator, bound, normalization, matrix constraint, and scalar
localizer is the intended one in the upstream analytic proof, with its
asymptotic errors controlled. The resulting finite certificate and implication
must then be integrated into the proof checker and replayed. This work has not
been completed here. Source hashes and arithmetic agreement do not discharge
that obligation.

## Reproduce the arithmetic

Python 3.12 was used. From this directory:

```bash
python3 -m pip install -r requirements.txt
python3 decode_certificate.py
python3 check_source_integrity.py
python3 optimize_weights.py --baseline-only
python3 verify_candidate.py
```

The decoder reconstructs its source templates from the included, unchanged
upstream Lean file. The commands generate intermediate `.pkl` files locally.
The bundle also contains caches so that expensive experiments can be resumed;
the commands above regenerate the baseline caches from the pinned source.
The exact verifier accepts the bound using rational arithmetic, not floating
point tolerances. The reported decimal is only a display of that rational.

To rerun the restricted optimization:

```bash
python3 optimize_weights.py
```

`candidate_certificate.json` is the frozen candidate. Re-running the optimizer
does not alter it unless `verify_candidate.py --make` is explicitly invoked.

To explore the larger, full matrix cone:

```bash
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 full_sdp.py --simple
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 full_sdp.py --simple --resume --direct
```

These full SDP outputs are **numerical experiments**, not certificates. A
solver status containing `inaccurate` is not accepted as proof. Solver residuals
and gaps are retained in the JSON and log files.

To reproduce the rejection of the larger numerical candidate:

```bash
python3 check_full_sdp.py full_sdp_simple_resume_direct
```

## Lean verification

The two residual lemmas use Lean 4.33.1 and mathlib commit
`0df444a360eaa60ab8c11dca51a86af692955474`. With that mathlib project available:

```bash
lake env lean /absolute/path/to/ResidualBounds.lean
```

The result is recorded in `lean_verification.log`. The upstream analytic
certificate's worker uses Lean 4.35.0. Compiling these two elementary lemmas
under 4.33.1 does not check the upstream development or the new zeta claim.

## Provenance and credit

- Accepted source: [Knausgård's simple-zero certificate](https://github.com/josusanmartin/riemann/blob/cf8b7c25f199e3f535a0d823c0fdbc012420b0fd/submissions/knausgard-rh-hat16-simple-7146/proof/Solution.lean).
- Source SHA-256: `1b38e9f8b7bca087a71ea1e242a95afa366c759931303cb077039c6b39a9ed75`.
- [Public simple-zero entry](https://www.riemannzeta.fun/submissions/knausgard-rh-hat16-simple-7146).
- [Xu's paper](https://arxiv.org/abs/2611.34546), and the Bui–Heath-Brown mollified derivative moments, are upstream mathematical ingredients.
- The unchanged `upstream/Solution.lean` retains its author's attribution and
  Apache-2.0 notice. The upstream license is included.
- This attempt's decoder, exact evaluator, optimization scripts, and two
  residual lemmas were prepared with ChatGPT/Codex for Nik Clair-Williams.

Nothing in this bundle has been submitted as a solved open problem or a new
verified ledger record.

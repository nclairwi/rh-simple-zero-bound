# Critical-line candidate: 85.73168%

Status: prepared for submission; no accepted leaderboard verdict is claimed.

The exact proposed coefficient is 8573168/10000000. The observed incumbent on
2 December 2026 is 857313/1000000, a difference of 19/5000000 in the coefficient
(0.00038 percentage points). Both statements concern distinct critical-line
zeros in (T,2T] and (0,T], with multiplicity in each denominator.

This candidate uses the same 32-bit rational Gram factors as the repository's
71.46088% simple-zero certificate. Its exact finite bound is
0.8573168446744711... . Twelve cutoff literals in four of 26 source chunks
are raised from 8573044 to 8573168, and the final wrappers use the exact
critical-line starter signatures. The certificate tables and analytic argument
are unchanged. The original proof checks all matrix identities and its residual
inequality using Lean kernel computations.

Nik Clair-Williams and GPT-6.2 Astra (OpenAI), through Codex, are credited for the
numerical refinement and integration. The analytic framework is Kristian Muri
Knausgård's, using Yuanda Xu and H. M. Bui–D. R. Heath-Brown inputs. The board's
ranked RH foundation is credited to Levent Alpöge and the grh-lean development.
See the repository's ACKNOWLEDGMENTS.md, NOTICE and Apache-2.0 LICENSE for the
complete upstream attribution, including Zeta23, Lean and mathlib contributors.
Credit does not imply endorsement or independent review.

The standalone source is 1,986,208 bytes, below the 2,000,000-byte limit.
Its SHA-256 is
`ad4ea9d6f771e7b9115d1619824eea5f085c0216e84e1803e851031ee68cddb6`.

The source packet was losslessly repacked using a pure Lean LZMA decoder plus
reversible numeral encoding. Every reconstructed chunk retains a length and
checksum check before elaboration. The transport supplies source text; it cannot
replace proof checking.

Checks observed in this preparation session:

- The CLI dry-run with `--track critical-line` passed; this is a metadata and
  size check, not a Lean proof verdict.
- All three starter signatures match; submitted and decoded mathematical text
  have no `sorry`, `admit`, custom `axiom`, `Float`, `native_decide` or
  `implemented_by`. No protected counting or RH definition is replaced.
- The archival comparator's two specification axioms are in a separate reference
  file, are not imported, and are excluded from this submission.
- Pinned Lean 4.35 checked the exact finite-cutoff and incumbent cross-products,
  reporting no axioms for those two arithmetic lemmas.
- The actual submitted Lean decoder restored all 9,169,481 source bytes and
  1,660,213 table bytes exactly in a transport audit.
- A fresh full finite-certificate replay was started, but its result was lost
  when the workspace reset during the browser upload timeout; it is not counted
  as successful verification. The revised full asymptotic proof and both
  independent replays still require the leaderboard verifier's verdict.

The original archived full conditional theorem passed Lean and exact statement
matching; its separate full-export kernel replays were unfinished. Those older
results must not be mistaken for acceptance of this strengthened candidate.

The CLI library and its four worked examples were read before changing lemmas.
The CLI login callback failed in the remote browser; the owner authorized using
the signed-in website instead. Two file-chooser uploads timed out before any
submission. No daily admission slot had been used at the last form inspection.

`prepare.py` reproduces these source bytes from the public original and the
owner's existing research archive. `audit.py` checks the decoded text and starter
signatures. The metadata, preparation hashes, record snapshot and dry-run receipt
are included alongside this file. No login tokens or private job handles belong
in this directory.

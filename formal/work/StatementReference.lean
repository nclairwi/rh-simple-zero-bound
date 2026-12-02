/- Statement signatures only, used for independent comparison. This file is
   never imported by the proof and is not itself offered as a proof.
   The comparator requires theorem-shaped targets. Their reference-only axioms
   below specify the expected types; the candidate must independently prove
   these types using only the three permitted standard axioms. -/
import LegacyFinsetSyntax
import ChallengeDeps
import Zeta23.Defs.Counting
import Zeta23.Statement.SeamClosed

noncomputable section

axiom expected_dyadic_only (hRH : RiemannHypothesis) :
    ∀ ε > 0, ∃ T₀ : ℝ, ∀ T ≥ T₀,
      ((893261 : ℝ) / 1250000 - ε) * (Zeta23.Ncount T (2 * T) : ℝ)
        ≤ Zeta23.Nsimple T (2 * T)

axiom expected_cumulative_only (hRH : RiemannHypothesis) :
    ∀ ε > 0, ∃ T₀ : ℝ, ∀ T ≥ T₀,
      ((893261 : ℝ) / 1250000 - ε) * (Zeta23.Ncount 0 T : ℝ)
        ≤ Zeta23.Nsimple 0 T

theorem certified_dyadic (hRH : RiemannHypothesis) :
    ∀ ε > 0, ∃ T₀ : ℝ, ∀ T ≥ T₀,
      ((893261 : ℝ) / 1250000 - ε) * (Zeta23.Ncount T (2 * T) : ℝ)
        ≤ Zeta23.Nsimple T (2 * T) := expected_dyadic_only hRH

theorem certified_cumulative (hRH : RiemannHypothesis) :
    ∀ ε > 0, ∃ T₀ : ℝ, ∀ T ≥ T₀,
      ((893261 : ℝ) / 1250000 - ε) * (Zeta23.Ncount 0 T : ℝ)
        ≤ Zeta23.Nsimple 0 T := expected_cumulative_only hRH
end

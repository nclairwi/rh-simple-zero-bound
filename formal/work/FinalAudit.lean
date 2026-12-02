import SourceTail

noncomputable section

theorem certified_dyadic (hRH : RiemannHypothesis) :
    ∀ ε > 0, ∃ T₀ : ℝ, ∀ T ≥ T₀,
      ((893261 : ℝ) / 1250000 - ε) * (Zeta23.Ncount T (2 * T) : ℝ)
        ≤ Zeta23.Nsimple T (2 * T) := by
  simpa only [candidateKappa] using conditional_simple_bound hRH

theorem certified_cumulative (hRH : RiemannHypothesis) :
    ∀ ε > 0, ∃ T₀ : ℝ, ∀ T ≥ T₀,
      ((893261 : ℝ) / 1250000 - ε) * (Zeta23.Ncount 0 T : ℝ)
        ≤ Zeta23.Nsimple 0 T := by
  simpa only [candidateKappa] using conditional_simple_bound_cumulative hRH

#print axioms certified_dyadic
#print axioms certified_cumulative
end

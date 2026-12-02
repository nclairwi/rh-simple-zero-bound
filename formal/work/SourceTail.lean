import Base25
section Src_SimpleTrack

namespace ThirdMoment

/-- trivial upper bound  2 N_d ≤ N + N_s -/
theorem two_Ndist_le (T₁ T₂ : ℝ) :
    2 * (Zeta23.Ndist T₁ T₂ : ℝ) ≤ (Zeta23.Ncount T₁ T₂ : ℝ) + (Zeta23.Nsimple T₁ T₂ : ℝ) := by
  rw [Ndist_eq, Ncount_eq, Nsimple_eq]
  have h : ∀ ρ ∈ zerosFinset T₁ T₂,
      (2 : ℝ) ≤ (Zeta23.zeroMult ρ : ℝ) + (if Zeta23.zeroMult ρ = 1 then 1 else 0) := by
    intro ρ hρ
    have h1 := one_le_mult_of_mem hρ
    split_ifs with h
    · rw [h]
      norm_num
    · have h2 : 2 ≤ Zeta23.zeroMult ρ := by omega
      have h2' : (2 : ℝ) ≤ Zeta23.zeroMult ρ := by exact_mod_cast h2
      linarith
  have hsum := Finset.sum_le_sum h
  rw [Finset.sum_add_distrib, Finset.sum_boole, Finset.sum_const, nsmul_eq_mul] at hsum
  linarith

/-- the distinct zeros on the critical line are among all distinct zeros, so `2 N0* ≤ N + N_s` -/
theorem two_N0star_le (T₁ T₂ : ℝ) :
    2 * (Zeta23.N0star T₁ T₂ : ℝ) ≤ (Zeta23.Ncount T₁ T₂ : ℝ) + (Zeta23.Nsimple T₁ T₂ : ℝ) := by
  have hsub : Zeta23.N0star T₁ T₂ ≤ Zeta23.Ndist T₁ T₂ := by
    unfold Zeta23.N0star Zeta23.Ndist
    exact Set.ncard_le_ncard Set.inter_subset_left (Zeta23.zerosIn_finite T₁ T₂)
  have hsub' : (Zeta23.N0star T₁ T₂ : ℝ) ≤ Zeta23.Ndist T₁ T₂ := by exact_mod_cast hsub
  have h := two_Ndist_le T₁ T₂
  linarith

end ThirdMoment

end Src_SimpleTrack

noncomputable section

theorem candidate_strict_improvement : currentRecordKappa < candidateKappa := by
  norm_num [currentRecordKappa, candidateKappa]

theorem conditional_simple_bound (hRH : RiemannHypothesis) :
    ∀ ε > 0, ∃ T₀ : ℝ, ∀ T ≥ T₀,
      (candidateKappa - ε) * (Zeta23.Ncount T (2 * T) : ℝ) ≤ Zeta23.Nsimple T (2 * T) := by
  intro ε hε
  obtain ⟨T₀, h⟩ := (Distinct67.record hRH).1 (ε / 2) (by positivity)
  refine ⟨T₀, fun T hT => ?_⟩
  have hd := h T hT
  have hs := ThirdMoment.two_N0star_le T (2 * T)
  unfold candidateKappa
  linarith

theorem conditional_simple_bound_cumulative (hRH : RiemannHypothesis) :
    ∀ ε > 0, ∃ T₀ : ℝ, ∀ T ≥ T₀,
      (candidateKappa - ε) * (Zeta23.Ncount 0 T : ℝ) ≤ Zeta23.Nsimple 0 T := by
  intro ε hε
  obtain ⟨T₀, h⟩ := (Distinct67.record hRH).2 (ε / 2) (by positivity)
  refine ⟨T₀, fun T hT => ?_⟩
  have hd := h T hT
  have hs := ThirdMoment.two_N0star_le 0 T
  unfold candidateKappa
  linarith

end

#print axioms candidate_strict_improvement
#print axioms conditional_simple_bound
#print axioms conditional_simple_bound_cumulative

module

import Mathlib
open Real

noncomputable def i_a (theta : ℝ) : ℝ := (sin theta)
noncomputable def i_b (theta : ℝ) : ℝ := (sin (theta - 2 * π / 3))
noncomputable def i_c (theta : ℝ) : ℝ := -(i_a theta) - (i_b theta)

-- Prove the 3-phase relation `i_a + i_b + i_c = 0`.
theorem phase_relation (theta : ℝ) : (i_a theta) + (i_b theta) + (i_c theta) = 0 := by
  unfold i_c
  ring

-- Clarke Transform
noncomputable def clarke (a b : ℝ) : ℝ × ℝ := (a, (a + 2 * b) / (sqrt 3))

-- Inverse Clarke Transform
noncomputable def inv_clarke (alpha beta : ℝ) : ℝ × ℝ × ℝ :=
  (alpha, (-alpha + (sqrt 3) * beta) / 2, (-alpha - (sqrt 3) * beta) / 2)

-- Trivial proof: input `a` passes directly to output `alpha`.
theorem clarke_direct (theta : ℝ)
    : let a := (i_a theta)
      let b := (i_b theta)
      let ⟨alpha, _beta⟩ := (clarke a b)
      alpha = a := by
  rfl

-- Trivial proof: input `alpha` passes directly to output `a`.
theorem inv_clarke_direct (alpha beta : ℝ)
    : let ⟨a, _b, _c⟩ := (inv_clarke alpha beta)
      a = alpha := by
  rfl

-- Ensure that Clarke → Inverse Clarke (round-trip) produces same outputs as inputs.
theorem clarke_fwd_inv (theta : ℝ)
    : let a := (i_a theta)
      let b := (i_b theta)
      let ⟨alpha, beta⟩ := (clarke a b)
      let ⟨ao, bo, _c⟩ := (inv_clarke alpha beta)
      ao = a ∧ bo = b := by
  constructor
  · rfl
  · field_simp
    ring

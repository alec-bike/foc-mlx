module

import Mathlib
open Real

-- Define input sinusoids separated by 120°.
noncomputable def i_a (theta : ℝ) : ℝ := (sin theta)
noncomputable def i_b (theta : ℝ) : ℝ := (sin (theta - 2 * π / 3))

-- Clarke Transform (power variant form)
noncomputable def clarke (a b : ℝ) : ℝ × ℝ := (a, (a + 2 * b) / (sqrt 3))

-- Inverse Clarke Transform (power variant form)
noncomputable def inv_clarke (alpha beta : ℝ) : ℝ × ℝ × ℝ :=
  (alpha, (-alpha + (sqrt 3) * beta) / 2, (-alpha - (sqrt 3) * beta) / 2)

-- Trivial proofs:
-- - Clarke input `a` passes directly to output `alpha`.
-- - Inv Clarke input `alpha` passes directly to output `a`.
theorem clarke_direct (theta : ℝ) : (clarke (i_a theta) (i_b theta)).fst = (i_a theta) := by rfl
theorem inv_clarke_direct (alpha beta : ℝ) : (inv_clarke alpha beta).fst = alpha := by rfl

-- Proof: Clarke → Inverse Clarke (round-trip) produces same outputs as inputs.
theorem clarke_fwd_inv (theta : ℝ)
    : let ⟨alpha, beta⟩ := (clarke (i_a theta) (i_b theta))
      let ⟨ao, bo, _c⟩ := (inv_clarke alpha beta)
      ao = (i_a theta) ∧ bo = (i_b theta) := by
  constructor
  · rfl
  · field_simp
    ring

-- Proof: `i_a + i_b + i_c = 0` (3-phase relation).
noncomputable def i_c (theta : ℝ) : ℝ := -(i_a theta) - (i_b theta)
theorem phase_relation (theta : ℝ) : (i_a theta) + (i_b theta) + (i_c theta) = 0 := by
  unfold i_c
  ring

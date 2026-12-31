module

import Mathlib
open Real

noncomputable def park (alpha beta theta : ℝ) : ℝ × ℝ :=
  (alpha * (cos theta) + beta * (sin theta), alpha * -(sin theta) + beta * (cos theta))

noncomputable def inv_park (d q theta : ℝ) : ℝ × ℝ :=
  (d * (cos theta) - q * (sin theta), d * (sin theta) + q * (cos theta))

-- Ensure that Park → Inverse Park (round-trip) produces same outputs as inputs.
theorem park_fwd_inv (alpha beta theta : ℝ)
    : let ⟨d, q⟩ := (park alpha beta theta)
      let ⟨alphao, betao⟩ := (inv_park d q theta)
      alphao = alpha ∧ betao = beta := by
  simp only [park, inv_park]
  constructor
  · linear_combination alpha * sin_sq_add_cos_sq theta
  · linear_combination beta * sin_sq_add_cos_sq theta

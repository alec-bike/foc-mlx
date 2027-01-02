module

import Mathlib

/-!
# The `park` proof

Lean proofs for the Park and Inverse Park transforms (power variant form).

## Theorems

- `clarke_fwd_inv`: Round-trip Park → Inverse Park produces same outputs as inputs.
-/

open Real

-- Park Transform
noncomputable def park (α β θ : ℝ) : ℝ × ℝ :=
  (α * (cos θ) + β * (sin θ), α * -(sin θ) + β * (cos θ))

-- Inverse Park Transform
noncomputable def inv_park (d q θ : ℝ) : ℝ × ℝ :=
  (d * (cos θ) - q * (sin θ), d * (sin θ) + q * (cos θ))

-- Proof: Park → Inverse Park produces same outputs as inputs.
theorem park_fwd_inv (α β θ : ℝ)
    : let ⟨d, q⟩ := (park α β θ)
      let ⟨α1, β1⟩ := (inv_park d q θ)
      α1 = α ∧ β1 = β := by
  simp only [park, inv_park]
  constructor
  · linear_combination α * (sin_sq_add_cos_sq θ)
  · linear_combination β * (sin_sq_add_cos_sq θ)

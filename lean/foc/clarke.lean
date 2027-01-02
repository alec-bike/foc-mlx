module

import Mathlib

/-!
# The `clarke` proof

Lean proofs for the Clarke and Inverse Clarke transforms (power variant form).

## Theorems

- `clarke_fwd_inv`: Round-trip Clarke → Inverse Clarke produces same outputs as inputs.
-/

open Real

-- Clarke Transform.
noncomputable def clarke (a b : ℝ) : ℝ × ℝ := (a, (a + 2 * b) / (sqrt 3))

-- Inverse Clarke Transform.
noncomputable def inv_clarke (α β : ℝ) : ℝ × ℝ × ℝ :=
  (α, (-α + (sqrt 3) * β) / 2, (-α - (sqrt 3) * β) / 2)

-- Proof: phases `a` and `α` remain aligned.
theorem clarke_direct : (clarke a b).fst = a := by rfl
theorem inv_clarke_direct : (inv_clarke α β).fst = α := by rfl

-- Proof: Clarke → Inverse Clarke produces same outputs as inputs.
theorem clarke_fwd_inv (a b : ℝ)
    : let ⟨α, β⟩ := (clarke a b)
      let ⟨a1, b1, c⟩ := (inv_clarke α β)
      a1 = a ∧ b1 = b ∧ c = -a - b :=
  ⟨rfl, by field_simp; ring, by field_simp; ring⟩

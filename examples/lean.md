# Adding Formal Verification to foc-mlx

A discussion thread with GPT-6 on 2026-12-29.

## Overview

Recommend adding a Lean 4 formal verification layer alongside the existing Python implementation. This would provide a meaningful formal-methods contribution while preserving Python as the primary implementation language.

The approach is to:

- Identify the mathematical properties of the algorithms implemented in the repository.
- Formalize those properties in Lean 4.
- Prove the properties using Mathlib.
- Establish that the Python implementation agrees with the formally verified specifications through property-based testing.
- Integrate verification into GitHub Actions.

The repository implements three particularly suitable mathematical components that have well-defined mathematical specifications and useful algebraic properties:

- Clarke transform
- Park transform
- Space Vector Modulation (SVM)

### Design Philiosphy

Every theorem should correspond to an identifiable engineering guarantee of `foc-mlx`. The objective is not simply to add Lean files containing proofs of elementary arithmetic. It is to establish meaningful mathematical guarantees about the motor-control algorithms implemented in the repository. This creates an interesting combination of motor-control engineering, Apple Silicon numerical computing, Python, and interactive theorem proving.

## Formal Verification

### Clarke Transform

For the power-variant Clarke transform:

$$
\begin{bmatrix}
i_\alpha \\ i_\beta
\end{bmatrix} 
=
\begin{bmatrix}
1 & 0 \\ 1/\sqrt{3} & 2/\sqrt{3}
\end{bmatrix}
\begin{bmatrix}
i_a \\ i_b
\end{bmatrix}
$$

Potential Lean theorems:

1. **Linearity:** $C(x+y)=C(x)+C(y)$.
1. **Homogeneity:** $C(kx)=kC(x)$.
1. **Invertibility:** Prove the inverse transformation recovers the original inputs.
1. **Balanced three-phase equivalence:** Show that the two-input formulation agrees with the three-phase formulation when $i_a+i_b+i_c=0$. This property formally establishes an assumption underlying the implementation.

### Park Transform

For the Park transform:

$$
\begin{bmatrix}
i_d \\ i_q
\end{bmatrix}
=
\begin{bmatrix}
\cos\theta & \sin\theta \\ -\sin\theta & \cos\theta
\end{bmatrix}
\begin{bmatrix}
i_\alpha \\ i_\beta
\end{bmatrix}
$$

Potential theorems that involve algebra, trigonometric identities, and real-number reasoning:

- **Rotation preserves magnitude:** $i_d^2+i_q^2=i_\alpha^2+i_\beta^2$
- **Orthogonality:** The transformation matrix multiplied by its transpose is the identity.
- **Invertibility:** Applying the inverse Park transform recovers the original vector.
- **Periodicity:** The transform is invariant under adding $2\\pi$ to the electrical angle.

### Space Vector Modulation

SVM offers several interesting verification opportunities.

Potential properties:

- Duty cycles remain within $[0,1]$.
- Switching times are nonnegative.
- Switching times sum to the PWM period.
- The reconstructed voltage vector matches the requested voltage vector within the linear modulation region.
- Sector selection is consistent with the input voltage vector.

## Recommended Architecture

Keep the formal verification project independent of the Python package:

- python package in `src/foc_mlx/`
- pytest scripts in `tests/`
- lean project in `formal`, with individual formulations under `formal/foc`
- lean CI workflow in `.github/workflows`

Use Lean 4 with Mathlib:

```lean
def clarke (a b : ℝ) : ℝ × ℝ := (a, (a + 2.0 * b) / (sqrt 3))

theorem clarke_alpha (a b : Float) : (clarke a b).1 = a := by rfl
```

_The important architectural decision is that Lean should define the mathematical specification independently of the Python implementation._ A more substantive theorem would establish invertibility or equivalence with the three-phase formulation.

### Verification Scope

It is important to distinguish three levels of verification:

- **Lean:** Proves mathematical properties of the specification.
- **Python property-based tests:** Provide evidence that the implementation agrees with the specification.
- **Machine-checked implementation correctness:** Requires a stronger connection between the actual implementation and the verified specification.

_Lean proofs alone do not establish machine-checked correctness of the actual MLX implementation._

## Connecting Lean to Python

For the first approach, use [Lean 4](https://lean-lang.org/) with [Mathlib](https://github.com/leanprover-community/mathlib4) and [Hypothesis](https://hypothesis.readthedocs.io/). _Manually written Lean specifications are likely to be more transparent and maintainable._

Make formal verification part of GitHub Actions. To make the formal proofs continuously checked rather than merely illustrative, the Lean workflow should:

- Install the pinned Lean toolchain.
- Restore Mathlib dependencies.
- Build the formal project.
- Fail if any theorem is incomplete or contains `sorry`.

## Verify FOC Pipeline

Formalize the complete FOC mathematical pipeline:

$$
(i_a,i_b)
\xrightarrow{\text{Clarke}}
(i_\alpha,i_\beta)
\xrightarrow{\text{Park}}
(i_d,i_q)
\xrightarrow{\text{SVM}}
(d_a,d_b,d_c)
$$

Potential end-to-end properties would make the formal verification effort relevant to actual motor-control engineering rather than simply demonstrating familiarity with Lean:

- Clarke and Park transformations preserve the appropriate vector relationships.
- Inverse transformations reconstruct the original phase currents.
- SVM generates valid switching duty cycles.
- The complete pipeline respects the linear modulation limits.

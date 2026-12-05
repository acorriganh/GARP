import GarpFV.Definitions

namespace GarpFV

/-- The mathematical predicate implemented by the product-cardinality test. -/
theorem sidon_iff_injective (s : Finset ℕ) :
    Sidon s ↔ Set.InjOn pairProduct ↑(orderedPairs s) := by
  exact Finset.card_image_iff

/-- An explicit witness checker. Ground computations can be checked in the kernel. -/
def checkWitness (n d : ℕ) (pins starts s : Finset ℕ) : Bool :=
  decide (admissible n d pins starts s)

theorem checkWitness_iff (n d : ℕ) (pins starts s : Finset ℕ) :
    checkWitness n d pins starts s = true ↔ admissible n d pins starts s := by
  simp [checkWitness]

/-- An exhaustive certificate must contain exactly the powerset. This is a
reference checker, not a decoder for the supplier's compressed proof tree. -/
def checkExhaustion (n d : ℕ) (pins starts : Finset ℕ)
    (certificate : Finset (Finset ℕ)) : Bool :=
  decide (certificate = (domain n).powerset ∧
    ∀ s ∈ certificate, checkWitness n d pins starts s = false)

theorem checkExhaustion_iff (n d : ℕ) (pins starts : Finset ℕ)
    (certificate : Finset (Finset ℕ)) :
    checkExhaustion n d pins starts certificate = true ↔
      certificate = (domain n).powerset ∧ ¬ ∃ s, admissible n d pins starts s := by
  simp only [checkExhaustion, decide_eq_true_eq]
  constructor
  · rintro ⟨hEnum, hReject⟩
    refine ⟨hEnum, ?_⟩
    rintro ⟨s, hs⟩
    have hm : s ∈ certificate := by
      rw [hEnum, Finset.mem_powerset]
      exact hs.2.1
    have hfalse := hReject s hm
    rw [(checkWitness_iff n d pins starts s).2 hs] at hfalse
    contradiction
  · rintro ⟨hEnum, hImpossible⟩
    refine ⟨hEnum, ?_⟩
    intro s _
    cases h : checkWitness n d pins starts s with
    | false => rfl
    | true => exact (hImpossible ⟨s, (checkWitness_iff n d pins starts s).1 h⟩).elim

end GarpFV

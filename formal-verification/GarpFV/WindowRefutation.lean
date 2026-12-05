import GarpFV.Certificate

namespace GarpFV

/-- A width-four refutation branches on every element of a required window.
A leaf contains two distinct canonical pairs with equal product. -/
inductive WindowRefutation
  | collision (a b c e : ℕ)
  | split (start : ℕ) (zero one two three : WindowRefutation)
  deriving Repr

def windowRefutationCheck (starts : List ℕ) (chosen : List ℕ) : WindowRefutation → Bool
  | .collision a b c e =>
    decide (a ∈ chosen ∧ b ∈ chosen ∧ c ∈ chosen ∧ e ∈ chosen ∧
      a ≤ b ∧ c ≤ e ∧ (a, b) ≠ (c, e) ∧ a * b = c * e)
  | .split start zero one two three =>
    decide (start ∈ starts) &&
      windowRefutationCheck starts (start :: chosen) zero &&
      windowRefutationCheck starts ((start + 1) :: chosen) one &&
      windowRefutationCheck starts ((start + 2) :: chosen) two &&
      windowRefutationCheck starts ((start + 3) :: chosen) three

theorem windowRefutation_sound (starts : List ℕ) (s : Finset ℕ)
    (hHit : ∀ start ∈ starts, hits s 4 start) (hSidon : Sidon s)
    (tree : WindowRefutation) (chosen : List ℕ)
    (hChosen : ∀ x ∈ chosen, x ∈ s)
    (hCheck : windowRefutationCheck starts chosen tree = true) : False := by
  induction tree generalizing chosen with
  | collision a b c e =>
    simp only [windowRefutationCheck, decide_eq_true_eq] at hCheck
    rcases hCheck with ⟨ha, hb, hc, he, hab, hce, hne, hEq⟩
    have left : (a, b) ∈ orderedPairs s :=
      Finset.mem_filter.mpr ⟨Finset.mem_product.mpr ⟨hChosen a ha, hChosen b hb⟩, hab⟩
    have right : (c, e) ∈ orderedPairs s :=
      Finset.mem_filter.mpr ⟨Finset.mem_product.mpr ⟨hChosen c hc, hChosen e he⟩, hce⟩
    exact hne ((sidon_iff_injective s).1 hSidon left right hEq)
  | split start zero one two three ih0 ih1 ih2 ih3 =>
    simp only [windowRefutationCheck, Bool.and_eq_true, decide_eq_true_eq] at hCheck
    rcases hCheck with ⟨⟨⟨⟨hStart, h0⟩, h1⟩, h2⟩, h3⟩
    obtain ⟨x, hx, hlo, hhi⟩ := hHit start hStart
    have extension : ∀ y, y ∈ s → ∀ t ∈ y :: chosen, t ∈ s := by
      intro y hy t ht
      rcases List.mem_cons.mp ht with rfl | ht
      · exact hy
      · exact hChosen t ht
    have hCases : x = start ∨ x = start + 1 ∨ x = start + 2 ∨ x = start + 3 := by omega
    rcases hCases with rfl | rfl | rfl | rfl
    · exact ih0 _ (extension _ hx) h0
    · exact ih1 _ (extension _ hx) h1
    · exact ih2 _ (extension _ hx) h2
    · exact ih3 _ (extension _ hx) h3

end GarpFV

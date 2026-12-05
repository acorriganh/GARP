import GarpFV.WindowRefutation

namespace GarpFV

/-- A branch certificate tracks selected and excluded values. A terminal
window uses the excluded list to certify that every member is impossible. -/
inductive Trace
  | collision (a b c e : ℕ)
  | missed (start : ℕ)
  | branch (x : ℕ) (selected excluded : Trace)

def checkTrace (d : ℕ) (starts : List ℕ) (chosen forbidden : List ℕ) : Trace → Bool
  | .collision a b c e => windowRefutationCheck starts chosen (.collision a b c e)
  | .missed start => decide (start ∈ starts ∧
      ∀ i ∈ List.range d, start + i ∈ forbidden)
  | .branch x yes no =>
      checkTrace d starts (x :: chosen) forbidden yes &&
      checkTrace d starts chosen (x :: forbidden) no

theorem checkTrace_branch_accepted (d : ℕ) (starts chosen forbidden : List ℕ)
    (x : ℕ) (yes no : Trace)
    (hYes : checkTrace d starts (x :: chosen) forbidden yes = true)
    (hNo : checkTrace d starts chosen (x :: forbidden) no = true) :
    checkTrace d starts chosen forbidden (.branch x yes no) = true := by
  simp [checkTrace, hYes, hNo]


theorem checkTrace_sound (d : ℕ) (starts : List ℕ) (s : Finset ℕ)
    (hHit : ∀ start ∈ starts, hits s d start) (hSidon : Sidon s)
    (tree : Trace) (chosen forbidden : List ℕ)
    (hChosen : ∀ x ∈ chosen, x ∈ s) (hForbidden : ∀ x ∈ forbidden, x ∉ s)
    (hCheck : checkTrace d starts chosen forbidden tree = true) : False := by
  induction tree generalizing chosen forbidden with
  | collision a b c e =>
    simp only [checkTrace, windowRefutationCheck, decide_eq_true_eq] at hCheck
    rcases hCheck with ⟨ha, hb, hc, he, hab, hce, hn, hprod⟩
    have left : (a, b) ∈ orderedPairs s :=
      Finset.mem_filter.mpr ⟨Finset.mem_product.mpr ⟨hChosen a ha, hChosen b hb⟩, hab⟩
    have right : (c, e) ∈ orderedPairs s :=
      Finset.mem_filter.mpr ⟨Finset.mem_product.mpr ⟨hChosen c hc, hChosen e he⟩, hce⟩
    exact hn ((sidon_iff_injective s).1 hSidon left right hprod)
  | missed start =>
    simp only [checkTrace, decide_eq_true_eq] at hCheck
    obtain ⟨x, hx, hlo, hhi⟩ := hHit start hCheck.1
    have hi : x - start ∈ List.range d := List.mem_range.mpr (by omega)
    have hsum : start + (x - start) = x := by omega
    exact hForbidden x (hsum ▸ hCheck.2 (x - start) hi) hx
  | branch x yes no ihYes ihNo =>
    simp only [checkTrace, Bool.and_eq_true] at hCheck
    by_cases hx : x ∈ s
    · refine ihYes _ _ ?_ hForbidden hCheck.1
      intro y hy
      rcases List.mem_cons.mp hy with rfl | hy
      · exact hx
      · exact hChosen y hy
    · refine ihNo _ _ hChosen ?_ hCheck.2
      intro y hy
      rcases List.mem_cons.mp hy with rfl | hy
      · exact hx
      · exact hForbidden y hy

end GarpFV

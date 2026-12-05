import GarpFV.Trace
import Mathlib.Tactic.Push

namespace GarpFV

/-- A refuting trace exists for a completely partitioned finite search space
with no Sidon solution meeting the requested windows. -/
theorem trace_complete (d : ℕ) (starts pool chosen forbidden : List ℕ)
    (distinct : pool.Nodup)
    (fresh : ∀ x ∈ pool, x ∉ chosen ∧ x ∉ forbidden)
    (disjoint : ∀ x ∈ chosen, x ∉ forbidden)
    (windows : ∀ start ∈ starts, ∀ i ∈ List.range d,
      start + i ∈ chosen ∨ start + i ∈ forbidden ∨ start + i ∈ pool)
    (impossible : ∀ s : Finset ℕ,
      (∀ x ∈ chosen, x ∈ s) →
      (∀ x ∈ forbidden, x ∉ s) →
      s ⊆ (chosen ++ pool).toFinset →
      ¬ (Sidon s ∧ ∀ start ∈ starts, hits s d start)) :
    ∃ tree, checkTrace d starts chosen forbidden tree = true := by
  classical
  induction pool generalizing chosen forbidden with
  | nil =>
    let s := chosen.toFinset
    have hc : ∀ x ∈ chosen, x ∈ s := fun _ h => List.mem_toFinset.mpr h
    have hf : ∀ x ∈ forbidden, x ∉ s := fun x h hx => disjoint x (List.mem_toFinset.mp hx) h
    have bad := impossible s hc hf (by simp [s])
    by_cases valid : Sidon s
    · have unhit : ¬ ∀ start ∈ starts, hits s d start := fun h => bad ⟨valid,h⟩
      push_neg at unhit
      obtain ⟨start, hStart, absent⟩ := unhit
      refine ⟨.missed start, ?_⟩
      simp only [checkTrace, decide_eq_true_eq]
      refine ⟨hStart, ?_⟩
      intro i hi
      rcases windows start hStart i hi with h | h | h
      · exact (absent ⟨_, hc _ h, by omega, by have := List.mem_range.mp hi; omega⟩).elim
      · exact h
      · simp at h
    · have badInj : ¬ Set.InjOn pairProduct ↑(orderedPairs s) :=
        fun h => valid ((sidon_iff_injective s).2 h)
      unfold Set.InjOn at badInj
      push_neg at badInj
      obtain ⟨⟨a,b⟩,hab,⟨c,e⟩,hce,hprod,hne⟩ := badInj
      change (a,b) ∈ orderedPairs s at hab
      change (c,e) ∈ orderedPairs s at hce
      obtain ⟨ab,hAB⟩ := Finset.mem_filter.mp hab
      obtain ⟨ce,hCE⟩ := Finset.mem_filter.mp hce
      obtain ⟨ha,hb⟩ := Finset.mem_product.mp ab
      obtain ⟨hc',he⟩ := Finset.mem_product.mp ce
      exact ⟨.collision a b c e, decide_eq_true
        ⟨List.mem_toFinset.mp ha, List.mem_toFinset.mp hb, List.mem_toFinset.mp hc',
         List.mem_toFinset.mp he, hAB,hCE,hne,hprod⟩⟩
  | cons x pool ih =>
    have hx := fresh x (by simp)
    obtain ⟨hnx, hn⟩ := List.nodup_cons.mp distinct
    have restFresh : ∀ y ∈ pool, y ∉ chosen ∧ y ∉ forbidden :=
      fun y hy => fresh y (List.mem_cons_of_mem _ hy)
    have yesArgs : ∀ y ∈ pool, y ∉ x :: chosen ∧ y ∉ forbidden := by
      intro y hy
      have hf := restFresh y hy
      have ne : y ≠ x := fun eq => hnx (eq ▸ hy)
      simp [ne, hf.1, hf.2]
    have noArgs : ∀ y ∈ pool, y ∉ chosen ∧ y ∉ x :: forbidden := by
      intro y hy
      have hf := restFresh y hy
      have ne : y ≠ x := fun eq => hnx (eq ▸ hy)
      simp [ne, hf.1, hf.2]
    obtain ⟨yes,hYes⟩ := ih (x :: chosen) forbidden hn yesArgs (by
      intro y h
      rcases List.mem_cons.mp h with rfl | hy
      · exact hx.2
      · exact disjoint y hy) (by
      intro start hs i hi
      specialize windows start hs i hi
      simp only [List.mem_cons] at windows ⊢
      grind) (by
      intro s hChosen hForbidden hSubset
      apply impossible s (fun y hy => hChosen y (List.mem_cons_of_mem _ hy)) hForbidden
      intro y hy
      have hm := List.mem_toFinset.mp (hSubset hy)
      simp only [List.mem_cons, List.mem_append] at hm
      apply List.mem_toFinset.mpr
      simp only [List.mem_cons, List.mem_append]
      grind)
    obtain ⟨no,hNo⟩ := ih chosen (x :: forbidden) hn noArgs (by
      intro y hy
      have hxne : y ≠ x := fun eq => hx.1 (eq ▸ hy)
      simp [hxne, disjoint y hy]) (by
      intro start hs i hi
      specialize windows start hs i hi
      simp only [List.mem_cons] at windows ⊢
      grind) (by
      intro s hChosen hForbidden hSubset
      apply impossible s hChosen (fun y hy => hForbidden y (List.mem_cons_of_mem _ hy))
      intro y hy
      have hm := List.mem_toFinset.mp (hSubset hy)
      apply List.mem_toFinset.mpr
      rcases List.mem_append.mp hm with hin | hin
      · exact List.mem_append.mpr (Or.inl hin)
      · exact List.mem_append.mpr (Or.inr (List.mem_cons_of_mem _ hin)))
    exact ⟨.branch x yes no, checkTrace_branch_accepted _ _ _ _ _ _ _ hYes hNo⟩

end GarpFV

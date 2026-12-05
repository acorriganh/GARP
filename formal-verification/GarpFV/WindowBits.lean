import GarpFV.WindowCoverage
import Mathlib.Data.Nat.Bitwise

namespace GarpFV

def encodeMask {α : Type} (selected : α → Bool) : List α → ℕ
  | [] => 0
  | x :: xs => (encodeMask selected xs <<< 1) ||| (if selected x then 1 else 0)

theorem encodeMask_true_iff {α : Type} (selected : α → Bool) (xs : List α) (i : ℕ) :
    (encodeMask selected xs).testBit i = true ↔
      ∃ x, xs[i]? = some x ∧ selected x = true := by
  induction xs generalizing i with
  | nil => simp [encodeMask]
  | cons x xs ih =>
    cases i with
    | zero => cases h : selected x <;> simp [encodeMask, h]
    | succ i =>
      cases h : selected x <;> simp [encodeMask, h, ih, Nat.testBit_shiftLeft, Nat.testBit_one_eq_true_iff_self_eq_zero]

def meetMask (support : ℕ → ℕ) (active : ℕ) : List ℕ → ℕ
  | [] => active
  | x :: xs => meetMask support active xs &&& support x

theorem meetMask_bits (support : ℕ → ℕ) (active : ℕ) (pool : List ℕ) (i : ℕ) :
    (meetMask support active pool).testBit i = true ↔
      active.testBit i = true ∧ ∀ x ∈ pool, (support x).testBit i = true := by
  induction pool with
  | nil => simp [meetMask]
  | cons x xs ih =>
    simp only [meetMask, Nat.testBit_and, Bool.and_eq_true, ih, List.mem_cons]
    grind

def fastCover (support : ℕ → ℕ) (active quota : ℕ) : List ℕ → Bool
  | [] => decide (active ≠ 0)
  | x :: xs =>
    if meetMask support active (x :: xs) ≠ 0 then true
    else if quota = 0 then decide (active ≠ 0)
    else fastCover support active quota xs &&
      fastCover support (active &&& support x) (quota - 1) xs

theorem fastCover_sound (support : ℕ → ℕ) (pool : List ℕ) (active quota : ℕ) (W : Finset ℕ)
    (hSub : W ⊆ pool.toFinset) (hCard : W.card ≤ quota)
    (check : fastCover support active quota pool = true) :
    ∃ i, active.testBit i = true ∧ ∀ x ∈ W, (support x).testBit i = true := by
  induction pool generalizing active quota W with
  | nil =>
    simp only [fastCover, decide_eq_true_eq] at check
    obtain ⟨i, hi⟩ := Nat.exists_testBit_of_ne_zero check
    exact ⟨i, hi, fun x hx => by simpa using hSub hx⟩
  | cons x xs ih =>
    simp only [fastCover] at check
    split at check
    · rename_i hFull
      obtain ⟨i, hi⟩ := Nat.exists_testBit_of_ne_zero hFull
      obtain ⟨hActive, hPool⟩ := (meetMask_bits _ _ _ _).1 hi
      exact ⟨i, hActive, fun y hy => hPool y (List.mem_toFinset.mp (hSub hy))⟩
    · split at check
      · rename_i hzero
        have hEmpty : W = ∅ := Finset.card_eq_zero.mp (by omega)
        simp only [decide_eq_true_eq] at check
        obtain ⟨i, hi⟩ := Nat.exists_testBit_of_ne_zero check
        exact ⟨i, hi, fun y hy => by simp [hEmpty] at hy⟩
      · simp only [Bool.and_eq_true] at check
        by_cases hx : x ∈ W
        · have rest : W.erase x ⊆ xs.toFinset := by
            intro y hy
            obtain ⟨hne, hyW⟩ := Finset.mem_erase.mp hy
            exact List.mem_toFinset.mpr ((List.mem_cons.mp (List.mem_toFinset.mp (hSub hyW))).resolve_left hne)
          have count : (W.erase x).card ≤ quota - 1 := by rw [Finset.card_erase_of_mem hx]; omega
          obtain ⟨i, hBoth, hRest⟩ :=
            ih (active &&& support x) (quota - 1) (W.erase x) rest count check.2
          simp only [Nat.testBit_and, Bool.and_eq_true] at hBoth
          obtain ⟨hActive, hX⟩ := hBoth
          refine ⟨i, hActive, ?_⟩
          intro y hy
          by_cases eq : y = x
          · subst y
            exact hX
          · exact hRest y (Finset.mem_erase.mpr ⟨eq, hy⟩)
        · have rest : W ⊆ xs.toFinset := by
            intro y hy
            exact List.mem_toFinset.mpr ((List.mem_cons.mp (List.mem_toFinset.mp (hSub hy))).resolve_left
              (by intro eq; exact hx (eq ▸ hy)))
          exact ih active quota W rest hCard check.1

theorem cover_all_windows_bits (n : ℕ) (pool : List ℕ) (masks : List (List ℕ))
    (support : ℕ → ℕ) (W : Finset ℕ)
    (hStarts : W ⊆ interiorStarts n 4) (hCard : W.card ≤ 9)
    (hAuto : ∀ start ∈ interiorStarts n 4, start ∉ pool → hits (primes n) 4 start)
    (hSupport : ∀ start ∈ pool, support start = encodeMask (fun mask => decide (start ∉ mask)) masks)
    (hCheck : fastCover support (encodeMask (fun _ => true) masks) 9 pool = true)
    (hControls : ∀ mask ∈ masks, Control n pool mask) :
    ∃ s, admissible n 4 (primes n) W s := by
  let geometric := W ∩ pool.toFinset
  have sub : geometric ⊆ pool.toFinset := Finset.inter_subset_right
  have small : geometric.card ≤ 9 := le_trans (Finset.card_le_card Finset.inter_subset_left) hCard
  obtain ⟨i, hActive, hCovered⟩ := fastCover_sound support pool _ 9 geometric sub small hCheck
  obtain ⟨mask, hIndex, _⟩ := (encodeMask_true_iff _ _ _).1 hActive
  obtain ⟨s, hn, hd, hp, hs, hitsPool⟩ := hControls mask (List.mem_of_getElem? hIndex)
  refine ⟨s, hn, hd, hp, hs, ?_⟩
  intro start hst
  by_cases inPool : start ∈ pool
  · have bit := hCovered start (Finset.mem_inter.mpr ⟨hst, List.mem_toFinset.mpr inPool⟩)
    rw [hSupport start inPool] at bit
    obtain ⟨m, hm, hv⟩ := (encodeMask_true_iff _ _ _).1 bit
    have eq : m = mask := Option.some.inj (hm.symm.trans hIndex)
    subst m
    exact hitsPool start inPool (of_decide_eq_true hv)
  · obtain ⟨p, hprime, hlo, hhi⟩ := hAuto start (hStarts hst) inPool
    exact ⟨p, hp hprime, hlo, hhi⟩

end GarpFV

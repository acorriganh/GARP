import GarpFV.Certificate
import Mathlib.Data.List.Nodup
import Mathlib.Data.List.ProdSigma

namespace GarpFV

def increasing : List ℕ → Bool
  | [] => true
  | [_] => true
  | a :: b :: xs => decide (a < b) && increasing (b :: xs)

theorem increasing_pairwise : ∀ xs : List ℕ, increasing xs = true → xs.Pairwise (· < ·)
  | [], _ => .nil
  | [_], _ => .cons (by simp) .nil
  | a :: b :: xs, h => by
    simp only [increasing, Bool.and_eq_true, decide_eq_true_eq] at h
    have tail := increasing_pairwise (b :: xs) h.2
    refine .cons ?_ tail
    intro x hx
    rcases List.mem_cons.mp hx with rfl | hx
    · exact h.1
    · exact Nat.lt_trans h.1 ((List.pairwise_cons.mp tail).1 x hx)

def pairList (xs : List ℕ) : List (ℕ × ℕ) :=
  (xs.product xs).filter fun p => decide (p.1 ≤ p.2)

private theorem pairList_membership (xs : List ℕ) (p : ℕ × ℕ) :
    p ∈ pairList xs ↔ p ∈ orderedPairs xs.toFinset := by
  rcases p with ⟨a, b⟩
  simp [pairList, orderedPairs]

/-- A structural merge used for kernel evaluation of large concrete lists. -/
def merge : ℕ → List ℕ → List ℕ → List ℕ
  | 0, xs, ys => xs ++ ys
  | _ + 1, [], ys => ys
  | _ + 1, xs, [] => xs
  | fuel + 1, x :: xs, y :: ys =>
      if x ≤ y then x :: merge fuel xs (y :: ys) else y :: merge fuel (x :: xs) ys

theorem merge_perm (fuel : ℕ) (xs ys : List ℕ) : (merge fuel xs ys).Perm (xs ++ ys) := by
  induction fuel generalizing xs ys with
  | zero => rfl
  | succ fuel ih =>
    cases xs with
    | nil => simp [merge]
    | cons x xs =>
      cases ys with
      | nil => simp [merge]
      | cons y ys =>
        simp only [merge, List.cons_append]
        split
        · exact List.Perm.cons _ (ih _ _)
        · exact (List.Perm.cons _ (ih _ _)).trans (List.perm_middle (a := y) (l₁ := x :: xs) (l₂ := ys)).symm

def sortProducts : ℕ → List ℕ → List ℕ
  | 0, xs => xs
  | _ + 1, [] => []
  | _ + 1, [x] => [x]
  | fuel + 1, x :: y :: xs =>
    let values := x :: y :: xs
    let half := values.length / 2
    merge values.length (sortProducts fuel (values.take half)) (sortProducts fuel (values.drop half))

theorem sortProducts_perm (fuel : ℕ) (xs : List ℕ) : (sortProducts fuel xs).Perm xs := by
  induction fuel generalizing xs with
  | zero => rfl
  | succ fuel ih =>
    cases xs with
    | nil => rfl
    | cons x xs =>
      cases xs with
      | nil => rfl
      | cons y xs =>
        let values := x :: y :: xs
        let half := values.length / 2
        change (merge values.length (sortProducts fuel (values.take half))
          (sortProducts fuel (values.drop half))).Perm values
        have h := (merge_perm values.length (sortProducts fuel (values.take half))
          (sortProducts fuel (values.drop half))).trans ((ih _).append (ih _))
        simpa only [List.take_append_drop] using h

def checkProducts (xs : List ℕ) : Bool :=
  let products := (pairList xs).map pairProduct
  increasing (sortProducts 20 products)

theorem checkProducts_sound (xs : List ℕ) (h : checkProducts xs = true) : Sidon xs.toFinset := by
  let products := (pairList xs).map pairProduct
  have sorted : (sortProducts 20 products).Pairwise (· < ·) := increasing_pairwise _ h
  have hnd : (sortProducts 20 products).Nodup := sorted.imp fun hlt => Nat.ne_of_lt hlt
  have hraw : products.Nodup := (sortProducts_perm _ _).nodup hnd
  apply (sidon_iff_injective xs.toFinset).2
  intro x hx y hy he
  exact List.inj_on_of_nodup_map hraw
    ((pairList_membership xs x).2 hx) ((pairList_membership xs y).2 hy) he

end GarpFV

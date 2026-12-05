import GarpFV.Semiprime
import Mathlib.Data.Finset.Sym

namespace GarpFV

private theorem card_injection {α β : Type} [DecidableEq β] {A : Finset α} {B : Finset β}
    (f : α → β) (maps : ∀ a ∈ A, f a ∈ B) (inj : Set.InjOn f (↑A : Set α)) :
    A.card ≤ B.card :=
  (Finset.card_image_iff.mpr inj).symm.trans_le
    (Finset.card_le_card fun _ h => by
      obtain ⟨a, ha, rfl⟩ := Finset.mem_image.mp h
      exact maps a ha)

private theorem shared_factor_eq {s : Finset ℕ} {x y p a b : ℕ}
    (hSidon : Sidon s) (hx : x ∈ s) (hy : y ∈ s) (ha : a ∈ s) (hb : b ∈ s)
    (hp : p.Prime) (haP : a.Prime)
    (hxEq : x = p * a) (hyEq : y = p * b) : x = y := by
  have eqprod : pairProduct (canonicalPair x b) = pairProduct (canonicalPair y a) := by
    rw [canonicalPair_prod, canonicalPair_prod, hxEq, hyEq]
    ac_rfl
  have eqPairs := (sidon_iff_injective s).1 hSidon
    (canonicalPair_mem hx hb) (canonicalPair_mem hy ha) eqprod
  have notPrime : ¬ x.Prime := hxEq.symm ▸ Nat.not_prime_mul hp.ne_one haP.ne_one
  rcases left_of_canonicalPair_eq eqPairs with h | h
  · exact h
  · exact (notPrime (h.symm ▸ haP)).elim

/-- Count by two retained factors, one omitted factor, or two omitted
factors. The last class includes repeated factors (prime squares). -/
theorem semiprime_partial_bound : PartialBoundStatement := by
  classical
  intro n s C hdom hsub hSidon hsemi
  dsimp only
  let D := omitted n s
  have factors (x : ℕ) (hx : x ∈ C) :
      ∃ ab : ℕ × ℕ, ab.1.Prime ∧ ab.2.Prime ∧ ab.1 ≤ ab.2 ∧ x = ab.1 * ab.2 := by
    rcases hsemi x hx with ⟨a, b, ha, hb, hprod⟩
    rcases le_total a b with h | h
    · exact ⟨(a,b),ha,hb,h,hprod⟩
    · exact ⟨(b,a),hb,ha,h,hprod.trans (Nat.mul_comm _ _)⟩
  let f (x : ℕ) := if hx : x ∈ C then Classical.choose (factors x hx) else (0,0)
  have fFacts (x : ℕ) (hx : x ∈ C) :
      (f x).1.Prime ∧ (f x).2.Prime ∧ (f x).1 ≤ (f x).2 ∧ x = (f x).1 * (f x).2 := by
    simpa only [f, dif_pos hx] using Classical.choose_spec (factors x hx)
  have fBound (x : ℕ) (hx : x ∈ C) : (f x).1 ≤ n.sqrt ∧ (f x).2 ≤ n := by
    obtain ⟨hp, _, ord, prod⟩ := fFacts x hx
    have hxn := (mem_domain.mp (hdom (hsub hx))).2
    rw [prod] at hxn
    exact ⟨Nat.le_sqrt.mpr (le_trans (Nat.mul_le_mul_left _ ord) hxn),
      le_trans (Nat.le_mul_of_pos_left _ hp.pos) hxn⟩
  let both := C.filter fun x => (f x).1 ∈ s ∧ (f x).2 ∈ s
  let one := C.filter fun x => ((f x).1 ∈ s ∧ (f x).2 ∉ s) ∨ ((f x).1 ∉ s ∧ (f x).2 ∈ s)
  let none := C.filter fun x => (f x).1 ∉ s ∧ (f x).2 ∉ s
  have disj₁ : Disjoint both one := by
    simp only [Finset.disjoint_left, both, one, Finset.mem_filter]
    grind
  have disj₂ : Disjoint (both ∪ one) none := by
    simp only [Finset.disjoint_left, both, one, none, Finset.mem_filter, Finset.mem_union]
    grind
  have cover : both ∪ one ∪ none = C := by
    ext x
    simp only [both, one, none, Finset.mem_filter, Finset.mem_union]
    grind
  have cardEq : C.card = both.card + one.card + none.card := by
    rw [← cover, Finset.card_union_of_disjoint disj₂, Finset.card_union_of_disjoint disj₁]
  have hb : both.card ≤ ((primes n.sqrt) \ D).card := by
    apply card_injection (fun x => (f x).1)
    · intro x hx
      obtain ⟨hx, hret, _⟩ := Finset.mem_filter.mp hx
      refine Finset.mem_sdiff.mpr ⟨mem_primes.mpr ⟨(fFacts x hx).1, (fBound x hx).1⟩, ?_⟩
      intro hD
      exact (Finset.mem_filter.mp hD).2 hret
    · intro x hx y hy eq
      obtain ⟨hx, _, hxr⟩ := Finset.mem_filter.mp hx
      obtain ⟨hy, _, hyr⟩ := Finset.mem_filter.mp hy
      obtain ⟨hp, ha, _, hxe⟩ := fFacts x hx
      obtain ⟨_, _, _, hye⟩ := fFacts y hy
      exact shared_factor_eq hSidon (hsub hx) (hsub hy) hxr hyr hp ha hxe
        (by change (f x).1 = (f y).1 at eq; rw [eq]; exact hye)
  let dropped (x : ℕ) := if (f x).1 ∈ s then (f x).2 else (f x).1
  let kept (x : ℕ) := if (f x).1 ∈ s then (f x).1 else (f x).2
  have oneFacts (x : ℕ) (hx : x ∈ one) :
      dropped x ∈ D ∧ (kept x).Prime ∧ kept x ∈ s ∧ x = dropped x * kept x := by
    obtain ⟨hx, retention⟩ := Finset.mem_filter.mp hx
    obtain ⟨hp, hq, _, hprod⟩ := fFacts x hx
    obtain ⟨boundP, boundQ⟩ := fBound x hx
    rcases retention with ⟨hP,hQ⟩ | ⟨hP,hQ⟩
    · simp only [dropped, kept, if_pos hP]
      exact ⟨Finset.mem_filter.mpr ⟨mem_primes.mpr ⟨hq,boundQ⟩,hQ⟩,hp,hP,
        hprod.trans (Nat.mul_comm _ _)⟩
    · simp only [dropped, kept, if_neg hP]
      exact ⟨Finset.mem_filter.mpr ⟨mem_primes.mpr ⟨hp,le_trans boundP (Nat.sqrt_le_self n)⟩,hP⟩,
        hq,hQ,hprod⟩
  have ho : one.card ≤ D.card := by
    apply card_injection dropped fun x hx => (oneFacts x hx).1
    intro x hx y hy eq
    obtain ⟨hxD, ha, hxr, hxe⟩ := oneFacts x hx
    obtain ⟨_, _, hyr, hye⟩ := oneFacts y hy
    exact shared_factor_eq hSidon (hsub (Finset.mem_filter.mp hx).1)
      (hsub (Finset.mem_filter.mp hy).1) hxr hyr
      (mem_primes.mp (Finset.mem_filter.mp hxD).1).1 ha hxe (by rw [eq]; exact hye)
  have hn : none.card ≤ D.sym2.card := by
    apply card_injection (fun x => Sym2.mk (f x))
    · intro x hx
      obtain ⟨hx, hp0, hq0⟩ := Finset.mem_filter.mp hx
      obtain ⟨hp,hq,_,_⟩ := fFacts x hx
      obtain ⟨bp,bq⟩ := fBound x hx
      exact Finset.mk_mem_sym2_iff.mpr
        ⟨Finset.mem_filter.mpr ⟨mem_primes.mpr ⟨hp, le_trans bp (Nat.sqrt_le_self n)⟩,hp0⟩,
          Finset.mem_filter.mpr ⟨mem_primes.mpr ⟨hq,bq⟩,hq0⟩⟩
    · intro x hx y hy eq
      have hxp := (fFacts x (Finset.mem_filter.mp hx).1).2.2.2
      have hyp := (fFacts y (Finset.mem_filter.mp hy).1).2.2.2
      rcases Sym2.mk_eq_mk_iff.mp eq with h | h
      · rw [hxp, hyp, h]
      · rw [hxp, hyp, h]
        exact Nat.mul_comm _ _
  rw [Finset.card_sdiff] at hb
  rw [Finset.card_sym2] at hn
  change C.card ≤ (primes n.sqrt).card - (D ∩ primes n.sqrt).card + D.card +
    (D.card + 1).choose 2
  omega

end GarpFV

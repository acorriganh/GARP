import GarpFV.Certificate
import Mathlib.Data.Nat.Prime.Basic
import Mathlib.Data.Nat.Factors

namespace GarpFV

theorem mem_domain {n x : ℕ} : x ∈ domain n ↔ 0 < x ∧ x ≤ n := by
  simp [domain, Nat.pos_iff_ne_zero, Nat.lt_succ_iff]

theorem mem_primes {n p : ℕ} : p ∈ primes n ↔ p.Prime ∧ p ≤ n := by
  simp only [primes, Finset.mem_filter, mem_domain]
  exact ⟨fun h => ⟨h.2, h.1.2⟩, fun h => ⟨⟨h.1.pos, h.2⟩, h.1⟩⟩

private theorem factor_with_prime {x p : ℕ} (hx : Semiprime x) (hp : p.Prime)
    (hd : p ∣ x) : ∃ q, q.Prime ∧ x = p * q := by
  rcases hx with ⟨a, b, ha, hb, rfl⟩
  rcases hp.dvd_mul.mp hd with h | h
  · have eq := (Nat.prime_dvd_prime_iff_eq hp ha).mp h
    exact ⟨b, hb, by rw [eq]⟩
  · have eq := (Nat.prime_dvd_prime_iff_eq hp hb).mp h
    exact ⟨a, ha, by rw [eq, Nat.mul_comm]⟩

def canonicalPair (x y : ℕ) : ℕ × ℕ := (min x y, max x y)

theorem canonicalPair_mem {s : Finset ℕ} {a b : ℕ} (ha : a ∈ s) (hb : b ∈ s) :
    canonicalPair a b ∈ orderedPairs s := by
  rcases le_total a b with h | h
  · simp [canonicalPair, orderedPairs, ha, hb, h]
  · simp [canonicalPair, orderedPairs, ha, hb, h]

theorem canonicalPair_prod (a b : ℕ) : pairProduct (canonicalPair a b) = a * b := by
  rcases le_total a b with h | h
  · simp [canonicalPair, pairProduct, min_eq_left h, max_eq_right h]
  · simp [canonicalPair, pairProduct, min_eq_right h, max_eq_left h, Nat.mul_comm]

theorem left_of_canonicalPair_eq {a b c d : ℕ} (h : canonicalPair a b = canonicalPair c d) :
    a = c ∨ a = d := by
  rcases le_total a b with hab | hab <;> rcases le_total c d with hcd | hcd
  · left
    simpa [canonicalPair, min_eq_left hab, min_eq_left hcd] using congrArg Prod.fst h
  · right
    simpa [canonicalPair, min_eq_left hab, min_eq_right hcd] using congrArg Prod.fst h
  · right
    simpa [canonicalPair, max_eq_left hab, max_eq_right hcd] using congrArg Prod.snd h
  · left
    simpa [canonicalPair, max_eq_left hab, max_eq_left hcd] using congrArg Prod.snd h

/-- Two semiprimes in a Sidon set cannot share a prime when their other
prime factors are both retained. This includes prime squares. -/
theorem semiprime_retained_factor_disjoint {n : ℕ} {s C : Finset ℕ}
    (hdom : s ⊆ domain n) (hpins : primes n ⊆ s) (hSidon : Sidon s)
    (hsub : C ⊆ s) (hsem : ∀ c ∈ C, Semiprime c) :
    ∀ x ∈ C, ∀ y ∈ C, x ≠ y → Disjoint (primeSupport n x) (primeSupport n y) := by
  intro x hx y hy hne
  apply Finset.disjoint_left.mpr
  intro p hpx hpy
  obtain ⟨hpn, hdx⟩ := Finset.mem_filter.mp hpx
  have hp := (mem_primes.mp hpn).1
  obtain ⟨q, hq, eqx⟩ := factor_with_prime (hsem x hx) hp hdx
  obtain ⟨r, hr, eqy⟩ := factor_with_prime (hsem y hy) hp (Finset.mem_filter.mp hpy).2
  have qle : q ≤ n := by
    calc
      q ≤ p * q := Nat.le_mul_of_pos_left _ hp.pos
      _ = x := eqx.symm
      _ ≤ n := (mem_domain.mp (hdom (hsub hx))).2
  have rle : r ≤ n := by
    calc
      r ≤ p * r := Nat.le_mul_of_pos_left _ hp.pos
      _ = y := eqy.symm
      _ ≤ n := (mem_domain.mp (hdom (hsub hy))).2
  have equality : pairProduct (canonicalPair x r) = pairProduct (canonicalPair y q) := by
    rw [canonicalPair_prod, canonicalPair_prod, eqx, eqy]
    ac_rfl
  have pairs := (sidon_iff_injective s).1 hSidon
    (canonicalPair_mem (hsub hx) (hpins (mem_primes.mpr ⟨hr, rle⟩)))
    (canonicalPair_mem (hsub hy) (hpins (mem_primes.mpr ⟨hq, qle⟩))) equality
  rcases left_of_canonicalPair_eq pairs with hxy | hxq
  · exact hne hxy
  · have hnot : ¬ x.Prime := eqx.symm ▸ Nat.not_prime_mul hp.ne_one hq.ne_one
    exact hnot (hxq.symm ▸ hq)

private def degree (x : ℕ) : ℕ := x.primeFactorsList.length

private theorem degree_prime {x : ℕ} (h : x.Prime) : degree x = 1 := by
  simp [degree, Nat.primeFactorsList_prime h]

private theorem degree_mul {x y : ℕ} (hx : x ≠ 0) (hy : y ≠ 0) :
    degree (x * y) = degree x + degree y := by
  simpa [degree] using (Nat.perm_primeFactorsList_mul hx hy).length_eq

private theorem degree_semiprime {x : ℕ} (h : Semiprime x) : degree x = 2 := by
  rcases h with ⟨p, q, hp, hq, rfl⟩
  rw [degree_mul hp.ne_zero hq.ne_zero, degree_prime hp, degree_prime hq]

private theorem degree_pos {x : ℕ} (h : 1 < x) : 0 < degree x :=
  List.length_pos_iff.mpr ((Nat.primeFactorsList_ne_nil x).2 h)

private theorem eq_of_dvd_degree {x y : ℕ} (hx : x ≠ 0) (hy : y ≠ 0)
    (degree_le : degree y ≤ degree x) (h : x ∣ y) : x = y := by
  rcases h with ⟨k, rfl⟩
  by_cases hk : k = 1
  · simp [hk]
  · have hk0 : k ≠ 0 := by
      intro hk0
      apply hy
      simp [hk0]
    have hpos := degree_pos (show 1 < k by omega)
    rw [degree_mul hx hk0] at degree_le
    omega

/-- Full prime support matching criterion, including the converse for squares. -/
theorem semiprime_matching : MatchingStatement := by
  intro n C hd hs
  constructor
  · intro hm
    have hu : primes n ∪ C ⊆ domain n := by
      intro x hx
      rcases Finset.mem_union.mp hx with hp | hc
      · exact Finset.mem_of_mem_filter _ hp
      · exact hd hc
    exact semiprime_retained_factor_disjoint hu Finset.subset_union_left hm
      Finset.subset_union_right hs
  · intro disjoint
    let s := primes n ∪ C
    have classify (x : ℕ) (hx : x ∈ s) : x.Prime ∨ x ∈ C := by
      rcases Finset.mem_union.mp hx with hp | hc
      · exact Or.inl (mem_primes.mp hp).1
      · exact Or.inr hc
    have positive (x : ℕ) (hx : x ∈ s) : 1 < x := by
      rcases classify x hx with hp | hc
      · exact hp.one_lt
      · rcases hs x hc with ⟨p,q,hp,hq,rfl⟩
        exact lt_of_lt_of_le hq.one_lt (Nat.le_mul_of_pos_left _ hp.pos)
    have degree_le (x : ℕ) (hx : x ∈ s) : degree x ≤ 2 := by
      rcases classify x hx with hp | hc
      · rw [degree_prime hp]
        decide
      · exact le_of_eq (degree_semiprime (hs x hc))
    have coprime (x y : ℕ) (hx : x ∈ C) (hy : y ∈ C) (hne : x ≠ y) :
        x.Coprime y := by
      apply Nat.coprime_of_dvd
      intro p hp hxP hyP
      have hpn := mem_primes.mpr ⟨hp, le_trans (Nat.le_of_dvd
        (by have h := positive x (Finset.mem_union_right _ hx); omega) hxP)
        (mem_domain.mp (hd hx)).2⟩
      exact (Finset.disjoint_left.mp (disjoint x hx y hy hne))
        (Finset.mem_filter.mpr ⟨hpn,hxP⟩) (Finset.mem_filter.mpr ⟨hpn,hyP⟩)
    have locate (x w y z : ℕ) (hx : x ∈ C) (hw : w ∈ s) (hy : y ∈ s) (hz : z ∈ s)
        (eq : x * w = y * z) : x = y ∨ x = z := by
      have hx0 : x ≠ 0 := by have h := positive x (Finset.mem_union_right _ hx); omega
      have hw0 : w ≠ 0 := by have h := positive w hw; omega
      have hy0 : y ≠ 0 := by have h := positive y hy; omega
      have hz0 : z ≠ 0 := by have h := positive z hz; omega
      have hxDegree := degree_semiprime (hs x hx)
      have hdvd : x ∣ y * z := ⟨w, eq.symm⟩
      rcases classify y hy with hpy | hcy
      · rcases classify z hz with hpz | hcz
        · have degrees := congrArg degree eq
          rw [degree_mul hx0 hw0, degree_mul hy0 hz0, hxDegree,
            degree_prime hpy, degree_prime hpz] at degrees
          have := degree_pos (positive w hw)
          omega
        · by_cases eqz : x = z
          · exact Or.inr eqz
          · exact Or.inl (eq_of_dvd_degree hx0 hy0 (by rw [hxDegree]; exact degree_le y hy)
              ((coprime x z hx hcz eqz).dvd_of_dvd_mul_right hdvd))
      · by_cases eqy : x = y
        · exact Or.inl eqy
        · exact Or.inr (eq_of_dvd_degree hx0 hz0 (by rw [hxDegree]; exact degree_le z hz)
            ((coprime x y hx hcy eqy).dvd_of_dvd_mul_left hdvd))
    apply (sidon_iff_injective s).2
    rintro ⟨a,b⟩ hab ⟨c,e⟩ hce eq
    change (a,b) ∈ orderedPairs s at hab
    change (c,e) ∈ orderedPairs s at hce
    change a * b = c * e at eq
    obtain ⟨hAB, hleAB⟩ := Finset.mem_filter.mp hab
    obtain ⟨hCE, hleCE⟩ := Finset.mem_filter.mp hce
    obtain ⟨ha, hb⟩ := Finset.mem_product.mp hAB
    obtain ⟨hc, he⟩ := Finset.mem_product.mp hCE
    have sortedUnique :
        (a = c ∨ a = e) → (a,b) = (c,e) := by
      rintro (rfl | rfl)
      · have hbEq := Nat.mul_left_cancel (show 0 < a by have := positive a ha; omega) eq
        exact Prod.ext rfl hbEq
      · have hbEq := Nat.mul_left_cancel (show 0 < a by have := positive a ha; omega)
          (eq.trans (Nat.mul_comm c a))
        change a ≤ b at hleAB
        change c ≤ a at hleCE
        exact Prod.ext (by omega) (by omega)
    rcases classify a ha with hpa | hca
    · rcases classify b hb with hpb | hcb
      · have div : a ∣ c * e := ⟨b,eq.symm⟩
        have hc0 : c ≠ 0 := by have := positive c hc; omega
        have he0 : e ≠ 0 := by have := positive e he; omega
        have lengths := congrArg degree eq
        rw [degree_mul hpa.ne_zero hpb.ne_zero, degree_mul hc0 he0,
          degree_prime hpa, degree_prime hpb] at lengths
        rcases classify c hc with hpc | hcc
        · rcases classify e he with hpe | hce'
          · exact sortedUnique ((hpa.dvd_mul.mp div).imp
              (Nat.prime_dvd_prime_iff_eq hpa hpc).mp (Nat.prime_dvd_prime_iff_eq hpa hpe).mp)
          · have hd := degree_semiprime (hs e hce')
            have hp := degree_prime hpc
            omega
        · have hd := degree_semiprime (hs c hcc)
          have hp := degree_pos (positive e he)
          omega
      · have swapped : b * a = c * e := (Nat.mul_comm b a).trans eq
        rcases locate b a c e hcb ha hc he swapped with h | h
        · have ha' : a = e := Nat.mul_left_cancel (show 0 < b by have := positive b hb; omega)
            (swapped.trans (by rw [h]))
          exact sortedUnique (Or.inr ha')
        · have ha' : a = c := Nat.mul_left_cancel (show 0 < b by have := positive b hb; omega)
            (swapped.trans (by rw [h, Nat.mul_comm c e]))
          exact sortedUnique (Or.inl ha')
    · exact sortedUnique (locate a b c e hca hb hc he eq)

private theorem small_prime_factor {n x : ℕ} (hx : x ≤ n) (hsem : Semiprime x) :
    ∃ p, p ∈ primes n.sqrt ∧ p ∣ x := by
  rcases hsem with ⟨a, b, ha, hb, rfl⟩
  rcases le_total a b with h | h
  · have hs : a ≤ n.sqrt := Nat.le_sqrt.mpr (le_trans (Nat.mul_le_mul_left a h) hx)
    exact ⟨a, mem_primes.mpr ⟨ha, hs⟩, dvd_mul_right _ _⟩
  · have hs : b ≤ n.sqrt := Nat.le_sqrt.mpr (le_trans (Nat.mul_le_mul_right b h) hx)
    exact ⟨b, mem_primes.mpr ⟨hb, hs⟩, dvd_mul_left _ _⟩

/-- The cardinality upper bound for any prime-retaining Sidon set. -/
theorem semiprime_card_upper {n : ℕ} {s C : Finset ℕ}
    (hdom : s ⊆ domain n) (hpins : primes n ⊆ s) (hSidon : Sidon s)
    (hsub : C ⊆ s) (hsem : ∀ c ∈ C, Semiprime c) :
    C.card ≤ (primes n.sqrt).card := by
  classical
  have hex (x : ℕ) (hx : x ∈ C) := small_prime_factor (mem_domain.mp (hdom (hsub hx))).2 (hsem x hx)
  let f (x : ℕ) := if hx : x ∈ C then Classical.choose (hex x hx) else 0
  have hf (x : ℕ) (hx : x ∈ C) : f x ∈ primes n.sqrt ∧ f x ∣ x := by
    simpa only [f, dif_pos hx] using Classical.choose_spec (hex x hx)
  have hfInj : Set.InjOn f (↑C : Set ℕ) := by
    intro x hx y hy he
    by_contra hne
    obtain ⟨hsmall, hdx⟩ := hf x hx
    have hdy : f x ∣ y := he.symm ▸ (hf y hy).2
    have hmain := mem_primes.mp hsmall
    have hp : f x ∈ primes n :=
      mem_primes.mpr ⟨hmain.1, le_trans hmain.2 (Nat.sqrt_le_self n)⟩
    exact (Finset.disjoint_left.mp (semiprime_retained_factor_disjoint hdom hpins hSidon
      hsub hsem x hx y hy hne)) (Finset.mem_filter.mpr ⟨hp, hdx⟩) (Finset.mem_filter.mpr ⟨hp, hdy⟩)
  have hincl : C.image f ⊆ primes n.sqrt := by
    intro q hq
    obtain ⟨x, hx, rfl⟩ := Finset.mem_image.mp hq
    exact (hf x hx).1
  calc
    C.card = (C.image f).card := (Finset.card_image_iff.mpr hfInj).symm
    _ ≤ (primes n.sqrt).card := Finset.card_le_card hincl

/-- The ceiling is attained by adjoining every admissible prime square. -/
theorem semiprime_sharp : SharpBoundStatement := by
  constructor
  · intro n s hdom hpins hSidon C hsub hsem
    exact semiprime_card_upper hdom hpins hSidon hsub hsem
  · intro n
    let C := (primes n.sqrt).image fun p => p * p
    have hc (x : ℕ) (hx : x ∈ C) := Finset.mem_image.mp hx
    have hDom : C ⊆ domain n := by
      intro x hx
      obtain ⟨p, hp, rfl⟩ := hc x hx
      obtain ⟨prime, small⟩ := mem_primes.mp hp
      exact mem_domain.mpr ⟨Nat.mul_pos prime.pos prime.pos,
        le_trans (Nat.mul_le_mul small small) (Nat.sqrt_le n)⟩
    have hSem : ∀ c ∈ C, Semiprime c := by
      intro x hx
      obtain ⟨p, hp, rfl⟩ := hc x hx
      have prime := (mem_primes.mp hp).1
      exact ⟨p,p,prime,prime,rfl⟩
    have hMatch : ∀ x ∈ C, ∀ y ∈ C, x ≠ y →
        Disjoint (primeSupport n x) (primeSupport n y) := by
      intro x hx y hy hne
      obtain ⟨p, hp, rfl⟩ := hc x hx
      obtain ⟨q, hq, rfl⟩ := hc y hy
      apply Finset.disjoint_left.mpr
      intro r hrp hrq
      have hr := (mem_primes.mp (Finset.mem_filter.mp hrp).1).1
      have hdp := (hr.dvd_mul.mp (Finset.mem_filter.mp hrp).2).elim id id
      have hdq := (hr.dvd_mul.mp (Finset.mem_filter.mp hrq).2).elim id id
      have eqp := (Nat.prime_dvd_prime_iff_eq hr (mem_primes.mp hp).1).mp hdp
      have eqq := (Nat.prime_dvd_prime_iff_eq hr (mem_primes.mp hq).1).mp hdq
      exact hne (by rw [← eqp, eqq])
    have hUnion : primes n ∪ C ⊆ domain n := by
      intro x hx
      rcases Finset.mem_union.mp hx with hp | hcomp
      · exact Finset.mem_of_mem_filter _ hp
      · exact hDom hcomp
    refine ⟨primes n ∪ C, C, hUnion, Finset.subset_union_left,
      (semiprime_matching n C hDom hSem).2 hMatch, Finset.subset_union_right, hSem, ?_⟩
    apply Finset.card_image_iff.mpr
    intro x _ y _ hxy
    exact Nat.mul_self_inj.mp hxy

end GarpFV

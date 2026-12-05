import GarpFV.Semiprime
import GarpFV.Thresholds
import GarpFV.Lower23
import GarpFV.Lower35
import GarpFV.Lower83
import GarpFV.Upper126
import GarpFV.Lower179

namespace GarpFV

theorem mem_interiorStarts {n d start : ℕ} :
    start ∈ interiorStarts n d ↔ 2 ≤ start ∧ start + d ≤ n := by
  simp only [interiorStarts, Finset.mem_filter, Finset.mem_range]
  omega

theorem sidon_subset {a b : Finset ℕ} (hSub : a ⊆ b) (hs : Sidon b) : Sidon a := by
  have pairSub : orderedPairs a ⊆ orderedPairs b := by
    intro x hx
    obtain ⟨prod, order⟩ := Finset.mem_filter.mp hx
    obtain ⟨left, right⟩ := Finset.mem_product.mp prod
    exact Finset.mem_filter.mpr ⟨Finset.mem_product.mpr ⟨hSub left, hSub right⟩, order⟩
  apply (sidon_iff_injective a).2
  intro x hx y hy eq
  exact (sidon_iff_injective b).1 hs (pairSub hx) (pairSub hy) eq

theorem feasible_increase_width {n d e : ℕ} {pins : Finset ℕ} (h : feasible n d pins)
    (hle : d ≤ e) : feasible n e pins := by
  obtain ⟨hd, s, hne, hdom, hpin, hSidon, hHit⟩ := h
  refine ⟨by omega, s, hne, hdom, hpin, hSidon, ?_⟩
  intro start hstart
  have hs := mem_interiorStarts.mp hstart
  obtain ⟨x, hx, hlo, hhi⟩ := hHit start (mem_interiorStarts.mpr ⟨hs.1, by omega⟩)
  exact ⟨x,hx,hlo,by omega⟩

/-- Truncating preserves old window hits. If the restriction is empty,
the old window family must also be empty and the left singleton suffices. -/
theorem feasible_restrict {m n d : ℕ} {pinsM pinsN : Finset ℕ}
    (hm : 1 ≤ m) (hmn : m ≤ n) (hp : pinsM ⊆ pinsN) (hpM : pinsM ⊆ domain m)
    (h : feasible n d pinsN) : feasible m d pinsM := by
  obtain ⟨hd, s, _, hdom, hpin, hSidon, hHit⟩ := h
  let t := s ∩ domain m
  have hits_t : ∀ start ∈ interiorStarts m d, hits t d start := by
    intro start hstart
    have hs := mem_interiorStarts.mp hstart
    obtain ⟨x, hx, hlo, hhi⟩ := hHit start (mem_interiorStarts.mpr ⟨hs.1, by omega⟩)
    exact ⟨x, Finset.mem_inter.mpr ⟨hx, mem_domain.mpr ⟨by omega, by omega⟩⟩, hlo, hhi⟩
  have pins_t : pinsM ⊆ t :=
    fun _ hx => Finset.mem_inter.mpr ⟨hpin (hp hx), hpM hx⟩
  by_cases ht : t.Nonempty
  · exact ⟨hd, t, ht, Finset.inter_subset_right, pins_t,
      sidon_subset Finset.inter_subset_left hSidon, hits_t⟩
  · have empty : t = ∅ := Finset.not_nonempty_iff_eq_empty.mp ht
    refine ⟨hd, {1}, by simp, ?_, ?_, by decide +kernel, ?_⟩
    · intro x hx
      have eq := Finset.mem_singleton.mp hx
      subst x
      exact mem_domain.mpr ⟨by decide, hm⟩
    · intro x hx
      have hx' := pins_t hx
      rw [empty] at hx'
      simp at hx'
    · intro start hstart
      obtain ⟨x, hx, _, _⟩ := hits_t start hstart
      rw [empty] at hx
      simp at hx

theorem primes_mono {m n : ℕ} (h : m ≤ n) : primes m ⊆ primes n := by
  intro p hp
  obtain ⟨prime, le⟩ := mem_primes.mp hp
  exact mem_primes.mpr ⟨prime, le_trans le h⟩

def exactPositiveWidth (n d : ℕ) (pins : Finset ℕ) : Prop :=
  feasible n d pins ∧ ∀ e < d, 0 < e → ¬ feasible n e pins

theorem exact_of_successor {n d : ℕ} {pins : Finset ℕ}
    (h : feasible n (d + 1) pins) (reject : ¬ feasible n d pins) :
    exactPositiveWidth n (d + 1) pins :=
  ⟨h, fun _ ltD _ he => reject (feasible_increase_width he (by omega))⟩

namespace IMP002

theorem boundary_decisions : claimedThresholdDecisions :=
  ⟨g82_feasible, g83_infeasible, h34_feasible, h35_infeasible, h125_feasible,
    h126_infeasible, h178_feasible, h179_infeasible⟩

private theorem g3 (n : ℕ) (hlo : 23 ≤ n) (hhi : n ≤ 82) : exactPositiveWidth n 3 ∅ := by
  apply exact_of_successor
  · exact feasible_restrict (by omega) hhi (Finset.empty_subset _) (Finset.empty_subset _) g82_feasible
  · intro hn
    exact g23_infeasible (feasible_restrict (by decide) hlo (Finset.empty_subset _) (Finset.empty_subset _) hn)

private theorem g4 (n : ℕ) (hlo : 83 ≤ n) (hhi : n ≤ 200) : exactPositiveWidth n 4 ∅ := by
  apply exact_of_successor
  · exact feasible_restrict (by omega) hhi (Finset.empty_subset _) (Finset.empty_subset _) g200_feasible
  · intro hn
    exact g83_infeasible (feasible_restrict (by decide) hlo (Finset.empty_subset _) (Finset.empty_subset _) hn)

private theorem h4 (n : ℕ) (hlo : 35 ≤ n) (hhi : n ≤ 125) :
    exactPositiveWidth n 4 (primes n) := by
  apply exact_of_successor
  · exact feasible_restrict (by omega) hhi (primes_mono hhi) (fun _ hx => Finset.mem_of_mem_filter _ hx)
      h125_feasible
  · intro hn
    exact h35_infeasible (feasible_restrict (by decide) hlo (primes_mono hlo)
      (fun _ hx => Finset.mem_of_mem_filter _ hx) hn)

private theorem h5 (n : ℕ) (hlo : 126 ≤ n) (hhi : n ≤ 178) :
    exactPositiveWidth n 5 (primes n) := by
  apply exact_of_successor
  · exact feasible_restrict (by omega) hhi (primes_mono hhi) (fun _ hx => Finset.mem_of_mem_filter _ hx)
      h178_feasible
  · intro hn
    exact h126_infeasible (feasible_restrict (by decide) hlo (primes_mono hlo)
      (fun _ hx => Finset.mem_of_mem_filter _ hx) hn)

private theorem h6 (n : ℕ) (hlo : 179 ≤ n) (hhi : n ≤ 256) :
    exactPositiveWidth n 6 (primes n) := by
  apply exact_of_successor
  · exact feasible_restrict (by omega) hhi (primes_mono hhi) (fun _ hx => Finset.mem_of_mem_filter _ hx)
      h256_feasible
  · intro hn
    exact h179_infeasible (feasible_restrict (by decide) hlo (primes_mono hlo)
      (fun _ hx => Finset.mem_of_mem_filter _ hx) hn)

theorem exact_width_ranges :
    (∀ n, 35 ≤ n → n ≤ 82 → exactPositiveWidth n 3 ∅ ∧ exactPositiveWidth n 4 (primes n)) ∧
    (∀ n, 83 ≤ n → n ≤ 125 → exactPositiveWidth n 4 ∅ ∧ exactPositiveWidth n 4 (primes n)) ∧
    (∀ n, 126 ≤ n → n ≤ 178 → exactPositiveWidth n 4 ∅ ∧ exactPositiveWidth n 5 (primes n)) ∧
    (∀ n, 179 ≤ n → n ≤ 200 → exactPositiveWidth n 4 ∅ ∧ exactPositiveWidth n 6 (primes n)) :=
  ⟨fun n a b => ⟨g3 n (by omega) b, h4 n a (by omega)⟩,
    fun n a b => ⟨g4 n a (by omega), h4 n (by omega) b⟩,
    fun n a b => ⟨g4 n (by omega) (by omega), h5 n a b⟩,
    fun n a b => ⟨g4 n (by omega) b, h6 n a (by omega)⟩⟩

end IMP002
end GarpFV

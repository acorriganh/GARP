import GarpFV.GapMetric

open GarpFV GarpFV.IMP002

private theorem pinned_cutoff (m n d : ℕ) (hn : 1 ≤ n)
    (hlo : feasible m d (primes m))
    (hhi : ¬ feasible (m + 1) d (primes (m + 1))) :
    feasible n d (primes n) ↔ n < m + 1 := by
  constructor
  · intro h
    by_contra hb
    have ge : m + 1 ≤ n := by omega
    exact hhi (feasible_restrict (by omega) ge (primes_mono ge)
      (fun _ hx => Finset.mem_of_mem_filter _ hx) h)
  · intro h
    have le : n ≤ m := by omega
    exact feasible_restrict hn le (primes_mono le)
      (fun _ hx => Finset.mem_of_mem_filter _ hx) hlo

theorem independent_cutoffs (n : ℕ) (hn : 1 ≤ n) :
    (feasible n 3 ∅ ↔ n < 83) ∧
    (feasible n 3 (primes n) ↔ n < 35) ∧
    (feasible n 4 (primes n) ↔ n < 126) ∧
    (feasible n 5 (primes n) ↔ n < 179) := by
  have unrestricted : feasible n 3 ∅ ↔ n < 83 := by
    constructor
    · intro h
      by_contra hb
      exact g83_infeasible (feasible_restrict (by decide) (by omega)
        (Finset.empty_subset _) (Finset.empty_subset _) h)
    · intro h
      exact feasible_restrict hn (by omega) (Finset.empty_subset _)
        (Finset.empty_subset _) g82_feasible
  exact ⟨unrestricted,
    pinned_cutoff 34 n 3 hn h34_feasible h35_infeasible,
    pinned_cutoff 125 n 4 hn h125_feasible h126_infeasible,
    pinned_cutoff 178 n 5 hn h178_feasible h179_infeasible⟩

#print axioms independent_cutoffs
#print axioms GarpFV.feasible_restrict
#print axioms GarpFV.endpointGap_iff_windows
#print axioms GarpFV.IMP002.exact_threshold_ranges

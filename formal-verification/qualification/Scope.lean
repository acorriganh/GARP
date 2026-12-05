import GarpFV

open GarpFV GarpFV.IMP002

example (s : Finset ℕ) :
    Sidon s ↔ Set.InjOn pairProduct ↑(orderedPairs s) := sidon_iff_injective s

example (n d : ℕ) (pins starts s : Finset ℕ) :
    checkWitness n d pins starts s = true ↔ admissible n d pins starts s :=
  checkWitness_iff n d pins starts s

example (n d : ℕ) (pins starts : Finset ℕ) (certificate : Finset (Finset ℕ)) :
    checkExhaustion n d pins starts certificate = true ↔
      certificate = (domain n).powerset ∧ ¬ ∃ s, admissible n d pins starts s :=
  checkExhaustion_iff n d pins starts certificate

example :
    WitnessClaim 179 2 fillers2 ∧ WitnessClaim 179 3 fillers3 ∧ WitnessClaim 179 5 fillers5 :=
  omission_witnesses_179

#print axioms GarpFV.sidon_iff_injective
#print axioms GarpFV.checkWitness_iff
#print axioms GarpFV.checkExhaustion_iff
#print axioms GarpFV.IMP002.omission_witnesses_179

example : fillers2 =
    [26,33,50,56,64,76,85,93,117,120,124,135,140,144,147,154,161,169,175] := rfl
example : fillers3 =
    [27,33,50,56,64,75,85,93,116,120,124,133,143,147,155,158,162,171,176] := rfl
example : fillers5 =
    [25,33,50,56,64,76,85,93,117,120,124,135,140,144,147,155,161,169,176] := rfl

example (n : ℕ) (lower : 179 ≤ n) (upper : n ≤ 185) :
    WitnessClaim n 2 fillers2 ∧ WitnessClaim n 3 fillers3 ∧ WitnessClaim n 5 fillers5 :=
  omission_witnesses_through_185 n lower upper

example : feasible 82 3 ∅ := g82_feasible
example : feasible 34 3 (primes 34) := h34_feasible
example : feasible 125 4 (primes 125) := h125_feasible
example : feasible 178 5 (primes 178) := h178_feasible
example : feasible 200 4 ∅ := g200_feasible
example : feasible 256 6 (primes 256) := h256_feasible
example : ¬ feasible 126 4 (primes 126) := h126_infeasible

example : tenStarts = {25, 32, 55, 62, 74, 85, 93, 115, 121, 122} := rfl
example : ¬ ∃ s, admissible 126 4 (primes 126) tenStarts s := ten_windows_infeasible

#print axioms GarpFV.semiprime_retained_factor_disjoint
#print axioms GarpFV.semiprime_card_upper
#print axioms GarpFV.IMP002.omission_witnesses_through_185
#print axioms GarpFV.IMP002.g82_feasible
#print axioms GarpFV.IMP002.h34_feasible
#print axioms GarpFV.IMP002.h125_feasible
#print axioms GarpFV.IMP002.h178_feasible
#print axioms GarpFV.IMP002.g200_feasible
#print axioms GarpFV.IMP002.h256_feasible
#print axioms GarpFV.IMP002.ten_windows_infeasible
#print axioms GarpFV.IMP002.h126_infeasible

example : MatchingStatement := semiprime_matching
example : SharpBoundStatement := semiprime_sharp
example : claimedThresholdDecisions :=
  ⟨g82_feasible, g83_infeasible, h34_feasible, h35_infeasible, h125_feasible,
    h126_infeasible, h178_feasible, h179_infeasible⟩

#print axioms GarpFV.semiprime_matching
#print axioms GarpFV.semiprime_sharp
#print axioms GarpFV.checkTrace_sound
#print axioms GarpFV.windowRefutation_sound
#print axioms GarpFV.IMP002.h35_infeasible
#print axioms GarpFV.IMP002.g83_infeasible
#print axioms GarpFV.IMP002.h179_infeasible

example : PartialBoundStatement := semiprime_partial_bound

#print axioms GarpFV.semiprime_partial_bound

example (n : ℕ) (min : 179 ≤ n) (max : n ≤ 185) :
    ExactOmissionWitness n 2 fillers2 ∧ ExactOmissionWitness n 3 fillers3 ∧
      ExactOmissionWitness n 5 fillers5 := exact_omission_witnesses_179_to_185 n min max

#print axioms GarpFV.endpointGap_iff_windows
#print axioms GarpFV.IMP002.g23_infeasible
#print axioms GarpFV.IMP002.boundary_decisions
#print axioms GarpFV.IMP002.exact_threshold_ranges
#print axioms GarpFV.IMP002.exact_omission_witnesses_179_to_185

example : claimedGlobalMinimum := globally_minimal_ten_windows

#print axioms GarpFV.IMP002.globally_minimal_ten_windows
#print axioms GarpFV.IMP002.smaller_window_systems_feasible
#print axioms GarpFV.cover_all_windows_bits
#print axioms GarpFV.trace_complete
#print axioms GarpFV.feasible_restrict

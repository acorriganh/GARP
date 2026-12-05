import GarpFV.GapMetric
import GarpFV.IMP002

namespace GarpFV.IMP002

def ExactOmissionWitness (n p : ℕ) (composites : List ℕ) : Prop :=
  WitnessClaim n p composites ∧ EndpointGapLe n (witness n p composites) 4 ∧
    ∀ e < 4, ¬ EndpointGapLe n (witness n p composites) e

private theorem exactWitness_of_optimum {n p : ℕ} {composites : List ℕ} (hn : 179 ≤ n)
    (hu : n ≤ 185) (certificate : WitnessClaim n p composites) :
    ExactOmissionWitness n p composites := by
  obtain ⟨_, _, _, atLeast⟩ := exact_threshold_ranges
  obtain ⟨_, blocked⟩ := (atLeast n hn (by omega)).1
  obtain ⟨hne, hdom, _, hSidon, hits⟩ := certificate.1
  refine ⟨certificate, (endpointGap_iff_windows (by omega) hdom).2 hits, ?_⟩
  intro e he gap
  exact blocked e he ⟨_, hne, hdom, Finset.empty_subset _, hSidon, gap⟩

theorem exact_omission_witnesses_179_to_185 (n : ℕ) (hn : 179 ≤ n) (hu : n ≤ 185) :
    ExactOmissionWitness n 2 fillers2 ∧ ExactOmissionWitness n 3 fillers3 ∧
      ExactOmissionWitness n 5 fillers5 := by
  obtain ⟨h2,h3,h5⟩ := omission_witnesses_through_185 n hn hu
  exact ⟨exactWitness_of_optimum hn hu h2, exactWitness_of_optimum hn hu h3,
    exactWitness_of_optimum hn hu h5⟩

end GarpFV.IMP002

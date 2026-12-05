import GarpFV.WindowWitness

namespace GarpFV.IMP002

def witnessValues (n p : ℕ) (composites : List ℕ) : List ℕ :=
  (List.range (n + 1)).filter (fun k => decide (k.Prime ∧ k ≠ p ∧ k ≠ 31)) ++ composites

def witness (n p : ℕ) (composites : List ℕ) : Finset ℕ :=
  (witnessValues n p composites).toFinset

def fillers2 : List ℕ :=
  [26, 33, 50, 56, 64, 76, 85, 93, 117, 120, 124, 135, 140, 144, 147, 154, 161, 169, 175]
def fillers3 : List ℕ :=
  [27, 33, 50, 56, 64, 75, 85, 93, 116, 120, 124, 133, 143, 147, 155, 158, 162, 171, 176]
def fillers5 : List ℕ :=
  [25, 33, 50, 56, 64, 76, 85, 93, 117, 120, 124, 135, 140, 144, 147, 155, 161, 169, 176]

def WitnessClaim (n p : ℕ) (composites : List ℕ) : Prop :=
  admissible n 4 ∅ (interiorStarts n 4) (witness n p composites) ∧
    omitted n (witness n p composites) = {p, 31}

instance (n p : ℕ) (composites : List ℕ) : Decidable (WitnessClaim n p composites) :=
  inferInstanceAs (Decidable (_ ∧ _))

theorem witness_of_properties (n p : ℕ) (composites : List ℕ)
    (hSidon : Sidon (witness n p composites))
    (hDomain : (witness n p composites).Nonempty ∧ witness n p composites ⊆ domain n)
    (hWindows : ∀ start ∈ interiorStarts n 4, hits (witness n p composites) 4 start)
    (hOmit : omitted n (witness n p composites) = {p, 31}) :
    WitnessClaim n p composites :=
  ⟨⟨hDomain.1, hDomain.2, Finset.empty_subset _, hSidon, hWindows⟩, hOmit⟩

theorem witness_of_checks (n p : ℕ) (composites : List ℕ)
    (hProducts : checkProducts (witnessValues n p composites) = true)
    (hDomain : (witness n p composites).Nonempty ∧ witness n p composites ⊆ domain n)
    (hWindows : ∀ start ∈ interiorStarts n 4, hits (witness n p composites) 4 start)
    (hOmit : omitted n (witness n p composites) = {p, 31}) :
    WitnessClaim n p composites :=
  witness_of_properties n p composites (checkProducts_sound _ hProducts) hDomain hWindows hOmit

set_option maxRecDepth 10000 in
set_option maxHeartbeats 0 in
theorem omission_witnesses_179 :
    WitnessClaim 179 2 fillers2 ∧ WitnessClaim 179 3 fillers3 ∧ WitnessClaim 179 5 fillers5 := by
  refine ⟨witness_of_checks 179 2 fillers2 ?_ ?_ ?_ ?_,
    witness_of_checks 179 3 fillers3 ?_ ?_ ?_ ?_,
    witness_of_checks 179 5 fillers5 ?_ ?_ ?_ ?_⟩ <;> decide +kernel

set_option maxRecDepth 10000 in
set_option maxHeartbeats 0 in
theorem omission_witnesses_185 :
    WitnessClaim 185 2 fillers2 ∧ WitnessClaim 185 3 fillers3 ∧ WitnessClaim 185 5 fillers5 := by
  refine ⟨witness_of_checks 185 2 fillers2 ?_ ?_ ?_ ?_,
    witness_of_checks 185 3 fillers3 ?_ ?_ ?_ ?_,
    witness_of_checks 185 5 fillers5 ?_ ?_ ?_ ?_⟩ <;> decide +kernel

/-- Transfer a witness without changing its finite set. The smaller
window list and omission set are checked explicitly at each size. -/
theorem witness_transport (n m p : ℕ) (composites : List ℕ)
    (base : WitnessClaim m p composites)
    (same : witness n p composites = witness m p composites)
    (hDomain : (witness n p composites).Nonempty ∧ witness n p composites ⊆ domain n)
    (hWindows : ∀ start ∈ interiorStarts n 4, hits (witness n p composites) 4 start)
    (hOmit : omitted n (witness n p composites) = {p, 31}) :
    WitnessClaim n p composites := by
  refine witness_of_properties n p composites ?_ hDomain hWindows hOmit
  rw [same]
  exact base.1.2.2.2.1

set_option maxRecDepth 10000 in
set_option maxHeartbeats 0 in
private theorem omission_witnesses_180 :
    WitnessClaim 180 2 fillers2 ∧ WitnessClaim 180 3 fillers3 ∧ WitnessClaim 180 5 fillers5 := by
  refine ⟨witness_transport 180 179 2 fillers2 omission_witnesses_179.1 ?_ ?_ ?_ ?_,
    witness_transport 180 179 3 fillers3 omission_witnesses_179.2.1 ?_ ?_ ?_ ?_,
    witness_transport 180 179 5 fillers5 omission_witnesses_179.2.2 ?_ ?_ ?_ ?_⟩ <;> decide +kernel

set_option maxRecDepth 10000 in
set_option maxHeartbeats 0 in
private theorem omission_witnesses_181 :
    WitnessClaim 181 2 fillers2 ∧ WitnessClaim 181 3 fillers3 ∧ WitnessClaim 181 5 fillers5 := by
  refine ⟨witness_transport 181 185 2 fillers2 omission_witnesses_185.1 ?_ ?_ ?_ ?_,
    witness_transport 181 185 3 fillers3 omission_witnesses_185.2.1 ?_ ?_ ?_ ?_,
    witness_transport 181 185 5 fillers5 omission_witnesses_185.2.2 ?_ ?_ ?_ ?_⟩ <;> decide +kernel

set_option maxRecDepth 10000 in
set_option maxHeartbeats 0 in
private theorem omission_witnesses_182 :
    WitnessClaim 182 2 fillers2 ∧ WitnessClaim 182 3 fillers3 ∧ WitnessClaim 182 5 fillers5 := by
  refine ⟨witness_transport 182 185 2 fillers2 omission_witnesses_185.1 ?_ ?_ ?_ ?_,
    witness_transport 182 185 3 fillers3 omission_witnesses_185.2.1 ?_ ?_ ?_ ?_,
    witness_transport 182 185 5 fillers5 omission_witnesses_185.2.2 ?_ ?_ ?_ ?_⟩ <;> decide +kernel

set_option maxRecDepth 10000 in
set_option maxHeartbeats 0 in
private theorem omission_witnesses_183 :
    WitnessClaim 183 2 fillers2 ∧ WitnessClaim 183 3 fillers3 ∧ WitnessClaim 183 5 fillers5 := by
  refine ⟨witness_transport 183 185 2 fillers2 omission_witnesses_185.1 ?_ ?_ ?_ ?_,
    witness_transport 183 185 3 fillers3 omission_witnesses_185.2.1 ?_ ?_ ?_ ?_,
    witness_transport 183 185 5 fillers5 omission_witnesses_185.2.2 ?_ ?_ ?_ ?_⟩ <;> decide +kernel

set_option maxRecDepth 10000 in
set_option maxHeartbeats 0 in
private theorem omission_witnesses_184 :
    WitnessClaim 184 2 fillers2 ∧ WitnessClaim 184 3 fillers3 ∧ WitnessClaim 184 5 fillers5 := by
  refine ⟨witness_transport 184 185 2 fillers2 omission_witnesses_185.1 ?_ ?_ ?_ ?_,
    witness_transport 184 185 3 fillers3 omission_witnesses_185.2.1 ?_ ?_ ?_ ?_,
    witness_transport 184 185 5 fillers5 omission_witnesses_185.2.2 ?_ ?_ ?_ ?_⟩ <;> decide +kernel

theorem omission_witnesses_through_185 (n : ℕ) (lower : 179 ≤ n) (upper : n ≤ 185) :
    WitnessClaim n 2 fillers2 ∧ WitnessClaim n 3 fillers3 ∧ WitnessClaim n 5 fillers5 := by
  have cases : n = 179 ∨ n = 180 ∨ n = 181 ∨ n = 182 ∨ n = 183 ∨ n = 184 ∨ n = 185 := by omega
  rcases cases with rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact omission_witnesses_179
  · exact omission_witnesses_180
  · exact omission_witnesses_181
  · exact omission_witnesses_182
  · exact omission_witnesses_183
  · exact omission_witnesses_184
  · exact omission_witnesses_185

end GarpFV.IMP002

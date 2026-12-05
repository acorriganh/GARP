import GarpFV.WindowWitness

namespace GarpFV.IMP002

-- Source member SHA-256: 6ecd06863f4f4f35a1baf0cf86d46f52515700669d82d116631ca63d1736e7fe

-- threshold-082-g-3
set_option maxRecDepth 20000 in
set_option maxHeartbeats 0 in
theorem g82_feasible : feasible 82 3 ∅ := by
  let values : List ℕ := [4, 7, 10, 13, 15, 17, 19, 22, 24, 27, 29, 31, 34, 37, 39, 41, 43, 46, 47, 50, 53, 56, 59, 61, 64, 67, 70, 73, 76, 79]
  refine ⟨by decide, values.toFinset, ?_, ?_, ?_, ?_, ?_⟩
  · decide +kernel
  · decide +kernel
  · decide +kernel
  · exact checkProducts_sound values (by decide +kernel)
  · decide +kernel

-- pilot-034-h-upper
set_option maxRecDepth 20000 in
set_option maxHeartbeats 0 in
theorem h34_feasible : feasible 34 3 (primes 34) := by
  let values : List ℕ := [2, 3, 5, 7, 8, 11, 13, 16, 17, 19, 21, 23, 25, 27, 29, 31]
  refine ⟨by decide, values.toFinset, ?_, ?_, ?_, ?_, ?_⟩
  · decide +kernel
  · decide +kernel
  · decide +kernel
  · exact checkProducts_sound values (by decide +kernel)
  · decide +kernel

-- threshold-125-h-4
set_option maxRecDepth 20000 in
set_option maxHeartbeats 0 in
theorem h125_feasible : feasible 125 4 (primes 125) := by
  let values : List ℕ := [2, 3, 5, 7, 11, 13, 17, 19, 23, 27, 29, 31, 32, 36, 37, 41, 43, 47, 49, 53, 56, 59, 61, 65, 67, 71, 73, 75, 79, 83, 86, 89, 93, 97, 101, 103, 107, 109, 113, 114, 116, 120, 121]
  refine ⟨by decide, values.toFinset, ?_, ?_, ?_, ?_, ?_⟩
  · decide +kernel
  · decide +kernel
  · decide +kernel
  · exact checkProducts_sound values (by decide +kernel)
  · decide +kernel

-- threshold-178-h-5
set_option maxRecDepth 20000 in
set_option maxHeartbeats 0 in
theorem h178_feasible : feasible 178 5 (primes 178) := by
  let values : List ℕ := [2, 3, 5, 7, 11, 13, 17, 19, 23, 24, 29, 31, 32, 37, 41, 43, 47, 49, 53, 57, 59, 61, 62, 67, 71, 73, 75, 79, 83, 85, 89, 92, 97, 101, 103, 107, 109, 113, 117, 121, 126, 127, 131, 135, 137, 139, 144, 149, 151, 154, 157, 162, 163, 167, 169, 173]
  refine ⟨by decide, values.toFinset, ?_, ?_, ?_, ?_, ?_⟩
  · decide +kernel
  · decide +kernel
  · decide +kernel
  · exact checkProducts_sound values (by decide +kernel)
  · decide +kernel

-- threshold-200-g-4
set_option maxRecDepth 20000 in
set_option maxHeartbeats 0 in
theorem g200_feasible : feasible 200 4 ∅ := by
  let values : List ℕ := [2, 3, 7, 11, 13, 17, 20, 24, 27, 31, 34, 37, 41, 45, 49, 53, 57, 61, 65, 69, 73, 76, 80, 83, 86, 89, 93, 97, 101, 103, 107, 109, 113, 116, 118, 121, 125, 127, 131, 134, 137, 139, 142, 145, 149, 151, 154, 158, 162, 163, 167, 169, 173, 175, 179, 181, 184, 188, 191, 193, 197]
  refine ⟨by decide, values.toFinset, ?_, ?_, ?_, ?_, ?_⟩
  · decide +kernel
  · decide +kernel
  · decide +kernel
  · exact checkProducts_sound values (by decide +kernel)
  · decide +kernel

-- threshold-256-h-6
set_option maxRecDepth 20000 in
set_option maxHeartbeats 0 in
theorem h256_feasible : feasible 256 6 (primes 256) := by
  let values : List ℕ := [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 90, 91, 97, 101, 103, 107, 109, 113, 114, 120, 121, 127, 131, 137, 139, 140, 141, 147, 149, 151, 157, 163, 167, 173, 179, 181, 184, 189, 191, 193, 197, 199, 205, 211, 216, 218, 223, 227, 229, 233, 239, 241, 244, 250, 251]
  refine ⟨by decide, values.toFinset, ?_, ?_, ?_, ?_, ?_⟩
  · decide +kernel
  · decide +kernel
  · decide +kernel
  · exact checkProducts_sound values (by decide +kernel)
  · decide +kernel

end GarpFV.IMP002

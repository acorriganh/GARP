import GarpFV.ControlData

namespace GarpFV.IMP002

-- Frozen control row 130
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control130 : Control 126 pool126 [33, 54, 55, 90, 91, 92, 93, 117, 118, 119] := by
  refine control_of_witness 126 pool126 [33, 54, 55, 90, 91, 92, 93, 117, 118, 119] [2, 3, 5, 7, 11, 13, 17, 19, 23, 24, 26, 29, 31, 32, 37, 41, 43, 47, 49, 53, 59, 61, 63, 67, 71, 73, 75, 79, 83, 85, 89, 97, 101, 103, 107, 109, 113, 116, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 233
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control233 : Control 126 pool126 [24, 25, 48, 49, 54, 55, 75, 85, 91, 92, 93, 120] := by
  refine control_of_witness 126 pool126 [24, 25, 48, 49, 54, 55, 75, 85, 91, 92, 93, 120] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 33, 37, 41, 43, 47, 53, 59, 61, 63, 67, 71, 73, 74, 79, 83, 84, 89, 90, 97, 101, 103, 107, 109, 113, 115, 119, 124] ?_ ?_ ?_ <;> decide +kernel

def masks17 : List (List ℕ) := [[33, 54, 55, 90, 91, 92, 93, 117, 118, 119], [24, 25, 48, 49, 54, 55, 75, 85, 91, 92, 93, 120]]

theorem controls17 : ∀ mask ∈ masks17, Control 126 pool126 mask := by
  intro mask h
  simp only [masks17, List.mem_cons, List.not_mem_nil, or_false] at h
  rcases h with rfl | rfl
  · exact control130
  · exact control233

end GarpFV.IMP002

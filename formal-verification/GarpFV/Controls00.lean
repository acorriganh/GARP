import GarpFV.ControlData

namespace GarpFV.IMP002

-- Frozen control row 0
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control0 : Control 126 pool126 [32] := by
  refine control_of_witness 126 pool126 [32] [2, 3, 5, 7, 11, 13, 17, 19, 23, 26, 29, 31, 36, 37, 41, 43, 47, 50, 53, 56, 59, 61, 64, 67, 71, 73, 77, 79, 83, 85, 89, 93, 97, 101, 103, 107, 109, 113, 117, 120, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 1
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control1 : Control 126 pool126 [62] := by
  refine control_of_witness 126 pool126 [62] [2, 3, 5, 7, 11, 13, 17, 19, 23, 26, 29, 31, 32, 36, 37, 41, 43, 47, 49, 53, 56, 59, 61, 66, 67, 71, 73, 75, 79, 83, 85, 89, 93, 97, 101, 103, 107, 109, 113, 117, 120, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 2
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control2 : Control 126 pool126 [74] := by
  refine control_of_witness 126 pool126 [74] [2, 3, 5, 7, 11, 13, 17, 19, 23, 27, 29, 31, 32, 36, 37, 41, 43, 47, 49, 53, 56, 59, 61, 65, 67, 71, 73, 78, 79, 83, 86, 89, 93, 97, 101, 103, 107, 109, 113, 116, 120, 121, 125] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 3
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control3 : Control 126 pool126 [122] := by
  refine control_of_witness 126 pool126 [122] [2, 3, 5, 7, 11, 13, 17, 19, 23, 27, 29, 31, 32, 36, 37, 41, 43, 47, 49, 53, 56, 59, 61, 65, 67, 71, 73, 75, 79, 83, 86, 89, 93, 97, 101, 103, 107, 109, 113, 114, 116, 120, 121] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 4
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control4 : Control 126 pool126 [33, 48, 49, 84, 85] := by
  refine control_of_witness 126 pool126 [33, 48, 49, 84, 85] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 37, 41, 43, 47, 53, 56, 59, 61, 63, 67, 71, 73, 77, 79, 83, 89, 93, 97, 101, 103, 107, 109, 113, 116, 120, 122] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 31
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control31 : Control 126 pool126 [24, 25, 33, 54, 55, 75, 121] := by
  refine control_of_witness 126 pool126 [24, 25, 33, 54, 55, 75, 121] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 37, 41, 43, 47, 49, 53, 59, 61, 63, 67, 71, 73, 74, 79, 83, 85, 89, 93, 97, 101, 103, 107, 109, 113, 116, 120, 125] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 10
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control10 : Control 126 pool126 [33, 48, 49, 114, 115, 116] := by
  refine control_of_witness 126 pool126 [33, 48, 49, 114, 115, 116] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 37, 41, 43, 47, 53, 56, 59, 61, 63, 67, 71, 73, 77, 79, 83, 86, 89, 93, 97, 101, 103, 107, 109, 113, 120, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 11
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control11 : Control 126 pool126 [33, 84, 85, 93, 114, 119] := by
  refine control_of_witness 126 pool126 [33, 84, 85, 93, 114, 119] [2, 3, 5, 7, 11, 13, 17, 19, 23, 27, 29, 31, 32, 37, 41, 43, 47, 49, 53, 56, 59, 61, 65, 67, 71, 73, 75, 79, 83, 89, 92, 97, 101, 103, 107, 109, 113, 118, 123] ?_ ?_ ?_ <;> decide +kernel

def masks0 : List (List ℕ) := [[32], [62], [74], [122], [33, 48, 49, 84, 85], [24, 25, 33, 54, 55, 75, 121], [33, 48, 49, 114, 115, 116], [33, 84, 85, 93, 114, 119]]

theorem controls0 : ∀ mask ∈ masks0, Control 126 pool126 mask := by
  intro mask h
  simp only [masks0, List.mem_cons, List.not_mem_nil, or_false] at h
  rcases h with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact control0
  · exact control1
  · exact control2
  · exact control3
  · exact control4
  · exact control31
  · exact control10
  · exact control11

end GarpFV.IMP002

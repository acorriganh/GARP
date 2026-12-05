import GarpFV.ControlData

namespace GarpFV.IMP002

-- Frozen control row 26
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control26 : Control 126 pool126 [54, 55, 84, 85, 93, 114, 119] := by
  refine control_of_witness 126 pool126 [54, 55, 84, 85, 93, 114, 119] [2, 3, 5, 7, 11, 13, 17, 19, 23, 27, 29, 31, 32, 36, 37, 41, 43, 47, 49, 53, 59, 61, 65, 67, 71, 73, 75, 79, 83, 89, 92, 97, 101, 103, 107, 109, 113, 118, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 32
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control32 : Control 126 pool126 [24, 25, 33, 48, 49, 63, 84, 93] := by
  refine control_of_witness 126 pool126 [24, 25, 33, 48, 49, 63, 84, 93] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 37, 41, 43, 47, 53, 55, 59, 61, 62, 67, 71, 73, 75, 79, 83, 88, 89, 92, 97, 101, 103, 107, 109, 113, 117, 119, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 142
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control142 : Control 126 pool126 [24, 25, 90, 114, 115, 116, 117, 118, 119, 120] := by
  refine control_of_witness 126 pool126 [24, 25, 90, 114, 115, 116, 117, 118, 119, 120] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 33, 37, 41, 43, 47, 49, 53, 56, 59, 61, 63, 67, 71, 73, 75, 79, 83, 85, 89, 94, 97, 101, 103, 107, 109, 113, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 151
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control151 : Control 126 pool126 [24, 25, 33, 75, 84, 117, 118, 119, 120, 121] := by
  refine control_of_witness 126 pool126 [24, 25, 33, 75, 84, 117, 118, 119, 120, 121] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 37, 41, 43, 47, 49, 53, 55, 59, 61, 63, 67, 71, 73, 74, 79, 83, 88, 89, 93, 97, 101, 103, 107, 109, 113, 116, 125] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 33
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control33 : Control 126 pool126 [24, 25, 33, 48, 49, 63, 85, 93] := by
  refine control_of_witness 126 pool126 [24, 25, 33, 48, 49, 63, 85, 93] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 37, 41, 43, 47, 53, 55, 59, 61, 62, 67, 71, 73, 75, 79, 83, 84, 89, 92, 97, 101, 103, 107, 109, 113, 117, 119, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 100
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control100 : Control 126 pool126 [84, 85, 93, 114, 115, 116, 117, 118, 119] := by
  refine control_of_witness 126 pool126 [84, 85, 93, 114, 115, 116, 117, 118, 119] [2, 3, 5, 7, 11, 13, 17, 19, 23, 26, 29, 31, 32, 36, 37, 41, 43, 47, 49, 53, 55, 59, 61, 63, 67, 71, 73, 75, 79, 83, 89, 92, 97, 101, 103, 107, 109, 113, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 35
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control35 : Control 126 pool126 [33, 63, 84, 85, 90, 91, 92, 93] := by
  refine control_of_witness 126 pool126 [33, 63, 84, 85, 90, 91, 92, 93] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 37, 41, 43, 47, 49, 53, 56, 59, 61, 62, 67, 71, 73, 76, 79, 83, 89, 97, 101, 103, 107, 109, 113, 117, 120, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 58
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control58 : Control 126 pool126 [33, 84, 85, 116, 117, 118, 119, 120] := by
  refine control_of_witness 126 pool126 [33, 84, 85, 116, 117, 118, 119, 120] [2, 3, 5, 7, 11, 13, 17, 19, 23, 26, 29, 31, 32, 37, 41, 43, 47, 49, 53, 56, 59, 61, 63, 67, 71, 73, 75, 79, 83, 89, 93, 97, 101, 103, 107, 109, 113, 115, 124] ?_ ?_ ?_ <;> decide +kernel

def masks5 : List (List ℕ) := [[54, 55, 84, 85, 93, 114, 119], [24, 25, 33, 48, 49, 63, 84, 93], [24, 25, 90, 114, 115, 116, 117, 118, 119, 120], [24, 25, 33, 75, 84, 117, 118, 119, 120, 121], [24, 25, 33, 48, 49, 63, 85, 93], [84, 85, 93, 114, 115, 116, 117, 118, 119], [33, 63, 84, 85, 90, 91, 92, 93], [33, 84, 85, 116, 117, 118, 119, 120]]

theorem controls5 : ∀ mask ∈ masks5, Control 126 pool126 mask := by
  intro mask h
  simp only [masks5, List.mem_cons, List.not_mem_nil, or_false] at h
  rcases h with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact control26
  · exact control32
  · exact control142
  · exact control151
  · exact control33
  · exact control100
  · exact control35
  · exact control58

end GarpFV.IMP002

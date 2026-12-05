import GarpFV.ControlData

namespace GarpFV.IMP002

-- Frozen control row 86
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control86 : Control 126 pool126 [63, 84, 85, 90, 91, 92, 93, 118, 119] := by
  refine control_of_witness 126 pool126 [63, 84, 85, 90, 91, 92, 93, 118, 119] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 36, 37, 41, 43, 47, 49, 53, 56, 59, 61, 62, 67, 71, 73, 76, 79, 83, 89, 97, 101, 103, 107, 109, 113, 117, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 103
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control103 : Control 126 pool126 [24, 25, 48, 49, 90, 91, 114, 115, 120] := by
  refine control_of_witness 126 pool126 [24, 25, 48, 49, 90, 91, 114, 115, 120] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 33, 37, 41, 43, 47, 53, 56, 59, 61, 63, 67, 71, 73, 75, 79, 83, 86, 89, 95, 97, 101, 103, 107, 109, 113, 119, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 89
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control89 : Control 126 pool126 [33, 54, 55, 85, 90, 91, 117, 118, 119] := by
  refine control_of_witness 126 pool126 [33, 54, 55, 85, 90, 91, 117, 118, 119] [2, 3, 5, 7, 11, 13, 17, 19, 23, 26, 29, 31, 32, 37, 41, 43, 47, 49, 53, 59, 61, 63, 67, 71, 73, 75, 79, 83, 84, 89, 95, 97, 101, 103, 107, 109, 113, 116, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 44
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control44 : Control 126 pool126 [54, 55, 75, 84, 85, 114, 115, 116] := by
  refine control_of_witness 126 pool126 [54, 55, 75, 84, 85, 114, 115, 116] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 36, 37, 41, 43, 47, 49, 53, 59, 61, 63, 67, 71, 73, 74, 79, 83, 89, 93, 97, 101, 103, 107, 109, 113, 120, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 48
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control48 : Control 126 pool126 [33, 90, 91, 92, 93, 114, 115, 116] := by
  refine control_of_witness 126 pool126 [33, 90, 91, 92, 93, 114, 115, 116] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 37, 41, 43, 47, 49, 53, 56, 59, 61, 63, 67, 71, 73, 75, 79, 83, 86, 89, 97, 101, 103, 107, 109, 113, 120, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 34
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control34 : Control 126 pool126 [48, 49, 84, 85, 90, 91, 92, 93] := by
  refine control_of_witness 126 pool126 [48, 49, 84, 85, 90, 91, 92, 93] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 34, 37, 41, 43, 47, 53, 56, 59, 61, 63, 67, 71, 73, 77, 79, 83, 89, 97, 101, 103, 107, 109, 113, 116, 120, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 75
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control75 : Control 126 pool126 [24, 25, 33, 75, 90, 91, 92, 93, 116] := by
  refine control_of_witness 126 pool126 [24, 25, 33, 75, 90, 91, 92, 93, 116] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 37, 41, 43, 47, 49, 53, 56, 59, 61, 63, 67, 71, 73, 74, 79, 83, 87, 89, 97, 101, 103, 107, 109, 113, 115, 120, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 59
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control59 : Control 126 pool126 [25, 33, 54, 55, 114, 119, 120, 121] := by
  refine control_of_witness 126 pool126 [25, 33, 54, 55, 114, 119, 120, 121] [2, 3, 5, 7, 11, 13, 17, 19, 23, 24, 29, 31, 32, 37, 41, 43, 47, 49, 53, 59, 61, 63, 67, 71, 73, 76, 79, 83, 85, 89, 93, 97, 101, 103, 107, 109, 113, 118, 125] ?_ ?_ ?_ <;> decide +kernel

def masks3 : List (List ℕ) := [[63, 84, 85, 90, 91, 92, 93, 118, 119], [24, 25, 48, 49, 90, 91, 114, 115, 120], [33, 54, 55, 85, 90, 91, 117, 118, 119], [54, 55, 75, 84, 85, 114, 115, 116], [33, 90, 91, 92, 93, 114, 115, 116], [48, 49, 84, 85, 90, 91, 92, 93], [24, 25, 33, 75, 90, 91, 92, 93, 116], [25, 33, 54, 55, 114, 119, 120, 121]]

theorem controls3 : ∀ mask ∈ masks3, Control 126 pool126 mask := by
  intro mask h
  simp only [masks3, List.mem_cons, List.not_mem_nil, or_false] at h
  rcases h with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact control86
  · exact control103
  · exact control89
  · exact control44
  · exact control48
  · exact control34
  · exact control75
  · exact control59

end GarpFV.IMP002

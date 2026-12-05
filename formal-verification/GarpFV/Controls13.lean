import GarpFV.ControlData

namespace GarpFV.IMP002

-- Frozen control row 267
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control267 : Control 126 pool126 [24, 25, 54, 55, 75, 91, 92, 93, 117, 118, 119, 120, 121] := by
  refine control_of_witness 126 pool126 [24, 25, 54, 55, 75, 91, 92, 93, 117, 118, 119, 120, 121] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 33, 37, 41, 43, 47, 49, 53, 59, 61, 63, 67, 71, 73, 74, 79, 83, 85, 89, 90, 97, 101, 103, 107, 109, 113, 116, 125] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 24
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control24 : Control 126 pool126 [33, 54, 55, 84, 93, 114, 119] := by
  refine control_of_witness 126 pool126 [33, 54, 55, 84, 93, 114, 119] [2, 3, 5, 7, 11, 13, 17, 19, 23, 27, 29, 31, 32, 37, 41, 43, 47, 49, 53, 59, 61, 65, 67, 71, 73, 75, 79, 83, 88, 89, 92, 97, 101, 103, 107, 109, 113, 118, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 131
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control131 : Control 126 pool126 [24, 25, 48, 49, 54, 55, 85, 114, 115, 120] := by
  refine control_of_witness 126 pool126 [24, 25, 48, 49, 54, 55, 85, 114, 115, 120] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 33, 37, 41, 43, 47, 53, 59, 61, 63, 67, 71, 73, 75, 79, 83, 84, 89, 90, 94, 97, 101, 103, 107, 109, 113, 119, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 162
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control162 : Control 126 pool126 [48, 49, 54, 55, 85, 90, 91, 92, 114, 115, 116] := by
  refine control_of_witness 126 pool126 [48, 49, 54, 55, 85, 90, 91, 92, 114, 115, 116] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 34, 37, 41, 43, 47, 53, 59, 61, 63, 67, 71, 73, 77, 79, 83, 84, 89, 96, 97, 101, 103, 107, 109, 113, 120, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 15
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control15 : Control 126 pool126 [33, 54, 55, 84, 85, 93, 114] := by
  refine control_of_witness 126 pool126 [33, 54, 55, 84, 85, 93, 114] [2, 3, 5, 7, 11, 13, 17, 19, 23, 27, 29, 31, 32, 37, 41, 43, 47, 49, 53, 59, 61, 65, 67, 71, 73, 75, 79, 83, 89, 92, 97, 101, 103, 107, 109, 113, 118, 120, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 45
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control45 : Control 126 pool126 [24, 25, 48, 49, 90, 114, 115, 116] := by
  refine control_of_witness 126 pool126 [24, 25, 48, 49, 90, 114, 115, 116] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 33, 37, 41, 43, 47, 53, 56, 59, 61, 63, 67, 71, 73, 75, 79, 83, 85, 89, 94, 97, 101, 103, 107, 109, 113, 120, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 54
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control54 : Control 126 pool126 [33, 84, 85, 90, 91, 117, 118, 119] := by
  refine control_of_witness 126 pool126 [33, 84, 85, 90, 91, 117, 118, 119] [2, 3, 5, 7, 11, 13, 17, 19, 23, 26, 29, 31, 32, 37, 41, 43, 47, 49, 53, 56, 59, 61, 63, 67, 71, 73, 75, 79, 83, 89, 95, 97, 101, 103, 107, 109, 113, 116, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 68
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control68 : Control 126 pool126 [48, 49, 54, 55, 84, 90, 91, 92, 93] := by
  refine control_of_witness 126 pool126 [48, 49, 54, 55, 84, 90, 91, 92, 93] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 34, 37, 41, 43, 47, 53, 59, 61, 63, 67, 71, 73, 77, 79, 83, 88, 89, 97, 101, 103, 107, 109, 113, 116, 120, 123] ?_ ?_ ?_ <;> decide +kernel

def masks13 : List (List ℕ) := [[24, 25, 54, 55, 75, 91, 92, 93, 117, 118, 119, 120, 121], [33, 54, 55, 84, 93, 114, 119], [24, 25, 48, 49, 54, 55, 85, 114, 115, 120], [48, 49, 54, 55, 85, 90, 91, 92, 114, 115, 116], [33, 54, 55, 84, 85, 93, 114], [24, 25, 48, 49, 90, 114, 115, 116], [33, 84, 85, 90, 91, 117, 118, 119], [48, 49, 54, 55, 84, 90, 91, 92, 93]]

theorem controls13 : ∀ mask ∈ masks13, Control 126 pool126 mask := by
  intro mask h
  simp only [masks13, List.mem_cons, List.not_mem_nil, or_false] at h
  rcases h with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact control267
  · exact control24
  · exact control131
  · exact control162
  · exact control15
  · exact control45
  · exact control54
  · exact control68

end GarpFV.IMP002

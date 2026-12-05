import GarpFV.ControlData

namespace GarpFV.IMP002

-- Frozen control row 78
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control78 : Control 126 pool126 [48, 49, 54, 55, 85, 93, 114, 115, 116] := by
  refine control_of_witness 126 pool126 [48, 49, 54, 55, 85, 93, 114, 115, 116] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 34, 37, 41, 43, 47, 53, 59, 61, 63, 67, 71, 73, 77, 79, 83, 84, 89, 92, 97, 101, 103, 107, 109, 113, 120, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 99
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control99 : Control 126 pool126 [33, 85, 93, 114, 115, 116, 117, 118, 119] := by
  refine control_of_witness 126 pool126 [33, 85, 93, 114, 115, 116, 117, 118, 119] [2, 3, 5, 7, 11, 13, 17, 19, 23, 26, 29, 31, 32, 37, 41, 43, 47, 49, 53, 55, 59, 61, 63, 67, 71, 73, 75, 79, 83, 84, 89, 92, 97, 101, 103, 107, 109, 113, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 102
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control102 : Control 126 pool126 [24, 25, 48, 49, 54, 55, 85, 90, 120] := by
  refine control_of_witness 126 pool126 [24, 25, 48, 49, 54, 55, 85, 90, 120] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 33, 37, 41, 43, 47, 53, 59, 61, 63, 67, 71, 73, 75, 79, 83, 84, 89, 94, 97, 101, 103, 107, 109, 113, 115, 119, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 123
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control123 : Control 126 pool126 [33, 54, 55, 63, 85, 91, 92, 93, 118, 119] := by
  refine control_of_witness 126 pool126 [33, 54, 55, 63, 85, 91, 92, 93, 118, 119] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 37, 41, 43, 47, 49, 53, 59, 61, 62, 67, 71, 73, 76, 79, 83, 84, 89, 90, 97, 101, 103, 107, 109, 113, 117, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 140
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control140 : Control 126 pool126 [25, 54, 55, 90, 91, 92, 93, 114, 119, 120] := by
  refine control_of_witness 126 pool126 [25, 54, 55, 90, 91, 92, 93, 114, 119, 120] [2, 3, 5, 7, 11, 13, 17, 19, 23, 24, 29, 31, 33, 37, 41, 43, 47, 49, 53, 59, 61, 63, 67, 71, 73, 75, 79, 83, 85, 89, 97, 101, 103, 107, 109, 113, 118, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 41
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control41 : Control 126 pool126 [48, 49, 54, 55, 84, 114, 115, 116] := by
  refine control_of_witness 126 pool126 [48, 49, 54, 55, 84, 114, 115, 116] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 34, 37, 41, 43, 47, 53, 59, 61, 63, 67, 71, 73, 77, 79, 83, 88, 89, 93, 97, 101, 103, 107, 109, 113, 120, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 114
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control114 : Control 126 pool126 [24, 25, 54, 55, 75, 84, 85, 93, 121] := by
  refine control_of_witness 126 pool126 [24, 25, 54, 55, 75, 84, 85, 93, 121] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 33, 37, 41, 43, 47, 49, 53, 59, 61, 65, 67, 71, 73, 74, 79, 83, 89, 92, 97, 101, 103, 107, 109, 113, 117, 120, 125] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 13
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control13 : Control 126 pool126 [33, 54, 55, 84, 85, 90, 91] := by
  refine control_of_witness 126 pool126 [33, 54, 55, 84, 85, 90, 91] [2, 3, 5, 7, 11, 13, 17, 19, 23, 26, 29, 31, 32, 37, 41, 43, 47, 49, 53, 59, 61, 63, 67, 71, 73, 75, 79, 83, 89, 95, 97, 101, 103, 107, 109, 113, 116, 120, 123] ?_ ?_ ?_ <;> decide +kernel

def masks10 : List (List ℕ) := [[48, 49, 54, 55, 85, 93, 114, 115, 116], [33, 85, 93, 114, 115, 116, 117, 118, 119], [24, 25, 48, 49, 54, 55, 85, 90, 120], [33, 54, 55, 63, 85, 91, 92, 93, 118, 119], [25, 54, 55, 90, 91, 92, 93, 114, 119, 120], [48, 49, 54, 55, 84, 114, 115, 116], [24, 25, 54, 55, 75, 84, 85, 93, 121], [33, 54, 55, 84, 85, 90, 91]]

theorem controls10 : ∀ mask ∈ masks10, Control 126 pool126 mask := by
  intro mask h
  simp only [masks10, List.mem_cons, List.not_mem_nil, or_false] at h
  rcases h with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact control78
  · exact control99
  · exact control102
  · exact control123
  · exact control140
  · exact control41
  · exact control114
  · exact control13

end GarpFV.IMP002

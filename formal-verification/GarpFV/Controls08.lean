import GarpFV.ControlData

namespace GarpFV.IMP002

-- Frozen control row 5
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control5 : Control 126 pool126 [33, 48, 49, 54, 55, 84] := by
  refine control_of_witness 126 pool126 [33, 48, 49, 54, 55, 84] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 37, 41, 43, 47, 53, 59, 61, 63, 67, 71, 73, 77, 79, 83, 88, 89, 93, 97, 101, 103, 107, 109, 113, 116, 120, 122] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 80
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control80 : Control 126 pool126 [33, 54, 55, 75, 85, 93, 114, 115, 116] := by
  refine control_of_witness 126 pool126 [33, 54, 55, 75, 85, 93, 114, 115, 116] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 37, 41, 43, 47, 49, 53, 59, 61, 63, 67, 71, 73, 74, 79, 83, 84, 89, 92, 97, 101, 103, 107, 109, 113, 120, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 38
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control38 : Control 126 pool126 [24, 25, 48, 49, 84, 85, 90, 116] := by
  refine control_of_witness 126 pool126 [24, 25, 48, 49, 84, 85, 90, 116] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 33, 37, 41, 43, 47, 53, 56, 59, 61, 63, 67, 71, 73, 75, 79, 83, 89, 94, 97, 101, 103, 107, 109, 113, 115, 120, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 72
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control72 : Control 126 pool126 [54, 55, 63, 84, 85, 90, 91, 92, 93] := by
  refine control_of_witness 126 pool126 [54, 55, 63, 84, 85, 90, 91, 92, 93] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 36, 37, 41, 43, 47, 49, 53, 59, 61, 62, 67, 71, 73, 76, 79, 83, 89, 97, 101, 103, 107, 109, 113, 117, 120, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 108
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control108 : Control 126 pool126 [24, 25, 54, 55, 84, 90, 118, 119, 120] := by
  refine control_of_witness 126 pool126 [24, 25, 54, 55, 84, 90, 118, 119, 120] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 33, 37, 41, 43, 47, 49, 53, 59, 61, 65, 67, 71, 73, 75, 79, 83, 88, 89, 94, 97, 101, 103, 107, 109, 113, 117, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 109
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control109 : Control 126 pool126 [24, 25, 54, 55, 85, 90, 118, 119, 120] := by
  refine control_of_witness 126 pool126 [24, 25, 54, 55, 85, 90, 118, 119, 120] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 33, 37, 41, 43, 47, 49, 53, 59, 61, 65, 67, 71, 73, 75, 79, 83, 84, 89, 94, 97, 101, 103, 107, 109, 113, 117, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 141
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control141 : Control 126 pool126 [33, 90, 91, 92, 93, 116, 117, 118, 119, 120] := by
  refine control_of_witness 126 pool126 [33, 90, 91, 92, 93, 116, 117, 118, 119, 120] [2, 3, 5, 7, 11, 13, 17, 19, 23, 26, 29, 31, 32, 37, 41, 43, 47, 49, 53, 56, 59, 61, 63, 67, 71, 73, 75, 79, 83, 87, 89, 97, 101, 103, 107, 109, 113, 115, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 7
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control7 : Control 126 pool126 [48, 49, 54, 55, 84, 85] := by
  refine control_of_witness 126 pool126 [48, 49, 54, 55, 84, 85] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 36, 37, 41, 43, 47, 53, 59, 61, 63, 67, 71, 73, 77, 79, 83, 89, 93, 97, 101, 103, 107, 109, 113, 116, 120, 122] ?_ ?_ ?_ <;> decide +kernel

def masks8 : List (List ℕ) := [[33, 48, 49, 54, 55, 84], [33, 54, 55, 75, 85, 93, 114, 115, 116], [24, 25, 48, 49, 84, 85, 90, 116], [54, 55, 63, 84, 85, 90, 91, 92, 93], [24, 25, 54, 55, 84, 90, 118, 119, 120], [24, 25, 54, 55, 85, 90, 118, 119, 120], [33, 90, 91, 92, 93, 116, 117, 118, 119, 120], [48, 49, 54, 55, 84, 85]]

theorem controls8 : ∀ mask ∈ masks8, Control 126 pool126 mask := by
  intro mask h
  simp only [masks8, List.mem_cons, List.not_mem_nil, or_false] at h
  rcases h with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact control5
  · exact control80
  · exact control38
  · exact control72
  · exact control108
  · exact control109
  · exact control141
  · exact control7

end GarpFV.IMP002

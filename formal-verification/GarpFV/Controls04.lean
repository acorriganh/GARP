import GarpFV.ControlData

namespace GarpFV.IMP002

-- Frozen control row 47
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control47 : Control 126 pool126 [24, 25, 84, 85, 90, 114, 115, 116] := by
  refine control_of_witness 126 pool126 [24, 25, 84, 85, 90, 114, 115, 116] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 33, 37, 41, 43, 47, 49, 53, 56, 59, 61, 63, 67, 71, 73, 75, 79, 83, 89, 94, 97, 101, 103, 107, 109, 113, 120, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 81
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control81 : Control 126 pool126 [48, 49, 90, 91, 92, 93, 114, 115, 116] := by
  refine control_of_witness 126 pool126 [48, 49, 90, 91, 92, 93, 114, 115, 116] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 34, 37, 41, 43, 47, 53, 56, 59, 61, 63, 67, 71, 73, 77, 79, 83, 87, 89, 97, 101, 103, 107, 109, 113, 120, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 40
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control40 : Control 126 pool126 [24, 25, 33, 55, 75, 114, 115, 116] := by
  refine control_of_witness 126 pool126 [24, 25, 33, 55, 75, 114, 115, 116] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 37, 41, 43, 47, 49, 53, 54, 59, 61, 63, 67, 71, 73, 74, 79, 83, 85, 89, 93, 97, 101, 103, 107, 109, 113, 120, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 144
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control144 : Control 126 pool126 [24, 25, 54, 55, 75, 90, 91, 92, 93, 121] := by
  refine control_of_witness 126 pool126 [24, 25, 54, 55, 75, 90, 91, 92, 93, 121] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 33, 37, 41, 43, 47, 49, 53, 59, 61, 63, 67, 71, 73, 74, 79, 83, 85, 89, 97, 101, 103, 107, 109, 113, 116, 120, 125] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 69
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control69 : Control 126 pool126 [33, 54, 55, 63, 84, 90, 91, 92, 93] := by
  refine control_of_witness 126 pool126 [33, 54, 55, 63, 84, 90, 91, 92, 93] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 37, 41, 43, 47, 49, 53, 59, 61, 62, 67, 71, 73, 76, 79, 83, 88, 89, 97, 101, 103, 107, 109, 113, 117, 120, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 20
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control20 : Control 126 pool126 [33, 75, 84, 85, 114, 115, 116] := by
  refine control_of_witness 126 pool126 [33, 75, 84, 85, 114, 115, 116] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 37, 41, 43, 47, 49, 53, 56, 59, 61, 63, 67, 71, 73, 74, 79, 83, 89, 93, 97, 101, 103, 107, 109, 113, 120, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 30
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control30 : Control 126 pool126 [48, 49, 84, 85, 118, 119, 120] := by
  refine control_of_witness 126 pool126 [48, 49, 84, 85, 118, 119, 120] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 36, 37, 41, 43, 47, 53, 56, 59, 61, 64, 67, 71, 73, 77, 79, 83, 89, 93, 97, 101, 103, 107, 109, 113, 117, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 6
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control6 : Control 126 pool126 [33, 48, 49, 54, 55, 85] := by
  refine control_of_witness 126 pool126 [33, 48, 49, 54, 55, 85] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 37, 41, 43, 47, 53, 59, 61, 63, 67, 71, 73, 77, 79, 83, 84, 89, 93, 97, 101, 103, 107, 109, 113, 116, 120, 122] ?_ ?_ ?_ <;> decide +kernel

def masks4 : List (List ℕ) := [[24, 25, 84, 85, 90, 114, 115, 116], [48, 49, 90, 91, 92, 93, 114, 115, 116], [24, 25, 33, 55, 75, 114, 115, 116], [24, 25, 54, 55, 75, 90, 91, 92, 93, 121], [33, 54, 55, 63, 84, 90, 91, 92, 93], [33, 75, 84, 85, 114, 115, 116], [48, 49, 84, 85, 118, 119, 120], [33, 48, 49, 54, 55, 85]]

theorem controls4 : ∀ mask ∈ masks4, Control 126 pool126 mask := by
  intro mask h
  simp only [masks4, List.mem_cons, List.not_mem_nil, or_false] at h
  rcases h with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact control47
  · exact control81
  · exact control40
  · exact control144
  · exact control69
  · exact control20
  · exact control30
  · exact control6

end GarpFV.IMP002

import GarpFV.ControlData

namespace GarpFV.IMP002

-- Frozen control row 152
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control152 : Control 126 pool126 [24, 25, 33, 75, 85, 117, 118, 119, 120, 121] := by
  refine control_of_witness 126 pool126 [24, 25, 33, 75, 85, 117, 118, 119, 120, 121] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 37, 41, 43, 47, 49, 53, 55, 59, 61, 63, 67, 71, 73, 74, 79, 83, 84, 89, 93, 97, 101, 103, 107, 109, 113, 116, 125] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 110
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control110 : Control 126 pool126 [33, 54, 55, 84, 116, 117, 118, 119, 120] := by
  refine control_of_witness 126 pool126 [33, 54, 55, 84, 116, 117, 118, 119, 120] [2, 3, 5, 7, 11, 13, 17, 19, 23, 26, 29, 31, 32, 37, 41, 43, 47, 49, 53, 59, 61, 63, 67, 71, 73, 75, 79, 83, 88, 89, 93, 97, 101, 103, 107, 109, 113, 115, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 8
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control8 : Control 126 pool126 [25, 33, 84, 85, 114, 115] := by
  refine control_of_witness 126 pool126 [25, 33, 84, 85, 114, 115] [2, 3, 5, 7, 11, 13, 17, 19, 23, 24, 29, 31, 32, 37, 41, 43, 47, 50, 53, 55, 59, 61, 63, 67, 71, 73, 76, 79, 83, 89, 93, 97, 101, 103, 107, 109, 113, 119, 122] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 107
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control107 : Control 126 pool126 [25, 48, 49, 54, 55, 90, 118, 119, 120] := by
  refine control_of_witness 126 pool126 [25, 48, 49, 54, 55, 90, 118, 119, 120] [2, 3, 5, 7, 11, 13, 17, 19, 23, 24, 29, 31, 33, 37, 41, 43, 47, 53, 59, 61, 64, 67, 71, 73, 75, 79, 83, 85, 89, 94, 97, 101, 103, 107, 109, 113, 117, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 146
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control146 : Control 126 pool126 [24, 25, 48, 49, 75, 93, 114, 115, 116, 121] := by
  refine control_of_witness 126 pool126 [24, 25, 48, 49, 75, 93, 114, 115, 116, 121] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 33, 37, 41, 43, 47, 53, 56, 59, 61, 63, 67, 71, 73, 74, 79, 83, 85, 89, 92, 97, 101, 103, 107, 109, 113, 120, 125] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 148
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control148 : Control 126 pool126 [24, 25, 48, 49, 75, 84, 85, 93, 120, 121] := by
  refine control_of_witness 126 pool126 [24, 25, 48, 49, 75, 84, 85, 93, 120, 121] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 33, 37, 41, 43, 47, 53, 56, 59, 61, 63, 67, 71, 73, 74, 79, 83, 89, 92, 97, 101, 103, 107, 109, 113, 115, 119, 125] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 42
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control42 : Control 126 pool126 [24, 25, 33, 75, 84, 114, 115, 116] := by
  refine control_of_witness 126 pool126 [24, 25, 33, 75, 84, 114, 115, 116] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 37, 41, 43, 47, 49, 53, 55, 59, 61, 63, 67, 71, 73, 74, 79, 83, 88, 89, 93, 97, 101, 103, 107, 109, 113, 120, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 43
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control43 : Control 126 pool126 [33, 54, 55, 75, 84, 114, 115, 116] := by
  refine control_of_witness 126 pool126 [33, 54, 55, 75, 84, 114, 115, 116] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 37, 41, 43, 47, 49, 53, 59, 61, 63, 67, 71, 73, 74, 79, 83, 88, 89, 93, 97, 101, 103, 107, 109, 113, 120, 124] ?_ ?_ ?_ <;> decide +kernel

def masks6 : List (List ℕ) := [[24, 25, 33, 75, 85, 117, 118, 119, 120, 121], [33, 54, 55, 84, 116, 117, 118, 119, 120], [25, 33, 84, 85, 114, 115], [25, 48, 49, 54, 55, 90, 118, 119, 120], [24, 25, 48, 49, 75, 93, 114, 115, 116, 121], [24, 25, 48, 49, 75, 84, 85, 93, 120, 121], [24, 25, 33, 75, 84, 114, 115, 116], [33, 54, 55, 75, 84, 114, 115, 116]]

theorem controls6 : ∀ mask ∈ masks6, Control 126 pool126 mask := by
  intro mask h
  simp only [masks6, List.mem_cons, List.not_mem_nil, or_false] at h
  rcases h with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact control152
  · exact control110
  · exact control8
  · exact control107
  · exact control146
  · exact control148
  · exact control42
  · exact control43

end GarpFV.IMP002

import GarpFV.ControlData

namespace GarpFV.IMP002

-- Frozen control row 46
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control46 : Control 126 pool126 [24, 25, 54, 55, 90, 114, 115, 116] := by
  refine control_of_witness 126 pool126 [24, 25, 54, 55, 90, 114, 115, 116] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 33, 37, 41, 43, 47, 49, 53, 59, 61, 63, 67, 71, 73, 75, 79, 83, 85, 89, 94, 97, 101, 103, 107, 109, 113, 120, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 63
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control63 : Control 126 pool126 [33, 48, 49, 117, 118, 119, 120, 121] := by
  refine control_of_witness 126 pool126 [33, 48, 49, 117, 118, 119, 120, 121] [2, 3, 5, 7, 11, 13, 17, 19, 23, 26, 29, 31, 32, 37, 41, 43, 47, 53, 56, 59, 61, 63, 67, 71, 73, 77, 79, 83, 85, 89, 93, 97, 101, 103, 107, 109, 113, 116, 125] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 14
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control14 : Control 126 pool126 [33, 48, 49, 90, 91, 92, 93] := by
  refine control_of_witness 126 pool126 [33, 48, 49, 90, 91, 92, 93] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 37, 41, 43, 47, 53, 56, 59, 61, 63, 67, 71, 73, 77, 79, 83, 86, 89, 97, 101, 103, 107, 109, 113, 116, 120, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 56
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control56 : Control 126 pool126 [24, 25, 84, 85, 90, 118, 119, 120] := by
  refine control_of_witness 126 pool126 [24, 25, 84, 85, 90, 118, 119, 120] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 33, 37, 41, 43, 47, 49, 53, 56, 59, 61, 65, 67, 71, 73, 75, 79, 83, 89, 94, 97, 101, 103, 107, 109, 113, 117, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 22
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control22 : Control 126 pool126 [48, 49, 54, 55, 84, 117, 118] := by
  refine control_of_witness 126 pool126 [48, 49, 54, 55, 84, 117, 118] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 36, 37, 41, 43, 47, 53, 59, 61, 63, 67, 71, 73, 77, 79, 83, 88, 89, 93, 97, 101, 103, 107, 109, 113, 116, 122] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 97
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control97 : Control 126 pool126 [54, 55, 93, 114, 115, 116, 117, 118, 119] := by
  refine control_of_witness 126 pool126 [54, 55, 93, 114, 115, 116, 117, 118, 119] [2, 3, 5, 7, 11, 13, 17, 19, 23, 26, 29, 31, 32, 36, 37, 41, 43, 47, 49, 53, 59, 61, 63, 67, 71, 73, 75, 79, 83, 85, 89, 92, 97, 101, 103, 107, 109, 113, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 105
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control105 : Control 126 pool126 [24, 25, 48, 49, 92, 93, 114, 119, 120] := by
  refine control_of_witness 126 pool126 [24, 25, 48, 49, 92, 93, 114, 119, 120] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 33, 37, 41, 43, 47, 53, 56, 59, 61, 63, 67, 71, 73, 75, 79, 83, 85, 89, 91, 97, 101, 103, 107, 109, 113, 118, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 154
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control154 : Control 126 pool126 [25, 33, 114, 115, 116, 117, 118, 119, 120, 121] := by
  refine control_of_witness 126 pool126 [25, 33, 114, 115, 116, 117, 118, 119, 120, 121] [2, 3, 5, 7, 11, 13, 17, 19, 23, 24, 29, 31, 32, 37, 41, 43, 47, 49, 53, 55, 59, 61, 63, 67, 71, 73, 76, 79, 83, 86, 89, 93, 97, 101, 103, 107, 109, 113, 125] ?_ ?_ ?_ <;> decide +kernel

def masks2 : List (List ℕ) := [[24, 25, 54, 55, 90, 114, 115, 116], [33, 48, 49, 117, 118, 119, 120, 121], [33, 48, 49, 90, 91, 92, 93], [24, 25, 84, 85, 90, 118, 119, 120], [48, 49, 54, 55, 84, 117, 118], [54, 55, 93, 114, 115, 116, 117, 118, 119], [24, 25, 48, 49, 92, 93, 114, 119, 120], [25, 33, 114, 115, 116, 117, 118, 119, 120, 121]]

theorem controls2 : ∀ mask ∈ masks2, Control 126 pool126 mask := by
  intro mask h
  simp only [masks2, List.mem_cons, List.not_mem_nil, or_false] at h
  rcases h with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact control46
  · exact control63
  · exact control14
  · exact control56
  · exact control22
  · exact control97
  · exact control105
  · exact control154

end GarpFV.IMP002

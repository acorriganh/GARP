import GarpFV.ControlData

namespace GarpFV.IMP002

-- Frozen control row 27
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control27 : Control 126 pool126 [49, 54, 55, 84, 93, 118, 119] := by
  refine control_of_witness 126 pool126 [49, 54, 55, 84, 93, 118, 119] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 34, 37, 41, 43, 47, 48, 53, 59, 61, 64, 67, 71, 73, 77, 79, 83, 88, 89, 92, 97, 101, 103, 107, 109, 113, 117, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 12
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control12 : Control 126 pool126 [24, 25, 54, 55, 84, 85, 90] := by
  refine control_of_witness 126 pool126 [24, 25, 54, 55, 84, 85, 90] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 33, 37, 41, 43, 47, 49, 53, 59, 61, 65, 67, 71, 73, 75, 79, 83, 89, 94, 97, 101, 103, 107, 109, 113, 117, 120, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 57
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control57 : Control 126 pool126 [49, 90, 91, 92, 93, 118, 119, 120] := by
  refine control_of_witness 126 pool126 [49, 90, 91, 92, 93, 118, 119, 120] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 34, 37, 41, 43, 47, 48, 53, 56, 59, 61, 64, 67, 71, 73, 77, 79, 83, 87, 89, 97, 101, 103, 107, 109, 113, 117, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 36
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control36 : Control 126 pool126 [25, 33, 90, 91, 92, 93, 114, 115] := by
  refine control_of_witness 126 pool126 [25, 33, 90, 91, 92, 93, 114, 115] [2, 3, 5, 7, 11, 13, 17, 19, 23, 24, 29, 31, 32, 37, 41, 43, 47, 50, 53, 55, 59, 61, 63, 67, 71, 73, 76, 79, 83, 86, 89, 97, 101, 103, 107, 109, 113, 119, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 19
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control19 : Control 126 pool126 [48, 49, 84, 85, 114, 115, 116] := by
  refine control_of_witness 126 pool126 [48, 49, 84, 85, 114, 115, 116] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 32, 34, 37, 41, 43, 47, 53, 56, 59, 61, 63, 67, 71, 73, 77, 79, 83, 89, 93, 97, 101, 103, 107, 109, 113, 120, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 9
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control9 : Control 126 pool126 [33, 54, 55, 84, 85, 116] := by
  refine control_of_witness 126 pool126 [33, 54, 55, 84, 85, 116] [2, 3, 5, 7, 11, 13, 17, 19, 23, 26, 29, 31, 32, 37, 41, 43, 47, 49, 53, 59, 61, 63, 67, 71, 73, 75, 79, 83, 89, 93, 97, 101, 103, 107, 109, 113, 115, 120, 124] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 28
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control28 : Control 126 pool126 [49, 54, 55, 85, 93, 118, 119] := by
  refine control_of_witness 126 pool126 [49, 54, 55, 85, 93, 118, 119] [2, 3, 5, 7, 11, 13, 17, 19, 23, 25, 29, 31, 34, 37, 41, 43, 47, 48, 53, 59, 61, 64, 67, 71, 73, 77, 79, 83, 84, 89, 92, 97, 101, 103, 107, 109, 113, 117, 123] ?_ ?_ ?_ <;> decide +kernel

-- Frozen control row 18
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control18 : Control 126 pool126 [24, 25, 33, 75, 84, 85, 116] := by
  refine control_of_witness 126 pool126 [24, 25, 33, 75, 84, 85, 116] [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 32, 37, 41, 43, 47, 49, 53, 56, 59, 61, 63, 67, 71, 73, 74, 79, 83, 89, 93, 97, 101, 103, 107, 109, 113, 115, 120, 124] ?_ ?_ ?_ <;> decide +kernel

def masks1 : List (List ℕ) := [[49, 54, 55, 84, 93, 118, 119], [24, 25, 54, 55, 84, 85, 90], [49, 90, 91, 92, 93, 118, 119, 120], [25, 33, 90, 91, 92, 93, 114, 115], [48, 49, 84, 85, 114, 115, 116], [33, 54, 55, 84, 85, 116], [49, 54, 55, 85, 93, 118, 119], [24, 25, 33, 75, 84, 85, 116]]

theorem controls1 : ∀ mask ∈ masks1, Control 126 pool126 mask := by
  intro mask h
  simp only [masks1, List.mem_cons, List.not_mem_nil, or_false] at h
  rcases h with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact control27
  · exact control12
  · exact control57
  · exact control36
  · exact control19
  · exact control9
  · exact control28
  · exact control18

end GarpFV.IMP002

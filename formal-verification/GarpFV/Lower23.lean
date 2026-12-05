import GarpFV.Trace

namespace GarpFV.IMP002

-- pilot-023-g-lower, decompressed trace SHA-256: fa0c783438c5fa0ad38f8b012d25d5672f19f3eb79bcc931af9719265274c57f
private def g23Pinned : List ℕ := []
private def g23Starts : List ℕ := (List.range (23 - 2 + 1)).filter (fun x => decide (2 ≤ x))

set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private def g23Chunk0 : Trace :=
  .branch 3
    (.branch 4
      (.branch 5
        (.branch 6
          (.collision 2 6 3 4)
          (.branch 7
            (.branch 8
              (.collision 2 8 4 4)
              (.branch 9
                (.branch 14
                  (.collision 2 14 4 7)
                  (.branch 15
                    (.collision 3 15 5 9)
                    (.missed 14)))
                (.missed 8)))
            (.missed 6)))
        (.branch 6
          (.collision 2 6 3 4)
          (.missed 5)))
      (.branch 5
        (.branch 6
          (.branch 9
            (.collision 2 9 3 6)
            (.branch 10
              (.collision 3 10 5 6)
              (.missed 9)))
          (.branch 7
            (.branch 8
              (.branch 11
                (.branch 12
                  (.collision 2 12 3 8)
                  (.branch 13
                    (.branch 19
                      (.branch 20
                        (.collision 2 20 5 8)
                        (.branch 21
                          (.branch 14
                            (.collision 3 14 2 21)
                            (.branch 15
                              (.collision 7 15 5 21)
                              (.missed 14)))
                          (.missed 20)))
                      (.branch 20
                        (.collision 2 20 5 8)
                        (.missed 19)))
                    (.missed 12)))
                (.branch 12
                  (.collision 2 12 3 8)
                  (.missed 11)))
              (.branch 9
                (.branch 14
                  (.branch 10
                    (.collision 7 10 5 14)
                    (.branch 11
                      (.branch 21
                        (.collision 2 21 3 14)
                        (.branch 22
                          (.collision 7 22 11 14)
                          (.missed 21)))
                      (.missed 10)))
                  (.branch 15
                    (.collision 3 15 5 9)
                    (.missed 14)))
                (.missed 8)))
            (.missed 6)))
        (.missed 4)))
    (.branch 4
      (.branch 7
        (.branch 8
          (.collision 2 8 4 4)
          (.branch 9
            (.branch 5
              (.branch 10
                (.collision 2 10 4 5)
                (.branch 11
                  (.branch 13
                    (.branch 14
                      (.collision 2 14 4 7)
                      (.branch 15
                        (.branch 21
                          (.collision 5 21 7 15)
                          (.branch 22
                            (.collision 2 22 4 11)
                            (.missed 21)))
                        (.missed 14)))
                    (.branch 14
                      (.collision 2 14 4 7)
                      (.missed 13)))
                  (.missed 10)))
              (.branch 6
                (.collision 6 6 4 9)
                (.missed 5)))
            (.missed 8)))
        (.branch 8
          (.collision 2 8 4 4)
          (.missed 7)))
      (.missed 3))

set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem g23Chunk0Checked :
    checkTrace 2 g23Starts [2] [] g23Chunk0 = true :=
  by decide +kernel

set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private def g23Chunk1 : Trace :=
  .branch 3
    (.branch 4
      (.branch 5
        (.branch 6
          (.branch 8
            (.collision 3 8 4 6)
            (.branch 9
              (.collision 4 9 6 6)
              (.missed 8)))
          (.branch 7
            (.branch 8
              (.branch 9
                (.branch 14
                  (.collision 4 14 7 8)
                  (.branch 15
                    (.collision 3 15 5 9)
                    (.missed 14)))
                (.branch 10
                  (.collision 4 10 5 8)
                  (.missed 9)))
              (.branch 9
                (.branch 11
                  (.branch 12
                    (.collision 3 12 4 9)
                    (.branch 13
                      (.branch 14
                        (.branch 21
                          (.collision 3 21 7 9)
                          (.branch 22
                            (.collision 7 22 11 14)
                            (.missed 21)))
                        (.branch 15
                          (.collision 3 15 5 9)
                          (.missed 14)))
                      (.missed 12)))
                  (.branch 12
                    (.collision 3 12 4 9)
                    (.missed 11)))
                (.missed 8)))
            (.missed 6)))
        (.branch 6
          (.branch 8
            (.collision 3 8 4 6)
            (.branch 9
              (.collision 4 9 6 6)
              (.missed 8)))
          (.missed 5)))
      (.branch 5
        (.branch 6
          (.branch 9
            (.branch 10
              (.collision 3 10 5 6)
              (.branch 11
                (.branch 12
                  (.collision 3 12 6 6)
                  (.branch 13
                    (.branch 14
                      (.branch 21
                        (.collision 6 21 9 14)
                        (.branch 22
                          (.collision 3 22 6 11)
                          (.missed 21)))
                      (.branch 15
                        (.collision 3 15 5 9)
                        (.missed 14)))
                    (.missed 12)))
                (.missed 10)))
            (.branch 10
              (.collision 3 10 5 6)
              (.missed 9)))
          (.branch 7
            (.branch 8
              (.branch 9
                (.branch 14
                  (.branch 15
                    (.collision 3 15 5 9)
                    (.branch 16
                      (.collision 7 16 8 14)
                      (.missed 15)))
                  (.branch 15
                    (.collision 3 15 5 9)
                    (.missed 14)))
                (.branch 10
                  (.branch 13
                    (.branch 14
                      (.collision 5 14 7 10)
                      (.branch 15
                        (.branch 20
                          (.collision 5 20 10 10)
                          (.branch 21
                            (.collision 5 21 7 15)
                            (.missed 20)))
                        (.missed 14)))
                    (.branch 14
                      (.collision 5 14 7 10)
                      (.missed 13)))
                  (.missed 9)))
              (.branch 9
                (.branch 14
                  (.branch 10
                    (.collision 7 10 5 14)
                    (.branch 11
                      (.branch 21
                        (.collision 3 21 7 9)
                        (.branch 22
                          (.collision 7 22 11 14)
                          (.missed 21)))
                      (.missed 10)))
                  (.branch 15
                    (.collision 3 15 5 9)
                    (.missed 14)))
                (.missed 8)))
            (.missed 6)))
        (.missed 4)))
    (.missed 2)

set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem g23Chunk1Checked :
    checkTrace 2 g23Starts [] [2] g23Chunk1 = true :=
  by decide +kernel

set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private def g23Chunk2 : Trace :=
  .branch 2 g23Chunk0 g23Chunk1

set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem g23Chunk2Checked :
    checkTrace 2 g23Starts [] [] g23Chunk2 = true :=
  checkTrace_branch_accepted _ _ _ _ _ _ _ g23Chunk0Checked g23Chunk1Checked

set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
theorem g23_infeasible : ¬ feasible 23 2 ∅ := by
  rintro ⟨_, s, hs⟩
  have required : g23Pinned.toFinset = ∅ := by decide +kernel
  have starts : g23Starts.toFinset = interiorStarts 23 2 := by decide +kernel
  refine checkTrace_sound 2 g23Starts s ?_ hs.2.2.2.1 g23Chunk2 g23Pinned [] ?_ ?_ ?_
  · intro x hx
    apply hs.2.2.2.2 x
    rw [← starts]
    exact List.mem_toFinset.mpr hx
  · intro x hx
    apply hs.2.2.1
    rw [← required]
    exact List.mem_toFinset.mpr hx
  · simp
  · exact g23Chunk2Checked

end GarpFV.IMP002

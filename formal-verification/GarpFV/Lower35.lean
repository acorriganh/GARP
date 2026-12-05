import GarpFV.Trace

namespace GarpFV.IMP002

-- pilot-035-h-lower, decompressed trace SHA-256: 4ea4cfcd19fd929867b5a5493d9d3c5e18a96bfcb6a9a7734b5dc6f21d713605
private def h35Pinned : List ℕ := [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31]
private def h35Starts : List ℕ := (List.range (35 - 3 + 1)).filter (fun x => decide (2 ≤ x))

set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private def h35Chunk0 : Trace :=
  .branch 8
    (.branch 20
      (.collision 2 20 5 8)
      (.branch 21
        (.branch 14
          (.collision 3 14 2 21)
          (.branch 15
            (.collision 7 15 5 21)
            (.branch 16
              (.branch 32
                (.collision 2 32 8 8)
                (.branch 33
                  (.collision 7 33 11 21)
                  (.branch 34
                    (.collision 8 34 16 17)
                    (.missed 32))))
              (.missed 14))))
        (.branch 22
          (.branch 32
            (.collision 2 32 8 8)
            (.branch 33
              (.collision 2 33 3 22)
              (.branch 34
                (.collision 11 34 17 22)
                (.missed 32))))
          (.missed 20))))
    (.branch 9
      (.branch 14
        (.branch 26
          (.collision 7 26 13 14)
          (.branch 27
            (.collision 3 27 9 9)
            (.branch 28
              (.collision 7 28 14 14)
              (.missed 26))))
        (.branch 15
          (.collision 3 15 5 9)
          (.branch 16
            (.branch 20
              (.branch 24
                (.collision 2 24 3 16)
                (.branch 25
                  (.collision 16 25 20 20)
                  (.branch 26
                    (.branch 32
                      (.collision 13 32 16 26)
                      (.branch 33
                        (.collision 3 33 9 11)
                        (.branch 34
                          (.collision 13 34 17 26)
                          (.missed 32))))
                    (.missed 24))))
              (.branch 21
                (.collision 3 21 7 9)
                (.branch 22
                  (.branch 32
                    (.collision 11 32 16 22)
                    (.branch 33
                      (.collision 2 33 3 22)
                      (.branch 34
                        (.collision 11 34 17 22)
                        (.missed 32))))
                  (.missed 20))))
            (.missed 14))))
      (.branch 10
        (.branch 14
          (.collision 5 14 7 10)
          (.branch 15
            (.collision 2 15 3 10)
            (.branch 16
              (.branch 24
                (.collision 2 24 3 16)
                (.branch 25
                  (.collision 2 25 5 10)
                  (.branch 26
                    (.collision 5 26 10 13)
                    (.missed 24))))
              (.missed 14))))
        (.missed 8)))

set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem h35Chunk0Checked :
    checkTrace 3 h35Starts [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31] [] h35Chunk0 = true :=
  by decide +kernel

set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
theorem h35_infeasible : ¬ feasible 35 3 (primes 35) := by
  rintro ⟨_, s, hs⟩
  have required : h35Pinned.toFinset = (primes 35) := by decide +kernel
  have starts : h35Starts.toFinset = interiorStarts 35 3 := by decide +kernel
  refine checkTrace_sound 3 h35Starts s ?_ hs.2.2.2.1 h35Chunk0 h35Pinned [] ?_ ?_ ?_
  · intro x hx
    apply hs.2.2.2.2 x
    rw [← starts]
    exact List.mem_toFinset.mpr hx
  · intro x hx
    apply hs.2.2.1
    rw [← required]
    exact List.mem_toFinset.mpr hx
  · simp
  · exact h35Chunk0Checked

end GarpFV.IMP002

import GarpFV

theorem qualification_valid (n : Nat) : n + 0 = n := by simp

example : GarpFV.checkWitness 4 2 ∅ (GarpFV.interiorStarts 4 2) {2, 4} = true := by
  decide +kernel

example : GarpFV.checkExhaustion 1 1 {2} ∅ (GarpFV.domain 1).powerset = true := by
  decide +kernel

example : GarpFV.checkExhaustion 1 1 {2} ∅ ∅ = false := by
  decide +kernel

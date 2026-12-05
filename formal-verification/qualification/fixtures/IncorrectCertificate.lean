import GarpFV

-- 1*4 and 2*2 collide. This attempt must fail.
example : GarpFV.checkWitness 4 2 ∅ (GarpFV.interiorStarts 4 2) {1, 2, 4} = true := by
  decide +kernel

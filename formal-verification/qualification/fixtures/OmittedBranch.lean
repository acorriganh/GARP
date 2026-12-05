import GarpFV

-- The certificate omits a subset and there is a feasible singleton.
example : GarpFV.checkExhaustion 1 1 ∅ ∅ {∅} = true := by
  decide +kernel

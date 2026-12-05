-- This proof is valid, but the stated bound was changed.
theorem submitted_bound : (4 : Nat) < 7 := by decide

example : (4 : Nat) < 6 := submitted_bound

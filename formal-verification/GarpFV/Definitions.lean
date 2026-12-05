import Mathlib.Data.Finset.Prod
import Mathlib.Data.Finset.Powerset
import Mathlib.Data.Nat.Prime.Defs
import Mathlib.Data.Nat.Sqrt
import Mathlib.Data.Nat.Choose.Basic

namespace GarpFV

def domain (n : ℕ) : Finset ℕ := (Finset.range (n + 1)).erase 0

def primes (n : ℕ) : Finset ℕ := (domain n).filter Nat.Prime

def orderedPairs (s : Finset ℕ) : Finset (ℕ × ℕ) :=
  (s ×ˢ s).filter fun p => p.1 ≤ p.2

def pairProduct (p : ℕ × ℕ) : ℕ := p.1 * p.2

/-- Distinct products for unordered pairs, with repetitions on the diagonal. -/
def Sidon (s : Finset ℕ) : Prop :=
  ((orderedPairs s).image pairProduct).card = (orderedPairs s).card

instance (s : Finset ℕ) : Decidable (Sidon s) := inferInstanceAs (Decidable (_ = _))

def interiorStarts (n d : ℕ) : Finset ℕ :=
  (Finset.range (n - d + 1)).filter fun start => 2 ≤ start

def hits (s : Finset ℕ) (d start : ℕ) : Prop :=
  ∃ x ∈ s, start ≤ x ∧ x < start + d

instance (s : Finset ℕ) (d start : ℕ) : Decidable (hits s d start) :=
  inferInstanceAs (Decidable (∃ x ∈ s, start ≤ x ∧ x < start + d))

def admissible (n d : ℕ) (pins starts s : Finset ℕ) : Prop :=
  s.Nonempty ∧ s ⊆ domain n ∧ pins ⊆ s ∧ Sidon s ∧ ∀ start ∈ starts, hits s d start

instance (n d : ℕ) (pins starts s : Finset ℕ) :
    Decidable (admissible n d pins starts s) :=
  inferInstanceAs (Decidable
    (s.Nonempty ∧ s ⊆ domain n ∧ pins ⊆ s ∧ Sidon s ∧ ∀ start ∈ starts, hits s d start))

/-- The window parametrisation is used for strictly positive gap bounds. -/
def feasible (n d : ℕ) (pins : Finset ℕ) : Prop :=
  0 < d ∧ ∃ s, admissible n d pins (interiorStarts n d) s

def omitted (n : ℕ) (s : Finset ℕ) : Finset ℕ := (primes n).filter fun p => p ∉ s

def Semiprime (m : ℕ) : Prop := ∃ p q : ℕ, p.Prime ∧ q.Prime ∧ m = p * q

def primeSupport (n m : ℕ) : Finset ℕ := (primes n).filter fun p => p ∣ m

def MatchingStatement : Prop :=
  ∀ (n : ℕ) (C : Finset ℕ),
    C ⊆ domain n → (∀ c ∈ C, Semiprime c) →
      (Sidon (primes n ∪ C) ↔
        ∀ x ∈ C, ∀ y ∈ C, x ≠ y → Disjoint (primeSupport n x) (primeSupport n y))

def SharpBoundStatement : Prop :=
  (∀ (n : ℕ) (s : Finset ℕ), s ⊆ domain n → primes n ⊆ s → Sidon s →
    ∀ C ⊆ s, (∀ c ∈ C, Semiprime c) → C.card ≤ (primes n.sqrt).card) ∧
  ∀ n : ℕ, ∃ s C : Finset ℕ, s ⊆ domain n ∧ primes n ⊆ s ∧ Sidon s ∧
    C ⊆ s ∧ (∀ c ∈ C, Semiprime c) ∧ C.card = (primes n.sqrt).card

def PartialBoundStatement : Prop :=
  ∀ (n : ℕ) (s C : Finset ℕ), s ⊆ domain n → C ⊆ s → Sidon s →
    (∀ c ∈ C, Semiprime c) →
    let D := omitted n s
    let t := D.card
    C.card ≤ (primes n.sqrt).card - (D ∩ primes n.sqrt).card + t + (t + 1).choose 2

def claimedThresholdDecisions : Prop :=
  feasible 82 3 ∅ ∧ ¬ feasible 83 3 ∅ ∧
  feasible 34 3 (primes 34) ∧ ¬ feasible 35 3 (primes 35) ∧
  feasible 125 4 (primes 125) ∧ ¬ feasible 126 4 (primes 126) ∧
  feasible 178 5 (primes 178) ∧ ¬ feasible 179 5 (primes 179)

def tenStarts : Finset ℕ := {25, 32, 55, 62, 74, 85, 93, 115, 121, 122}

def claimedGlobalMinimum : Prop :=
  tenStarts ⊆ interiorStarts 126 4 ∧ tenStarts.card = 10 ∧
    (¬ ∃ s, admissible 126 4 (primes 126) tenStarts s) ∧
    ∀ W ⊆ interiorStarts 126 4, W.card < 10 → ∃ s, admissible 126 4 (primes 126) W s

end GarpFV

import GarpFV.Ranges
import Mathlib.Data.Finset.Max

namespace GarpFV

def boundaryPoints (n : ℕ) (s : Finset ℕ) : Finset ℕ := insert 1 (insert n s)

/-- Every successive pair, including the two endpoints, has distance at most d.
Repeated endpoints contribute zero and need no separate clause. -/
def EndpointGapLe (n : ℕ) (s : Finset ℕ) (d : ℕ) : Prop :=
  ∀ a ∈ boundaryPoints n s, ∀ b ∈ boundaryPoints n s,
    a < b → (∀ x ∈ s, x ≤ a ∨ b ≤ x) → b - a ≤ d

theorem endpointGap_iff_windows {n d : ℕ} {s : Finset ℕ}
    (npos : 1 ≤ n) (hdom : s ⊆ domain n) :
    EndpointGapLe n s d ↔ ∀ start ∈ interiorStarts n d, hits s d start := by
  constructor
  · intro hGap start hstart
    classical
    by_contra noHit
    have hs := mem_interiorStarts.mp hstart
    let left := (boundaryPoints n s).filter fun a => a < start
    let right := (boundaryPoints n s).filter fun b => start + d ≤ b
    have neLeft : left.Nonempty := ⟨1, Finset.mem_filter.mpr ⟨by simp [boundaryPoints], by omega⟩⟩
    have neRight : right.Nonempty := ⟨n, Finset.mem_filter.mpr ⟨by simp [boundaryPoints], hs.2⟩⟩
    let a := left.max' neLeft
    let b := right.min' neRight
    have ha := Finset.mem_filter.mp (Finset.max'_mem left neLeft)
    have hb := Finset.mem_filter.mp (Finset.min'_mem right neRight)
    have adj (x : ℕ) (hx : x ∈ s) : x ≤ a ∨ b ≤ x := by
      have inside : x ∈ boundaryPoints n s := by simp [boundaryPoints, hx]
      by_cases hl : x < start
      · exact Or.inl (Finset.le_max' left x (Finset.mem_filter.mpr ⟨inside, hl⟩))
      · have hr : start + d ≤ x := by
          by_contra hn
          exact noHit ⟨x, hx, by omega, by omega⟩
        exact Or.inr (Finset.min'_le right x (Finset.mem_filter.mpr ⟨inside, hr⟩))
    have impossible := hGap a ha.1 b hb.1 (by omega) adj
    omega
  · intro hWindows a ha b hb hab adj
    by_contra hd
    have ha' : 1 ≤ a := by
      simp only [boundaryPoints, Finset.mem_insert] at ha
      rcases ha with rfl | rfl | inS
      · omega
      · exact npos
      · exact (mem_domain.mp (hdom inS)).1
    have hb' : b ≤ n := by
      simp only [boundaryPoints, Finset.mem_insert] at hb
      rcases hb with rfl | rfl | inS
      · exact npos
      · omega
      · exact (mem_domain.mp (hdom inS)).2
    obtain ⟨x, hx, hlo, hhi⟩ := hWindows (a + 1) (mem_interiorStarts.mpr ⟨by omega, by omega⟩)
    rcases adj x hx with bad | bad <;> omega

def GapOptimum (n d : ℕ) (pins : Finset ℕ) : Prop :=
  (∃ s, s.Nonempty ∧ s ⊆ domain n ∧ pins ⊆ s ∧ Sidon s ∧ EndpointGapLe n s d) ∧
  ∀ e < d, ¬ ∃ s, s.Nonempty ∧ s ⊆ domain n ∧ pins ⊆ s ∧ Sidon s ∧ EndpointGapLe n s e

theorem gap_optimum_of_exact_width {n d : ℕ} {pins : Finset ℕ} (hN : 2 ≤ n)
    (h : exactPositiveWidth n d pins) : GapOptimum n d pins := by
  constructor
  · obtain ⟨_, s, hn, hd, hp, hs, hw⟩ := h.1
    exact ⟨s, hn, hd, hp, hs, (endpointGap_iff_windows (by omega) hd).2 hw⟩
  · rintro e he ⟨s, hn, hd, hp, hs, hg⟩
    have hw := (endpointGap_iff_windows (by omega) hd).1 hg
    by_cases zero : e = 0
    · subst e
      obtain ⟨x, _, hlo, hhi⟩ := hw 2 (mem_interiorStarts.mpr ⟨by decide, by omega⟩)
      omega
    · exact h.2 e he (by omega) ⟨by omega, s, hn, hd, hp, hs, hw⟩

namespace IMP002

theorem exact_threshold_ranges :
    (∀ n, 35 ≤ n → n ≤ 82 → GapOptimum n 3 ∅ ∧ GapOptimum n 4 (primes n)) ∧
    (∀ n, 83 ≤ n → n ≤ 125 → GapOptimum n 4 ∅ ∧ GapOptimum n 4 (primes n)) ∧
    (∀ n, 126 ≤ n → n ≤ 178 → GapOptimum n 4 ∅ ∧ GapOptimum n 5 (primes n)) ∧
    (∀ n, 179 ≤ n → n ≤ 200 → GapOptimum n 4 ∅ ∧ GapOptimum n 6 (primes n)) := by
  obtain ⟨r1,r2,r3,r4⟩ := exact_width_ranges
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro n a b
    obtain ⟨g,h⟩ := r1 n a b
    exact ⟨gap_optimum_of_exact_width (by omega) g, gap_optimum_of_exact_width (by omega) h⟩
  · intro n a b
    obtain ⟨g,h⟩ := r2 n a b
    exact ⟨gap_optimum_of_exact_width (by omega) g, gap_optimum_of_exact_width (by omega) h⟩
  · intro n a b
    obtain ⟨g,h⟩ := r3 n a b
    exact ⟨gap_optimum_of_exact_width (by omega) g, gap_optimum_of_exact_width (by omega) h⟩
  · intro n a b
    obtain ⟨g,h⟩ := r4 n a b
    exact ⟨gap_optimum_of_exact_width (by omega) g, gap_optimum_of_exact_width (by omega) h⟩

end IMP002
end GarpFV

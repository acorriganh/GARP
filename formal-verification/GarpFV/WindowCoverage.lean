import GarpFV.WindowWitness

namespace GarpFV

/-- A mask lists the interior windows missed by one admissible control. -/
def avoids (mask required : List ℕ) : Bool :=
  required.all fun start => decide (start ∉ mask)

def coverageCheck (masks : List (List ℕ)) (required : List ℕ) (quota : ℕ) :
    List ℕ → Bool
  | [] => masks.any fun mask => avoids mask required
  | x :: xs =>
    if masks.any fun mask => avoids mask (required ++ x :: xs) then true
    else if quota = 0 then masks.any fun mask => avoids mask required
    else coverageCheck masks required quota xs &&
      coverageCheck masks (x :: required) (quota - 1) xs

theorem avoids_iff (mask required : List ℕ) :
    avoids mask required = true ↔ ∀ start ∈ required, start ∉ mask := by
  simp [avoids, List.all_eq_true]

theorem coverageCheck_sound (masks : List (List ℕ)) (pool required : List ℕ)
    (quota : ℕ) (W : Finset ℕ) (hSub : W ⊆ pool.toFinset) (hCard : W.card ≤ quota)
    (hCheck : coverageCheck masks required quota pool = true) :
    ∃ mask ∈ masks, (∀ x ∈ required, x ∉ mask) ∧ (∀ x ∈ W, x ∉ mask) := by
  induction pool generalizing quota required W with
  | nil =>
    simp only [coverageCheck, List.any_eq_true] at hCheck
    obtain ⟨mask, hm, ha⟩ := hCheck
    exact ⟨mask, hm, (avoids_iff _ _).1 ha, fun x hx => by simpa using hSub hx⟩
  | cons x xs ih =>
    simp only [coverageCheck] at hCheck
    split at hCheck
    · rename_i hFull
      rw [List.any_eq_true] at hFull
      obtain ⟨mask, hm, ha⟩ := hFull
      have ha' := (avoids_iff _ _).mp ha
      exact ⟨mask, hm, fun y hy => ha' y (List.mem_append.mpr (Or.inl hy)), fun y hy =>
        ha' y (List.mem_append.mpr (Or.inr (List.mem_toFinset.mp (hSub hy))))⟩
    · split at hCheck
      · rename_i hzero
        have hEmpty : W = ∅ := Finset.card_eq_zero.mp (by omega)
        rw [List.any_eq_true] at hCheck
        obtain ⟨mask, hm, ha⟩ := hCheck
        exact ⟨mask, hm, (avoids_iff _ _).1 ha, fun y hy => by simp [hEmpty] at hy⟩
      · simp only [Bool.and_eq_true] at hCheck
        by_cases hx : x ∈ W
        · have rest : W.erase x ⊆ xs.toFinset := by
            intro y hy
            obtain ⟨hne, hyW⟩ := Finset.mem_erase.mp hy
            exact List.mem_toFinset.mpr ((List.mem_cons.mp (List.mem_toFinset.mp (hSub hyW))).resolve_left hne)
          have count : (W.erase x).card ≤ quota - 1 := by rw [Finset.card_erase_of_mem hx]; omega
          obtain ⟨mask, hm, hReq, hW⟩ := ih (x :: required) (quota - 1) (W.erase x) rest count hCheck.2
          refine ⟨mask, hm, fun y hy => hReq y (List.mem_cons_of_mem _ hy), ?_⟩
          intro y hy
          by_cases eq : y = x
          · subst y
            exact hReq x (by simp)
          · exact hW y (Finset.mem_erase.mpr ⟨eq, hy⟩)
        · have rest : W ⊆ xs.toFinset := by
            intro y hy
            exact List.mem_toFinset.mpr ((List.mem_cons.mp (List.mem_toFinset.mp (hSub hy))).resolve_left
              (by intro eq; exact hx (eq ▸ hy)))
          exact ih required quota W rest hCard hCheck.1

def Control (n : ℕ) (pool : List ℕ) (mask : List ℕ) : Prop :=
  ∃ s, s.Nonempty ∧ s ⊆ domain n ∧ primes n ⊆ s ∧ Sidon s ∧
    ∀ x ∈ pool, x ∉ mask → hits s 4 x

theorem control_of_witness (n : ℕ) (pool mask values : List ℕ)
    (products : checkProducts values = true)
    (geometry : values.toFinset.Nonempty ∧ values.toFinset ⊆ domain n ∧ primes n ⊆ values.toFinset)
    (hit : ∀ x ∈ pool, x ∉ mask → hits values.toFinset 4 x) :
    Control n pool mask :=
  ⟨values.toFinset, geometry.1, geometry.2.1, geometry.2.2, checkProducts_sound values products, hit⟩

theorem cover_all_windows (n : ℕ) (pool : List ℕ) (masks : List (List ℕ)) (W : Finset ℕ)
    (hStarts : W ⊆ interiorStarts n 4) (hCard : W.card ≤ 9)
    (hAuto : ∀ start ∈ interiorStarts n 4, start ∉ pool → hits (primes n) 4 start)
    (hChecks : coverageCheck masks [] 9 pool = true)
    (hControls : ∀ mask ∈ masks, Control n pool mask) :
    ∃ s, admissible n 4 (primes n) W s := by
  let geometric := W ∩ pool.toFinset
  have sub : geometric ⊆ pool.toFinset := Finset.inter_subset_right
  have small : geometric.card ≤ 9 :=
    le_trans (Finset.card_le_card Finset.inter_subset_left) hCard
  obtain ⟨mask, hm, _, covers⟩ := coverageCheck_sound masks pool [] 9 geometric sub small hChecks
  obtain ⟨s, hn, hd, hp, hs, hitsPool⟩ := hControls mask hm
  refine ⟨s, hn, hd, hp, hs, ?_⟩
  intro start hst
  by_cases inPool : start ∈ pool
  · exact hitsPool start inPool (covers start (Finset.mem_inter.mpr ⟨hst, List.mem_toFinset.mpr inPool⟩))
  · obtain ⟨p, hprime, hlo, hhi⟩ := hAuto start (hStarts hst) inPool
    exact ⟨p, hp hprime, hlo, hhi⟩

end GarpFV

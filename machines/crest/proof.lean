-- Crest: causal antichain join-semilattice.
-- Core Lean 4 (no Mathlib, zero sorry).
-- Proves join is commutative, idempotent, and associative on any
-- rank-bounded strict partial order (vector clocks are one instance).

structure RankedPoset (α : Type) where
  lt : α → α → Prop
  rank : α → Nat
  lt_trans : ∀ {a b c}, lt a b → lt b c → lt a c
  lt_rank : ∀ {a b}, lt a b → rank a < rank b

def Set (α : Type) := α → Prop

def Set.mem (x : α) (s : Set α) : Prop := s x
def Set.union (a b : Set α) : Set α := fun x => a x ∨ b x

def maximal (P : RankedPoset α) (s : Set α) : Set α :=
  fun x => s x ∧ ∀ y, s y → ¬ P.lt x y

def join (P : RankedPoset α) (a b : Set α) : Set α :=
  maximal P (a.union b)

def bounded (P : RankedPoset α) (s : Set α) (bound : Nat) : Prop :=
  ∀ x, s x → P.rank x ≤ bound

theorem exists_maximal_above (P : RankedPoset α) (s : Set α) (bound : Nat)
    (hb : bounded P s bound) :
    ∀ k x, s x → bound - P.rank x ≤ k → ∃ m, maximal P s m ∧ (m = x ∨ P.lt x m) := by
  intro k
  induction k with
  | zero =>
    intro x hx hk
    refine ⟨x, ⟨hx, ?_⟩, Or.inl rfl⟩
    intro y hy hxy
    have hlt := P.lt_rank hxy
    have hby := hb y hy
    omega
  | succ k ih =>
    intro x hx hk
    by_cases hmax : ∀ y, s y → ¬ P.lt x y
    · exact ⟨x, ⟨hx, hmax⟩, Or.inl rfl⟩
    · have hex : ∃ y, s y ∧ P.lt x y := by
        apply Classical.byContradiction
        intro hno
        apply hmax
        intro y hy hlt
        exact hno ⟨y, hy, hlt⟩
      rcases hex with ⟨y, hy, hxy⟩
      have hlt := P.lt_rank hxy
      have hbx := hb x hx
      have hby := hb y hy
      have hk' : bound - P.rank y ≤ k := by omega
      rcases ih y hy hk' with ⟨m, hm, hmy⟩
      refine ⟨m, hm, Or.inr ?_⟩
      cases hmy with
      | inl heq => exact heq ▸ hxy
      | inr hlt2 => exact P.lt_trans hxy hlt2

theorem join_assoc_left (P : RankedPoset α) (a b c : Set α) (bound : Nat)
    (hab : bounded P (a.union b) bound) (x : α) :
    join P (join P a b) c x ↔ maximal P (fun z => a z ∨ b z ∨ c z) x := by
  constructor
  · intro hx
    rcases hx with ⟨hmem, hndom⟩
    constructor
    · cases hmem with
      | inl h =>
        rcases h.1 with ha | hb
        · exact Or.inl ha
        · exact Or.inr (Or.inl hb)
      | inr hc => exact Or.inr (Or.inr hc)
    · intro y hy hxy
      cases hy with
      | inr hbc =>
        cases hbc with
        | inr hc => exact hndom y (Or.inr hc) hxy
        | inl hb =>
          rcases exists_maximal_above P (a.union b) bound hab (bound - P.rank y) y (Or.inr hb) (Nat.le_refl _) with ⟨m, hm, hmy⟩
          have hxm : P.lt x m := by
            cases hmy with
            | inl heq => exact heq ▸ hxy
            | inr hlt2 => exact P.lt_trans hxy hlt2
          exact hndom m (Or.inl hm) hxm
      | inl ha =>
        rcases exists_maximal_above P (a.union b) bound hab (bound - P.rank y) y (Or.inl ha) (Nat.le_refl _) with ⟨m, hm, hmy⟩
        have hxm : P.lt x m := by
          cases hmy with
          | inl heq => exact heq ▸ hxy
          | inr hlt2 => exact P.lt_trans hxy hlt2
        exact hndom m (Or.inl hm) hxm
  · intro hx
    rcases hx with ⟨hmem, hndom⟩
    constructor
    · cases hmem with
      | inl ha =>
        refine Or.inl ⟨Or.inl ha, ?_⟩
        intro y hy hxy
        cases hy with
        | inl ha' => exact hndom y (Or.inl ha') hxy
        | inr hb' => exact hndom y (Or.inr (Or.inl hb')) hxy
      | inr hbc =>
        cases hbc with
        | inl hb =>
          refine Or.inl ⟨Or.inr hb, ?_⟩
          intro y hy hxy
          cases hy with
          | inl ha' => exact hndom y (Or.inl ha') hxy
          | inr hb' => exact hndom y (Or.inr (Or.inl hb')) hxy
        | inr hc => exact Or.inr hc
    · intro y hy hxy
      cases hy with
      | inl hab' =>
        cases hab'.1 with
        | inl ha => exact hndom y (Or.inl ha) hxy
        | inr hb => exact hndom y (Or.inr (Or.inl hb)) hxy
      | inr hc => exact hndom y (Or.inr (Or.inr hc)) hxy

theorem join_comm (P : RankedPoset α) (a b : Set α) (x : α) :
    join P a b x ↔ join P b a x := by
  constructor <;> intro ⟨hm, hnd⟩ <;> refine ⟨?_, ?_⟩
  · cases hm with
    | inl ha => exact Or.inr ha
    | inr hb => exact Or.inl hb
  · intro y hy hxy
    exact hnd y (by cases hy with | inl hb => exact Or.inr hb | inr ha => exact Or.inl ha) hxy
  · cases hm with
    | inl hb => exact Or.inr hb
    | inr ha => exact Or.inl ha
  · intro y hy hxy
    exact hnd y (by cases hy with | inl ha => exact Or.inr ha | inr hb => exact Or.inl hb) hxy

theorem join_idem (P : RankedPoset α) (a : Set α) (x : α) :
    join P a a x ↔ maximal P a x := by
  constructor
  · intro ⟨hm, hnd⟩
    refine ⟨?_, ?_⟩
    · cases hm with | inl ha => exact ha | inr ha => exact ha
    · intro y hy hxy; exact hnd y (Or.inl hy) hxy
  · intro ⟨ha, hnd⟩
    refine ⟨Or.inl ha, ?_⟩
    intro y hy hxy
    cases hy with
    | inl ha' => exact hnd y ha' hxy
    | inr ha' => exact hnd y ha' hxy

theorem join_assoc (P : RankedPoset α) (a b c : Set α) (bound : Nat)
    (hab : bounded P (a.union b) bound) (hbc : bounded P (b.union c) bound) (x : α) :
    join P (join P a b) c x ↔ join P a (join P b c) x := by
  have hl := join_assoc_left P a b c bound hab x
  have h1 := join_comm P a (join P b c) x
  have hr := join_assoc_left P b c a bound hbc x
  constructor
  · intro hx
    apply h1.mpr
    apply hr.mpr
    rcases hl.mp hx with ⟨hm, hnd⟩
    refine ⟨?_, ?_⟩
    · cases hm with
      | inl ha => exact Or.inr (Or.inr ha)
      | inr hbc' =>
        cases hbc' with
        | inl hb => exact Or.inl hb
        | inr hc => exact Or.inr (Or.inl hc)
    · intro y hy hxy
      apply hnd y _ hxy
      cases hy with
      | inl hb => exact Or.inr (Or.inl hb)
      | inr hca =>
        cases hca with
        | inl hc => exact Or.inr (Or.inr hc)
        | inr ha => exact Or.inl ha
  · intro hx
    apply hl.mpr
    rcases hr.mp (h1.mp hx) with ⟨hm, hnd⟩
    refine ⟨?_, ?_⟩
    · cases hm with
      | inl hb => exact Or.inr (Or.inl hb)
      | inr hca =>
        cases hca with
        | inl hc => exact Or.inr (Or.inr hc)
        | inr ha => exact Or.inl ha
    · intro y hy hxy
      apply hnd y _ hxy
      cases hy with
      | inl ha => exact Or.inr (Or.inr ha)
      | inr hbc' =>
        cases hbc' with
        | inl hb => exact Or.inl hb
        | inr hc => exact Or.inr (Or.inl hc)

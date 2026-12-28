import Lean.Elab.Term
import Std.Tactic

/-!
Two labelled shores, one defective on each. Each observation is a **single**
count. A continuation is indexed only by that count. Short strategies may
be padded with tests of the empty set. All item indices are zero based.
-/
namespace QGT

inductive Reply where
  | zero | one | two
  deriving DecidableEq, Repr

def Reply.val : Reply → Nat
  | .zero => 0
  | .one => 1
  | .two => 2

def tally : Bool → Bool → Reply
  | false, false => .zero
  | true, true => .two
  | _, _ => .one

theorem count_eq (a b : Bool) : (tally a b).val = a.toNat + b.toNat := by
  cases a <;> cases b <;> rfl

structure Query where
  left : Nat → Bool
  right : Nat → Bool

def Query.read (q : Query) (i j : Nat) := tally (q.left i) (q.right j)

inductive Plan : Nat → Type where
  | done : Plan 0
  | ask {k : Nat} (q : Query) (next : Reply → Plan k) : Plan (k + 1)

def Plan.trace {k : Nat} (t : Plan k) (i j : Nat) : List Reply :=
  match t with
  | .done => []
  | .ask q f => q.read i j :: (f (q.read i j)).trace i j

abbrev Edges := Nat → Nat → Prop

def Grid (a b : Nat) : Edges := fun i j => i < a ∧ j < b

def Separates {k : Nat} (t : Plan k) (E : Edges) : Prop :=
  ∀ ⦃i j i' j'⦄, E i j → E i' j' → t.trace i j = t.trace i' j' → i = i' ∧ j = j'

def Searchable (k : Nat) (E : Edges) : Prop := ∃ t : Plan k, Separates t E

def Can (k a b : Nat) : Prop := Searchable k (Grid a b)

def Exact (k a b : Nat) : Prop := Can k a b ∧ ∀ l < k, ¬ Can l a b

def Boundary (k b a : Nat) : Prop :=
  b ≤ a ∧ Can k a b ∧ ∀ m, Can k m b → m ≤ a

def branch (E : Edges) (q : Query) (r : Reply) : Edges :=
  fun i j => E i j ∧ q.read i j = r

theorem ask_iff {k} {q : Query} {f : Reply → Plan k} {E} :
    Separates (.ask q f) E ↔ ∀ r, Separates (f r) (branch E q r) := by
  constructor
  · intro h r i j i' j' e e' he
    apply h e.1 e'.1
    simp only [Plan.trace, e.2, e'.2, he]
  · intro h i j i' j' e e' he
    simp only [Plan.trace, List.cons.injEq] at he
    exact h _ ⟨e, he.1⟩ ⟨e', rfl⟩ (he.1 ▸ he.2)

theorem first_test {k} {E} :
    Searchable (k+1) E ↔ ∃ q, ∀ r, Searchable k (branch E q r) := by
  constructor
  · rintro ⟨_ | ⟨q,f⟩, h⟩
    exact ⟨q, fun r => ⟨_, ask_iff.mp h r⟩⟩
  · rintro ⟨q,h⟩
    obtain ⟨a,ha⟩ := h .zero
    obtain ⟨b,hb⟩ := h .one
    obtain ⟨c,hc⟩ := h .two
    refine ⟨.ask q (fun | .zero => a | .one => b | .two => c), ask_iff.mpr ?_⟩
    intro r
    cases r
    · exact ha
    · exact hb
    · exact hc

theorem Searchable.restrict {k E F} (h : Searchable k E)
    (e : ∀ ⦃i j⦄, F i j → E i j) : Searchable k F := by
  obtain ⟨t,ht⟩ := h
  exact ⟨t, fun _ _ _ _ x y => ht (e x) (e y)⟩

theorem Can.shrink {k a b m n} (h : Can k a b) (ha : m ≤ a) (hb : n ≤ b) :
    Can k m n :=
  Searchable.restrict h fun _ _ e => ⟨Nat.lt_of_lt_of_le e.1 ha, Nat.lt_of_lt_of_le e.2 hb⟩

theorem Searchable.pad {k l E} (h : Searchable k E) (hle : k ≤ l) : Searchable l E := by
  induction hle with
  | refl => exact h
  | step _ ih => exact first_test.mpr ⟨⟨fun _ => false, fun _ => false⟩,
      fun _ => ih.restrict fun _ _ e => e.1⟩

theorem exact_succ {k a b} (p : Can (k+1) a b) (n : ¬ Can k a b) : Exact (k+1) a b :=
  ⟨p, fun _ lt h => n (Searchable.pad h (Nat.le_of_lt_succ lt))⟩

theorem endpoint {k a b} (h : b ≤ a) (p : Can k a b) (n : ¬ Can k (a+1) b) :
    Boundary k b a := by
  refine ⟨h,p,fun m hm => ?_⟩
  apply Classical.byContradiction
  intro g
  exact n (hm.shrink (by omega) (Nat.le_refl _))

def Plan.pull {k} (t : Plan k) (x y : Nat → Nat) : Plan k :=
  match t with
  | .done => .done
  | .ask q f => .ask ⟨q.left ∘ x, q.right ∘ y⟩ (fun r => (f r).pull x y)

theorem Plan.trace_pull {k} (t : Plan k) (x y : Nat → Nat) (i j : Nat) :
    (t.pull x y).trace i j = t.trace (x i) (y j) := by
  induction t with
  | done => rfl
  | ask q f ih => simp [pull, trace, Query.read, ih]

/-!
A shape is a pair of side lengths. Here a list keeps repetitions and even
zero-area rectangles. The latter have zero price in the intended columns.
An embedding requires edge-disjointness. It permits shared vertices, so
necessity also applies to the vertex-disjoint forests used in the search.
-/
abbrev Shape := Nat × Nat
abbrev State := List Shape

def outside (E : Edges) (A B : List Nat) : Edges :=
  fun i j => E i j ∧ ¬ (i ∈ A ∧ j ∈ B)

inductive Embeds : State → Edges → Prop where
  | nil {E} : Embeds [] E
  | cons {G E} (A B : List Nat) (ha : A.Nodup) (hb : B.Nodup)
      (sub : ∀ ⦃i j⦄, i ∈ A → j ∈ B → E i j)
      (tail : Embeds G (outside E A B)) :
      Embeds ((A.length, B.length) :: G) E

theorem Embeds.mono {G E F} (h : Embeds G E) (sub : ∀ ⦃i j⦄, E i j → F i j) :
    Embeds G F := by
  induction h generalizing F with
  | nil => exact .nil
  | cons A B ha hb sub' _ ih =>
    exact .cons A B ha hb (fun _ _ i j => sub (sub' i j))
      (ih fun _ _ e => ⟨sub e.1,e.2⟩)

theorem Embeds.sublist {G S E} (h : Embeds G E) (p : S.Sublist G) : Embeds S E := by
  induction p generalizing E with
  | slnil => exact .nil
  | cons _ _ ih =>
    cases h with
    | cons _ _ _ _ _ t => exact (ih t).mono fun _ _ e => e.1
  | cons₂ _ _ ih =>
    cases h with
    | cons A B ha hb sub t => exact .cons A B ha hb sub (ih t)

theorem Embeds.perm {G S E} (h : Embeds G E) (p : G.Perm S) : Embeds S E := by
  induction p generalizing E with
  | nil => exact h
  | cons _ _ ih =>
    cases h with
    | cons A B ha hb sub t => exact .cons A B ha hb sub (ih t)
  | swap =>
    cases h with
    | cons A B ha hb s t =>
      cases t with
      | cons U V hu hv r t' =>
        refine .cons U V hu hv (fun _ _ i j => (r i j).1) (.cons A B ha hb ?_ ?_)
        · exact fun _ _ i j => ⟨s i j, fun e => (r e.1 e.2).2 ⟨i,j⟩⟩
        · exact t'.mono fun _ _ e => ⟨⟨e.1.1,e.2⟩,e.1.2⟩
  | trans _ _ ih ih' => exact ih' (ih h)

def Fits (k : Nat) (G : State) := ∃ E, Embeds G E ∧ Searchable k E

theorem Fits.sublist {k G S} (h : Fits k G) (p : S.Sublist G) : Fits k S := by
  obtain ⟨E,e,t⟩ := h
  exact ⟨E,e.sublist p,t⟩

theorem Fits.perm {k G S} (h : Fits k G) (p : G.Perm S) : Fits k S := by
  obtain ⟨E,e,t⟩ := h
  exact ⟨E,e.perm p,t⟩

theorem Can.fits {k a b} (h : Can k a b) : Fits k [(a,b)] := by
  refine ⟨Grid a b, ?_, h⟩
  simpa using Embeds.cons (E := Grid a b) (G := []) (List.range a) (List.range b)
    List.nodup_range List.nodup_range
    (fun _ _ i j => ⟨List.mem_range.mp i, List.mem_range.mp j⟩) .nil

structure Cut where
  i : Nat
  u : Nat
  j : Nat
  v : Nat

def Cut.parent (c : Cut) : Shape := (c.i + c.u, c.j + c.v)
def Cut.parts (c : Cut) : Reply → State
  | .zero => [(c.u,c.v)]
  | .one => [(c.i,c.v), (c.u,c.j)]
  | .two => [(c.i,c.j)]

def child (cs : List Cut) (r : Reply) : State := cs.flatMap (·.parts r)

theorem length_split (A : List Nat) (f : Nat → Bool) :
    (A.filter f).length + (A.filter fun i => !f i).length = A.length :=
  (List.length_append ..).symm.trans (List.filter_append_perm f A).length_eq

theorem Embeds.split {G E} (h : Embeds G E) (q : Query) :
    ∃ cs : List Cut, cs.map Cut.parent = G ∧
      ∀ r, Embeds (child cs r) (branch E q r) := by
  induction h with
  | nil => exact ⟨[],rfl,fun _ => .nil⟩
  | @cons G E A B ha hb sub _ ih =>
    obtain ⟨cs,hcs,ht⟩ := ih
    let I := A.filter q.left
    let U := A.filter fun i => !q.left i
    let J := B.filter q.right
    let V := B.filter fun j => !q.right j
    have ni : I.Nodup := ha.sublist (List.filter_sublist ..)
    have nu : U.Nodup := ha.sublist (List.filter_sublist ..)
    have nj : J.Nodup := hb.sublist (List.filter_sublist ..)
    have nv : V.Nodup := hb.sublist (List.filter_sublist ..)
    have mi {i} : i ∈ I → i ∈ A ∧ q.left i = true := List.mem_filter.mp
    have mu {i} : i ∈ U → i ∈ A ∧ q.left i = false := by simp [U]
    have mj {j} : j ∈ J → j ∈ B ∧ q.right j = true := List.mem_filter.mp
    have mv {j} : j ∈ V → j ∈ B ∧ q.right j = false := by simp [V]
    refine ⟨⟨I.length,U.length,J.length,V.length⟩ :: cs, ?_, ?_⟩
    · simp only [List.map_cons, Cut.parent, I, J, U, V, length_split, hcs]
    intro r
    cases r
    · refine .cons U V nu nv ?_ ((ht .zero).mono ?_)
      · intro i j x y
        exact ⟨sub (mu x).1 (mv y).1, by simp [Query.read, (mu x).2, (mv y).2, tally]⟩
      · exact fun _ _ e => ⟨⟨e.1.1,e.2⟩,fun z => e.1.2 ⟨(mu z.1).1,(mv z.2).1⟩⟩
    · refine .cons I V ni nv ?_ (.cons U J nu nj ?_ ((ht .one).mono ?_))
      · intro i j x y
        exact ⟨sub (mi x).1 (mv y).1, by simp [Query.read, (mi x).2, (mv y).2, tally]⟩
      · intro i j x y
        refine ⟨⟨sub (mu x).1 (mj y).1, by simp [Query.read, (mu x).2, (mj y).2, tally]⟩,?_⟩
        exact fun z => Bool.noConfusion ((mu x).2.symm.trans (mi z.1).2)
      · exact fun _ _ e => ⟨⟨⟨e.1.1,e.2⟩,fun z => e.1.2 ⟨(mi z.1).1,(mv z.2).1⟩⟩,
                            fun z => e.1.2 ⟨(mu z.1).1,(mj z.2).1⟩⟩
    · refine .cons I J ni nj ?_ ((ht .two).mono ?_)
      · intro i j x y
        exact ⟨sub (mi x).1 (mj y).1, by simp [Query.read, (mi x).2, (mj y).2, tally]⟩
      · exact fun _ _ e => ⟨⟨e.1.1,e.2⟩,fun z => e.1.2 ⟨(mi z.1).1,(mj z.2).1⟩⟩

def Good (k : Nat) (cs : List Cut) : Prop := ∀ r, Fits k (child cs r)

theorem Fits.step {k G} (h : Fits (k+1) G) :
    ∃ cs : List Cut, cs.map Cut.parent = G ∧ Good k cs := by
  obtain ⟨E,e,t⟩ := h
  obtain ⟨q,hq⟩ := first_test.mp t
  obtain ⟨cs,hcs,hs⟩ := e.split q
  exact ⟨cs,hcs,fun r => ⟨_,hs r,hq r⟩⟩

theorem refute {k G}
    (bad : ∀ cs : List Cut, cs.map Cut.parent = G → ∃ r, ¬ Fits k (child cs r)) :
    ¬ Fits (k+1) G := by
  intro h
  obtain ⟨cs,e,g⟩ := h.step
  obtain ⟨r,n⟩ := bad cs e
  exact n (g r)

/-- A single embedded rectangle can be relabelled by its two list indices. -/
private def label (A : List Nat) (i : Nat) := if h : i < A.length then A[i] else 0

private theorem label_mem {A i} (h : i < List.length A) : label A i ∈ A := by
  rw [label, dif_pos h]
  exact List.getElem_mem h

private theorem label_inj {A : List Nat} (h : A.Nodup) {i j : Nat}
    (hi : i < A.length) (hj : j < A.length) (he : label A i = label A j) : i = j := by
  rw [label, label, dif_pos hi, dif_pos hj] at he
  have aux := List.pairwise_iff_getElem.mp h
  rcases Nat.lt_trichotomy i j with lt | eq | gt
  · exact False.elim (aux i j hi hj lt he)
  · exact eq
  · exact False.elim (aux j i hj hi gt he.symm)

theorem Fits.single {k r} (h : Fits k [r]) : Can k r.1 r.2 := by
  obtain ⟨E,e,t,ht⟩ := h
  cases e with
  | cons A B ha hb sub _ =>
    refine ⟨t.pull (label A) (label B), ?_⟩
    intro i j i' j' x y eq
    rw [Plan.trace_pull,Plan.trace_pull] at eq
    have u := ht (sub (label_mem x.1) (label_mem x.2))
      (sub (label_mem y.1) (label_mem y.2)) eq
    exact ⟨label_inj ha x.1 y.1 u.1, label_inj hb x.2 y.2 u.2⟩

theorem Fits.component {k G r} (h : Fits k G) (p : r ∈ G) : Can k r.1 r.2 :=
  (h.sublist (List.singleton_sublist.mpr p)).single

theorem Good.localCut {k cs} (g : Good k cs) {c} (hc : c ∈ cs) (r) :
    Fits k (c.parts r) := by
  apply (g r).sublist
  obtain ⟨l,u,e⟩ := List.append_of_mem hc
  rw [e,child,List.flatMap_append,List.flatMap_cons]
  exact List.sublist_append_of_sublist_right (List.sublist_append_left ..)

def total {α : Type} (w : α → Nat) (s : List α) : Nat := (s.map w).sum

@[simp] theorem total_nil {α} {w : α → Nat} : total w [] = 0 := rfl
@[simp] theorem total_cons {α} {w : α → Nat} {x s} :
    total w (x :: s) = w x + total w s := by simp [total]
@[simp] theorem total_append {α} {w : α → Nat} {s t} :
    total w (s ++ t) = total w s + total w t := by simp [total]

def area (r : Shape) := r.1 * r.2

theorem Embeds.empty {G E} (h : Embeds G E) (emp : ∀ i j, ¬ E i j) :
    total area G = 0 := by
  induction h with
  | nil => rfl
  | cons A B _ _ sub _ ih =>
    rw [total_cons, ih (fun _ _ e => emp _ _ e.1), Nat.add_zero]
    cases A with
    | nil => simp [area]
    | cons a _ =>
      cases B with
      | nil => simp [area]
      | cons b _ => exact False.elim (emp a b (sub (by simp) (by simp)))

theorem Embeds.unique {G E} (h : Embeds G E)
    (uniq : ∀ ⦃i j i' j'⦄, E i j → E i' j' → i = i' ∧ j = j') :
    total area G ≤ 1 := by
  induction h with
  | nil => exact Nat.zero_le _
  | @cons G E A B ha hb sub tail ih =>
    have rest := ih (fun _ _ _ _ e e' => uniq e.1 e'.1)
    rw [total_cons]
    cases A with
    | nil => simpa [area]
    | cons a A =>
      cases B with
      | nil => simpa [area]
      | cons b B =>
        have ab := sub (List.mem_cons_self ..) (List.mem_cons_self ..)
        have ta : A = [] := by
          cases A with
          | nil => rfl
          | cons i _ =>
            have e : a = i := (uniq ab (sub (by simp) (List.mem_cons_self ..))).1
            exact False.elim ((List.nodup_cons.mp ha).1 (by simp [e]))
        have tb : B = [] := by
          cases B with
          | nil => rfl
          | cons j _ =>
            have e : b = j := (uniq ab (sub (List.mem_cons_self ..) (by simp))).2
            exact False.elim ((List.nodup_cons.mp hb).1 (by simp [e]))
        have z := tail.empty (by
          rintro i j ⟨e,out⟩
          obtain ⟨rfl,rfl⟩ := uniq e ab
          exact out ⟨List.mem_cons_self ..,List.mem_cons_self ..⟩)
        simp [area,z,ta,tb]

theorem conservation (cs : List Cut) :
    total area (cs.map Cut.parent) = total area (child cs .zero) +
      total area (child cs .one) + total area (child cs .two) := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    have e : area c.parent = area (c.u,c.v) + (area (c.i,c.v) + area (c.u,c.j)) +
        area (c.i,c.j) := by
      simp only [area, Cut.parent, Nat.add_mul, Nat.mul_add]
      omega
    simp only [List.map_cons, total_cons, e, ih, child, List.flatMap_cons, total_append,
      Cut.parts, total_nil]
    omega

theorem Fits.capacity {k G} (h : Fits k G) : total area G ≤ 3^k := by
  induction k generalizing G with
  | zero =>
    obtain ⟨E,e,t,ht⟩ := h
    cases t
    exact e.unique (fun _ _ _ _ x y => ht x y rfl)
  | succ k ih =>
    obtain ⟨cs,rfl,g⟩ := h.step
    rw [conservation, Nat.pow_succ]
    have hz := ih (g .zero)
    have ho := ih (g .one)
    have ht := ih (g .two)
    omega

theorem Can.capacity {k a b} (h : Can k a b) : a * b ≤ 3^k := by
  simpa [area] using h.fits.capacity

theorem Can.sides {k a b} (h : Can k a b) :
    (0 < b → a ≤ 2^k) ∧ (0 < a → b ≤ 2^k) := by
  induction k generalizing a b with
  | zero =>
    have hh := h.capacity
    constructor
    · exact fun p => Nat.le_trans (Nat.le_mul_of_pos_right _ p) hh
    · exact fun p => Nat.le_trans (Nat.le_mul_of_pos_left _ p) hh
  | succ k ih =>
    obtain ⟨cs,e,g⟩ := h.fits.step
    obtain ⟨c,rfl,hc⟩ := List.map_eq_singleton_iff.mp e
    simp only [Cut.parent, Prod.mk.injEq] at hc
    have hz := ih (g .zero).single
    have ht := ih (g .two).single
    have hx := ih ((g .one).component (r := (c.i,c.v)) (by simp [child,Cut.parts]))
    have hy := ih ((g .one).component (r := (c.u,c.j)) (by simp [child,Cut.parts]))
    rw [Nat.pow_succ]
    omega

/-! Soundness of the integer cost rules. All sums keep multiplicities.
    A column is a necessary inequality, never a feasibility criterion. -/
abbrev Price := Shape → Nat

def Valid (k C : Nat) (w : Price) : Prop :=
  ∀ ⦃G⦄, Fits k G → total w G ≤ C

theorem total_sublist {α} {s t : List α} (w : α → Nat) (h : s.Sublist t) :
    total w s ≤ total w t := by
  induction h with
  | slnil => exact Nat.le_refl _
  | cons _ _ ih => rw [total_cons]; omega
  | cons₂ _ _ ih => rw [total_cons,total_cons]; omega

theorem floor_sum {α} (f : α → Nat) (d : Nat) (s : List α) :
    total (fun x => f x / d) s * d ≤ total f s := by
  induction s with
  | nil => simp
  | cons x s ih =>
    rw [total_cons,total_cons,Nat.add_mul]
    exact Nat.add_le_add (Nat.div_mul_le_self _ _) ih

theorem normalize {k D} {w : Price} (h : Valid k D w) (hd : 0 < D) (C : Nat) :
    Valid k C (fun r => (C * w r) / D) := by
  intro s hs
  apply Nat.le_of_mul_le_mul_right _ hd
  apply Nat.le_trans (floor_sum (fun x => C * w x) D s)
  have e : total (fun x => C * w x) s = C * total w s := by
    clear hs
    induction s with
    | nil => simp
    | cons x s ih => rw [total_cons,total_cons,ih,Nat.mul_add]
  rw [e]
  exact Nat.mul_le_mul_left _ (h hs)

-- The catalogue may drop units and fill all spare capacity with units.
-- For this one-way inequality no assumption about the padded state is needed.
def core (s : State) := s.filter fun r => r != (1,1)
def units (s : State) := s.count (1,1)

theorem total_core (w : Price) (s : State) :
    total w s = total w (core s) + units s * w (1,1) := by
  induction s with
  | nil => simp [core,units]
  | cons r s ih =>
    by_cases e : r = (1,1)
    · subst r
      simp only [total_cons,core,units,List.filter_cons,List.count_cons,beq_self_eq_true,
        bne_self_eq_false, Bool.false_eq_true, if_false, if_true, Nat.add_mul, Nat.one_mul] at ih ⊢
      omega
    · simp [core,units,e] at ih ⊢
      omega

theorem base_bound {k D} {w : Price}
    (h : ∀ s, Fits k s → core s = s →
      total w s + (3^k - total area s) * w (1,1) ≤ D) : Valid k D w := by
  intro s hs
  have sub : (core s).Sublist s := List.filter_sublist ..
  have p := h _ (hs.sublist sub) (by simp [core,List.filter_filter])
  have m := hs.capacity
  rw [total_core area] at m
  have q : area (1,1) = 1 := rfl
  rw [q,Nat.mul_one] at m
  rw [total_core w]
  exact Nat.le_trans (Nat.add_le_add_left
    (Nat.mul_le_mul_right _ (show units s ≤ 3^k - total area (core s) by omega)) _) p

structure TermCost where
  a : Nat
  b : Nat
  w : Price

def TermCost.scale (t : TermCost) := 2 * (t.a+t.b)
def TermCost.cost (t : TermCost) (c : Cut) :=
  t.a * (total t.w (c.parts .zero) + total t.w (c.parts .two)) +
  (2*t.b) * total t.w (c.parts .one)

def denominator (ts : List TermCost) := total TermCost.scale ts
def raw (ts : List TermCost) (c : Cut) := total (fun t => t.cost c) ts
def charge (ts : List TermCost) (c : Cut) := raw ts c / denominator ts

theorem sum_term (t : TermCost) (cs : List Cut) :
    total t.cost cs =
      t.a * (total t.w (child cs .zero) + total t.w (child cs .two)) +
      (2*t.b) * total t.w (child cs .one) := by
  induction cs with
  | nil => simp [child]
  | cons c cs ih =>
    rw [total_cons,ih,TermCost.cost]
    simp only [child,List.flatMap_cons,total_append,Nat.mul_add]
    omega

theorem term_bound {k C cs} {t : TermCost} (h : Valid k C t.w) (g : Good k cs) :
    total t.cost cs ≤ C * t.scale := by
  rw [sum_term]
  have hz := h (g .zero)
  have ho := h (g .one)
  have ht := h (g .two)
  apply Nat.le_trans (Nat.add_le_add (Nat.mul_le_mul_left _ (Nat.add_le_add hz ht))
      (Nat.mul_le_mul_left _ ho))
  rw [TermCost.scale,Nat.mul_add t.a C C,Nat.mul_comm C (2 * _),
    Nat.mul_add 2,Nat.add_mul,Nat.mul_assoc 2 t.a C,Nat.two_mul (t.a * C)]
  exact Nat.le_refl _

theorem add_raw (t : TermCost) (ts : List TermCost) (cs : List Cut) :
    total (raw (t::ts)) cs = total t.cost cs + total (raw ts) cs := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    rw [total_cons,total_cons,total_cons,ih]
    have e : raw (t::ts) c = t.cost c + raw ts c := total_cons
    rw [e]
    omega

def RuleOK (k C : Nat) (ts : List TermCost) : Prop :=
  ∀ t ∈ ts, Valid k C t.w

theorem raw_bound {k C ts cs} (h : RuleOK k C ts) (g : Good k cs) :
    total (raw ts) cs ≤ C * denominator ts := by
  induction ts with
  | nil =>
    simp only [denominator,total_nil,Nat.mul_zero]
    clear h g
    induction cs <;> simp_all [raw]
  | cons t ts ih =>
    rw [add_raw,denominator,total_cons,Nat.mul_add]
    exact Nat.add_le_add (term_bound (t:=t) (h t (by simp)) g)
      (ih (fun u hu => h u (by simp [hu])))

theorem charge_bound {k C ts cs} (h : RuleOK k C ts) (d : 0 < denominator ts)
    (g : Good k cs) : total (charge ts) cs ≤ C :=
  Nat.le_of_mul_le_mul_right (Nat.le_trans (floor_sum (raw ts) _ cs) (raw_bound h g)) d

-- A minimum over any superset of the locally possible directed cuts suffices.
def Minorant (k : Nat) (ts : List TermCost) (w : Price) : Prop :=
  ∀ c : Cut, (∀ r, Fits k (c.parts r)) → w c.parent ≤ charge ts c

theorem excess_identity {k ts w cs} (lo : Minorant k ts w) (g : Good k cs) :
    total w (cs.map Cut.parent) +
      total (fun c => charge ts c - w c.parent) cs = total (charge ts) cs := by
  have e : ∀ c ∈ cs, w c.parent ≤ charge ts c := fun c p => lo c (g.localCut p)
  clear g
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    have v := e c (by simp)
    have u := ih (fun x hx => e x (by simp [hx]))
    simp only [List.map_cons,total_cons]
    omega

theorem lift_column {k C ts w} (h : RuleOK k C ts) (d : 0 < denominator ts)
    (lo : Minorant k ts w) : Valid (k+1) C w := by
  intro G hs
  obtain ⟨cs,rfl,g⟩ := hs.step
  have q := charge_bound h d g
  rw [← excess_identity lo g] at q
  omega

theorem excess_limit {k C ts w cs pre} (h : RuleOK k C ts) (d : 0 < denominator ts)
    (lo : Minorant k ts w) (g : Good k cs) (p : pre.Sublist cs) :
    total (fun c => charge ts c - w c.parent) pre ≤ C - total w (cs.map Cut.parent) := by
  have q := charge_bound h d g
  rw [← excess_identity lo g] at q
  exact Nat.le_trans (total_sublist _ p) (by omega)

/-! A rectangle-specific bound, independent of any search table.
    P,Q are the two pure areas, X,Y the two mixed areas. P Q = X Y.
    For P,Q ≤ L and X+Y ≤ M, 4 L (P+Q+X+Y) ≤ (2 L+M)^2. -/
private theorem rearrange {a b c d : Nat} (ab : a ≤ b) (cd : c ≤ d) :
    b*c + a*d ≤ a*c + b*d := by
  have h := Nat.mul_le_mul_right (d-c) ab
  rw [Nat.mul_sub,Nat.mul_sub] at h
  have u := Nat.mul_le_mul_left b cd
  have v := Nat.mul_le_mul_left a cd
  omega

private theorem amgm (x y : Nat) : 4*(x*y) ≤ (x+y)*(x+y) := by
  rw [Nat.add_mul,Nat.mul_add,Nat.mul_add, Nat.mul_comm y x]
  rcases Nat.le_total x y with h | h
  · have h' := rearrange h h
    rw [Nat.mul_comm y x] at h'
    omega
  · have h' := rearrange h h
    rw [Nat.mul_comm y x] at h'
    omega

theorem area_step {p q x y L M : Nat} (a : p ≤ L) (b : q ≤ L)
    (m : x+y ≤ M) (e : p*q = x*y) :
    (p + (x+y) + q) * (4*L) ≤ (2*L+M)^2 := by
  have r := rearrange a b
  rw [Nat.mul_comm L q, e] at r
  have t := Nat.le_trans (amgm x y) (Nat.mul_le_mul m m)
  have u := Nat.mul_le_mul_right L m
  rw [Nat.add_mul x y] at u
  rw [Nat.mul_left_comm (p+(x+y)+q) 4 L, Nat.add_mul, Nat.add_mul, Nat.add_mul,
    Nat.pow_two, Nat.add_mul, Nat.mul_add (2*L), Nat.mul_add M,
    Nat.mul_assoc 2 L (2*L), Nat.mul_left_comm L 2 L, ← Nat.mul_assoc 2 2 (L*L),
    Nat.mul_assoc 2 L M, Nat.mul_comm L M, Nat.mul_left_comm M 2 L]
  omega

def limit : Nat → Nat
  | 0 => 1
  | k+1 => max 1 ((2 * limit k + 3^k)^2 / (4 * limit k))

theorem limit_pos (k) : 0 < limit k := by
  cases k with
  | zero => exact Nat.zero_lt_succ _
  | succ => exact Nat.le_max_left 1 _

theorem Can.rectangle {k a b} (h : Can k a b) : a*b ≤ limit k := by
  induction k generalizing a b with
  | zero => exact h.capacity
  | succ k ih =>
    obtain ⟨cs,hcs,g⟩ := h.fits.step
    obtain ⟨c,rfl,hc⟩ := List.map_eq_singleton_iff.mp hcs
    have hp : c.u*c.v ≤ limit k := ih (g .zero).single
    have hq : c.i*c.j ≤ limit k := ih (g .two).single
    have hm : c.i*c.v + c.u*c.j ≤ 3^k := by
      simpa [child,Cut.parts,area] using (g .one).capacity
    have e : c.u*c.v*(c.i*c.j) = c.i*c.v*(c.u*c.j) := by ac_rfl
    have part : a*b = c.u*c.v + (c.i*c.v + c.u*c.j) + c.i*c.j := by
      simp only [Cut.parent, Prod.mk.injEq] at hc
      rw [← hc.1, ← hc.2, Nat.add_mul,Nat.mul_add,Nat.mul_add]
      omega
    rw [limit,part]
    exact Nat.le_trans ((Nat.le_div_iff_mul_le
      (Nat.mul_pos (by decide) (limit_pos k))).mpr (area_step hp hq hm e)) (Nat.le_max_right ..)

theorem limit_eight : limit 8 = 4480 := by decide +kernel

theorem quadrant_bound {c : Cut} (g : Good 8 [c]) :
    max c.i c.u * max c.j c.v ≤ 4480 := by
  rw [← limit_eight]
  have p : c.u*c.v ≤ limit 8 := (g .zero).single.rectangle
  have q : c.i*c.j ≤ limit 8 := (g .two).single.rectangle
  have x : c.i*c.v ≤ limit 8 :=
    ((g .one).component (r := (c.i,c.v)) (by simp [child,Cut.parts])).rectangle
  have y : c.u*c.j ≤ limit 8 :=
    ((g .one).component (r := (c.u,c.j)) (by simp [child,Cut.parts])).rectangle
  rcases Nat.le_total c.i c.u with h | h <;>
    rcases Nat.le_total c.j c.v with e | e <;>
    simp [Nat.max_eq_left, Nat.max_eq_right, h, e] <;> assumption

/-! Complement just the whole first query. This swaps the pure replies
    and reverses the two components of reply one. Later choices remain
    fully directed and are quantified independently. -/
def Cut.flip (c : Cut) : Cut := ⟨c.u,c.i,c.v,c.j⟩

theorem flip_good {k c} (g : Good k [c]) : Good k [c.flip] := by
  intro r
  cases r with
  | zero => exact g .two
  | two => exact g .zero
  | one => exact (g .one).perm (List.Perm.swap _ _ [])

theorem root_cut {k a b} (h : Can (k+1) a b) :
    ∃ c : Cut, c.parent = (a,b) ∧ c.u ≤ c.i ∧ Good k [c] := by
  obtain ⟨cs,hcs,g⟩ := h.fits.step
  obtain ⟨c,rfl,hc⟩ := List.map_eq_singleton_iff.mp hcs
  rcases Nat.le_total c.u c.i with e | e
  · exact ⟨c,hc,e,g⟩
  · refine ⟨c.flip,?_,e,flip_good g⟩
    rw [← hc]
    simp [Cut.flip,Cut.parent,Nat.add_comm]

-- For each large-shore count i = lo,lo+1,..., exclude (i,m+1).
-- The final rectangle cuts off all further rows by containment.
def blockers (b lo : Nat) : List Nat → State
  | [] => [(lo,(b+1)/2)]
  | m::ms => (lo,m+1) :: blockers b (lo+1) ms

def rows (b lo : Nat) : List Nat → List (Nat × Nat)
  | [] => []
  | m::ms => ((List.range' (b-m) (m+1-(b-m))).map (fun j => (lo,j))) ++ rows b (lo+1) ms

def Excluded (k : Nat) (s : State) := ∀ r ∈ s, ¬ Can k r.1 r.2

theorem cover {k b lo i j v ms} (ex : Excluded k (blockers b lo ms))
    (u : lo ≤ i) (e : j + v = b) (p : Can k i j) (q : Can k i v) :
    (i,j) ∈ rows b lo ms := by
  induction ms generalizing lo with
  | nil =>
    have last : ¬ Can k lo ((b+1)/2) := ex _ (List.mem_cons_self ..)
    rcases Nat.le_total j v with h | h
    · exact False.elim (last (q.shrink u (by omega)))
    · exact False.elim (last (p.shrink u (by omega)))
  | cons m ms ih =>
    rw [rows,List.mem_append]
    by_cases z : i = lo
    · subst i
      have stop : ¬ Can k lo (m+1) := ex _ (List.mem_cons_self ..)
      have jj : j ≤ m := Nat.le_of_not_gt (fun h => stop (p.shrink (Nat.le_refl _) h))
      have vv : v ≤ m := Nat.le_of_not_gt (fun h => stop (q.shrink (Nat.le_refl _) h))
      exact Or.inl (List.mem_map.mpr ⟨j, List.mem_range'_1.mpr (by omega), rfl⟩)
    · exact Or.inr (ih (lo := lo+1) (fun r hr => ex r (List.mem_cons_of_mem _ hr)) (by omega))

-- The numeric proof left to the external replays has two kinds of goals.
-- The second asks for one impossible child for EVERY directed pair of cuts.
def PairLoss (k a b : Nat) (s : List (Nat × Nat)) : Prop :=
  ∀ ij ∈ s, ∀ x y : Cut,
    x.parent = (ij.1,b-ij.2) → y.parent = (a-ij.1,ij.2) →
    ∃ r, ¬ Fits k (child [x,y] r)

theorem boundary_reduction {k a b ms}
    (ex : Excluded (k+1) (blockers b ((a+1)/2) ms))
    (bad : PairLoss k a b (rows b ((a+1)/2) ms)) : ¬ Can (k+2) a b := by
  intro h
  obtain ⟨c,hc,hu,g⟩ := root_cut h
  simp only [Cut.parent,Prod.mk.injEq] at hc
  have hp : Can (k+1) c.i c.j := (g .two).single
  have hq : Can (k+1) c.i c.v :=
    (g .one).component (r := (c.i,c.v)) (by simp [child,Cut.parts])
  have hr := cover ex (by omega) hc.2 hp hq
  obtain ⟨ds,hd,gd⟩ := (g .one).step
  change ds.map Cut.parent = [(c.i,c.v),(c.u,c.j)] at hd
  obtain ⟨x,tail,rfl,hx,e⟩ := List.map_eq_cons_iff.mp hd
  obtain ⟨y,rfl,hy⟩ := List.map_eq_singleton_iff.mp e
  have hv : b - c.j = c.v := by omega
  have ha : a - c.i = c.u := by omega
  obtain ⟨r,loss⟩ := bad (c.i,c.j) hr x y (by simpa only [hv] using hx)
    (by simpa only [ha] using hy)
  exact loss (gd r)

/- Count and validate the lists of representative first cuts without a
   decision procedure for the space of strategies. -/
theorem row_first {b lo ms p} (h : p ∈ rows b lo ms) : lo ≤ p.1 := by
  induction ms generalizing lo with
  | nil => simp [rows] at h
  | cons m ms ih =>
    rw [rows,List.mem_append] at h
    rcases h with h | h
    · obtain ⟨_,_,rfl⟩ := List.mem_map.mp h
      exact Nat.le_refl _
    · exact Nat.le_trans (Nat.le_succ _) (ih h)

theorem rows_nodup (b lo ms) : (rows b lo ms).Nodup := by
  induction ms generalizing lo with
  | nil => simp [rows]
  | cons m ms ih =>
    rw [rows,List.nodup_append]
    refine ⟨?_,ih _,?_⟩
    · rw [List.Nodup,List.pairwise_map]
      exact (List.nodup_range' 1).imp (fun {i j} e eq => e (congrArg Prod.snd eq))
    · intro a ha y hy eq
      obtain ⟨_,_,rfl⟩ := List.mem_map.mp ha
      subst y
      exact Nat.not_succ_le_self lo (row_first hy)

theorem row_count (b lo ms) :
    (rows b lo ms).length = total (fun m => m+1-(b-m)) ms := by
  induction ms generalizing lo with
  | nil => rfl
  | cons m ms ih => simp [rows,ih]

def areaRows (a : Nat) : List Nat :=
  let lo := (a+1)/2
  (List.range' lo (a+1-lo)).map (fun i => 4480 / i)

def overLimit (s : State) := s.all fun r => 4480 < area r

theorem overLimit_sound {s} (h : overLimit s = true) : Excluded 8 s := by
  intro r hr p
  have le := p.rectangle
  rw [limit_eight] at le
  have lt : 4480 < area r := of_decide_eq_true (List.all_eq_true.mp h r hr)
  exact Nat.not_lt_of_le le lt

theorem eligible {a b ms} (ex : Excluded 8 (blockers b ((a+1)/2) ms))
    {c} (hc : Cut.parent c = (a,b)) (u : c.u ≤ c.i) (g : Good 8 [c]) :
    (c.i,c.j) ∈ rows b ((a+1)/2) ms := by
  simp only [Cut.parent,Prod.mk.injEq] at hc
  exact cover ex (by omega) hc.2 (g .two).single
    ((g .one).component (r := (c.i,c.v)) (by simp [child,Cut.parts]))

/-! A bit mask pair denotes a rectangle of labelled edges. This checker does
not require rectangles to be disjoint. Each update is proved to keep every
edge with the observed reply, including both kinds of mixed edges. -/
abbrev Box := Nat × Nat
abbrev Family := List Box

def InBox (p : Box) (i j : Nat) : Prop :=
  p.1.testBit i = true ∧ p.2.testBit j = true

def Covers (s : Family) : Edges := fun i j => ∃ p ∈ s, InBox p i j

def put (x y : Nat) (s : Family) : Family :=
  if x == 0 || y == 0 then s else (x,y) :: s

def masks (x y : Nat) : Query := ⟨x.testBit, y.testBit⟩

def update (x y : Nat) (r : Reply) : Family → Family
  | [] => []
  | (a,b) :: s =>
    let u := a &&& x
    let v := b &&& y
    let p := a ^^^ u
    let q := b ^^^ v
    let tail := update x y r s
    match r with
    | .zero => put p q tail
    | .one => put u q (put p v tail)
    | .two => put u v tail

theorem covers_put {x y i j s} (h : x.testBit i = true ∧ y.testBit j = true) :
    Covers (put x y s) i j := by
  have hx : x ≠ 0 := by intro e; simp [e] at h
  have hy : y ≠ 0 := by intro e; simp [e] at h
  exact ⟨(x,y), by simp [put, hx, hy], h⟩

theorem covers_tail {x y i j s} (h : Covers s i j) : Covers (put x y s) i j := by
  obtain ⟨p,hp,e⟩ := h
  exact ⟨p, by unfold put; split <;> simp [hp], e⟩

theorem update_keeps {x y r s i j} (h : branch (Covers s) (masks x y) r i j) :
    Covers (update x y r s) i j := by
  obtain ⟨⟨p,hp,e⟩,rfl⟩ := h
  induction s with
  | nil => simp at hp
  | cons a s ih =>
    obtain ⟨a,b⟩ := a
    rcases List.mem_cons.mp hp with h | h
    · subst p
      obtain ⟨ha,hb⟩ := e
      change a.testBit i = true at ha
      change b.testBit j = true at hb
      cases hi : x.testBit i <;> cases hj : y.testBit j <;>
        simp only [masks, Query.read, hi, hj, tally, update]
      · apply covers_put; simp [ha, hb, hi, hj]
      · apply covers_tail; apply covers_put; simp [ha, hb, hi, hj]
      · apply covers_put; simp [ha, hb, hi, hj]
      · apply covers_put; simp [ha, hb, hi, hj]
    · specialize ih h
      generalize (masks x y).read i j = d at ih ⊢
      cases d <;> simp only [update] <;> repeat' first | assumption | apply covers_tail

theorem one_bit {n i : Nat} (lo : 2^i ≤ n) (hi : n < 2^(i+1)) :
    n.testBit i = true := by
  have h : n - 2^i < 2^i := by rw [Nat.pow_succ] at hi; omega
  have e : 2^i + (n - 2^i) = n := by omega
  rw [← e, Nat.testBit_two_pow_add_eq, Nat.testBit_lt_two_pow h]
  rfl

theorem one_hot {n : Nat} (h : n &&& (n - 1) = 0) (hn : n ≠ 0) : n = 2 ^ n.log2 := by
  have lo := Nat.log2_self_le hn
  have hi : n < 2 ^ (n.log2 + 1) := Nat.lt_log2_self
  have e := congrArg (fun x : Nat => x.testBit n.log2) h
  have aux : n - 1 < 2 ^ (n.log2 + 1) := by omega
  by_cases h' : 2^n.log2 ≤ n - 1
  · simp [one_bit lo hi,one_bit h' aux] at e
  · omega


def small : Family → Bool
  | [] => true
  | [(x,y)] => ((x &&& (x - 1)) == 0) && ((y &&& (y - 1)) == 0)
  | _ => false

theorem small_sound {s : Family} (h : small s = true) {k} (t : Plan k) :
    Separates t (Covers s) := by
  intro i j i' j' e e' _
  match s with
  | [] => simp [Covers] at e
  | [p] =>
    obtain ⟨x,y⟩ := p
    simp only [small, Bool.and_eq_true, beq_iff_eq] at h
    simp only [Covers, List.mem_singleton, exists_eq_left, InBox] at e e'
    have bit : ∀ {x i i' : Nat}, x = 2 ^ x.log2 → x.testBit i = true →
        x.testBit i' = true → i = i' := by
      intro a m n eq em en
      rw [eq, Nat.testBit_two_pow, decide_eq_true_eq] at em en
      exact em.symm.trans en
    have nx : x ≠ 0 := by intro eq; simp [eq] at e
    have ny : y ≠ 0 := by intro eq; simp [eq] at e
    exact ⟨bit (one_hot h.1 nx) e.1 e'.1, bit (one_hot h.2 ny) e.2 e'.2⟩
  | _ :: _ :: _ => simp [small] at h

inductive Script where
  | finish
  | test (x y : Nat) (z o t : Script)

def interpret : (k : Nat) → Script → Plan k
  | 0, _ => .done
  | k+1, .finish => .ask (masks 0 0) (fun _ => interpret k .finish)
  | k+1, .test x y z o t => .ask (masks x y)
      (fun | .zero => interpret k z | .one => interpret k o | .two => interpret k t)

def check : Nat → Script → Family → Bool
  | 0, _, s | _+1, .finish, s => small s
  | k+1, .test x y z o t, s =>
    check k z (update x y .zero s) &&
    check k o (update x y .one s) &&
    check k t (update x y .two s)

theorem check_sound {k t s} (h : check k t s = true) :
    Separates (interpret k t) (Covers s) := by
  induction k generalizing t s with
  | zero => exact small_sound (by simpa [check] using h) _
  | succ k ih =>
    cases t with
    | finish => exact small_sound (by simpa [check] using h) _
    | test x y z o t =>
      simp only [check, Bool.and_eq_true] at h
      rw [interpret]
      apply ask_iff.mpr
      intro r i j i' j' e e' eq
      cases r
      · exact ih h.1.1 (update_keeps e) (update_keeps e') eq
      · exact ih h.1.2 (update_keeps e) (update_keeps e') eq
      · exact ih h.2 (update_keeps e) (update_keeps e') eq

def full (a b : Nat) : Family := [(2^a-1, 2^b-1)]

theorem verified {k t a b} (h : check k t (full a b) = true) :
    Separates (interpret k t) (Grid a b) := by
  have same : Covers (full a b) = Grid a b := by
    funext i j
    simp [Covers, full, InBox, Grid]
  rw [← same]
  exact check_sound h


-- Independent kernel reductions below a short prefix keep peak memory low.
theorem join {k : Nat} {x y z o t s}
    (hz : check k z (update x y .zero s) = true)
    (ho : check k o (update x y .one s) = true)
    (ht : check k t (update x y .two s) = true) :
    check (k+1) (.test x y z o t) s = true := by
  simp only [check,hz,ho,ht,Bool.and_self]

/-! A small directed checker. It makes no symmetry or cache assumptions.
    The search depth is separate from the number of tests left. Returning
    false makes no assertion. We use it on the single-shape base catalogue. -/
def allCuts (r : Shape) : List Cut :=
  (List.range (r.1+1)).flatMap fun i =>
    (List.range (r.2+1)).map fun j => ⟨i,r.1-i,j,r.2-j⟩

theorem allCuts_complete (c : Cut) : c ∈ allCuts c.parent := by
  obtain ⟨i,u,j,v⟩ := c
  apply List.mem_flatMap.mpr
  refine ⟨i, List.mem_range.mpr (by simp [Cut.parent]; omega), List.mem_map.mpr ?_⟩
  exact ⟨j, List.mem_range.mpr (by simp [Cut.parent]; omega), by simp [Cut.parent]⟩

def joint : State → List (List Cut)
  | [] => [[]]
  | r::s => (allCuts r).flatMap fun c => (joint s).map (c :: ·)

theorem joint_complete (cs : List Cut) : cs ∈ joint (cs.map Cut.parent) := by
  induction cs with
  | nil => simp [joint]
  | cons c cs ih =>
    rw [List.map_cons,joint]
    exact List.mem_flatMap.mpr ⟨_,allCuts_complete c,List.mem_map.mpr ⟨_,ih,rfl⟩⟩

def tooLarge (k : Nat) (G : State) : Bool :=
  decide (3^k < total area G) || G.any (fun r => limit k < area r)

theorem tooLarge_sound {k G} (h : tooLarge k G = true) : ¬ Fits k G := by
  intro f
  simp only [tooLarge,Bool.or_eq_true,decide_eq_true_eq,List.any_eq_true] at h
  rcases h with h | ⟨r,p,t⟩
  · exact Nat.not_lt_of_le f.capacity h
  · exact Nat.not_lt_of_le (f.component p).rectangle t

def reject : Nat → Nat → State → Bool
  | 0, k, s => tooLarge k s
  | _+1, 0, s => tooLarge 0 s
  | d+1, k+1, s => tooLarge (k+1) s || (joint s).all fun cs =>
      reject d k (child cs .zero) || reject d k (child cs .two) ||
      reject d k (child cs .one)

theorem reject_sound {d k G} (h : reject d k G = true) : ¬ Fits k G := by
  induction d generalizing k G with
  | zero => exact tooLarge_sound (by simpa [reject] using h)
  | succ d ih =>
    cases k with
    | zero => exact tooLarge_sound (by simpa [reject] using h)
    | succ k =>
      rw [reject,Bool.or_eq_true] at h
      rcases h with h | h
      · exact tooLarge_sound h
      · apply refute
        intro cs e
        subst G
        have w := List.all_eq_true.mp h cs (joint_complete cs)
        simp only [Bool.or_eq_true] at w
        rcases w with (z|t)|o
        · exact ⟨.zero,ih z⟩
        · exact ⟨.two,ih t⟩
        · exact ⟨.one,ih o⟩

theorem no63 : ¬ Can 3 6 3 := fun h =>
  reject_sound (by decide +kernel : reject 2 3 [(6,3)] = true) h.fits
theorem no82 : ¬ Can 3 8 2 := fun h =>
  reject_sound (by decide +kernel : reject 2 3 [(8,2)] = true) h.fits

-- Four short labelled witnesses suffice by restriction.
private def lastQuery (x y : Nat) : Script := .test x y .finish .finish .finish

def tree44 : Script := .test 1 3
  (.test 2 4 (lastQuery 4 0) (lastQuery 6 8) .finish)
  (.test 3 13 (lastQuery 4 0) (lastQuery 6 2) (lastQuery 1 4))
  (.test 1 0 .finish (lastQuery 1 1) .finish)

def tree53 : Script := .test 3 1
  (.test 4 2 (lastQuery 8 0) (lastQuery 12 4) .finish)
  (.test 5 2 (lastQuery 10 4) (lastQuery 1 5) .finish)
  (lastQuery 1 0)

def tree72 : Script := .test 7 1
  (.test 24 0 (lastQuery 32 0) (lastQuery 8 0) .finish)
  (.test 25 1 (lastQuery 2 0) (lastQuery 33 2) (lastQuery 8 0))
  (.test 1 0 (lastQuery 2 0) .finish .finish)

def tree81 : Script := .test 15 0
  (.test 48 0 (lastQuery 64 0) (lastQuery 16 0) .finish)
  (.test 3 0 (lastQuery 4 0) (lastQuery 1 0) .finish)
  .finish

theorem yes44 : Can 3 4 4 :=
  ⟨_, verified (by decide +kernel : check 3 tree44 (full 4 4) = true)⟩
theorem yes53 : Can 3 5 3 :=
  ⟨_, verified (by decide +kernel : check 3 tree53 (full 5 3) = true)⟩
theorem yes72 : Can 3 7 2 :=
  ⟨_, verified (by decide +kernel : check 3 tree72 (full 7 2) = true)⟩
theorem yes81 : Can 3 8 1 :=
  ⟨_, verified (by decide +kernel : check 3 tree81 (full 8 1) = true)⟩

-- These are precisely the shapes of the 18 entries of each base direction.
def basis : State :=
  ((List.range 9).flatMap fun n =>
    (List.range' 1 n).map fun m => (n,m)).filter fun r =>
      decide ((r.1 ≤ 8 ∧ r.2 ≤ 1) ∨ (r.1 ≤ 7 ∧ r.2 ≤ 2) ∨
              (r.1 ≤ 5 ∧ r.2 ≤ 3) ∨ (r.1 ≤ 4 ∧ r.2 ≤ 4))

theorem basis_order : basis = [(1,1),(2,1),(2,2),(3,1),(3,2),(3,3),(4,1),(4,2),(4,3),
  (4,4),(5,1),(5,2),(5,3),(6,1),(6,2),(7,1),(7,2),(8,1)] := by decide +kernel

theorem three_iff {n m} (p : 0 < m) (s : m ≤ n) : Can 3 n m ↔ (n,m) ∈ basis := by
  simp only [basis,List.mem_filter,decide_eq_true_eq]
  constructor
  · intro h
    have a : n ≤ 8 := h.sides.1 p
    refine ⟨List.mem_flatMap.mpr ⟨n, List.mem_range.mpr (by omega),
        List.mem_map.mpr ⟨m,List.mem_range'_1.mpr (by omega),rfl⟩⟩, ?_⟩
    have b : 8 ≤ n → 2 ≤ m → False := fun hn hm => no82 (h.shrink hn hm)
    have c : 6 ≤ n → 3 ≤ m → False := fun hn hm => no63 (h.shrink hn hm)
    have d : 5 ≤ n → 4 ≤ m → False := fun hn hm =>
      (by decide : ¬ 5*4 ≤ limit 3) (h.shrink hn hm).rectangle
    by_cases m1 : m ≤ 1
    · exact Or.inl ⟨a,m1⟩
    apply Or.inr
    have n7 : n ≤ 7 := Nat.le_of_not_gt (fun e => b e (Nat.lt_of_not_le m1))
    by_cases m2 : m ≤ 2
    · exact Or.inl ⟨n7,m2⟩
    apply Or.inr
    have n5 : n ≤ 5 := Nat.le_of_not_gt (fun e => c e (Nat.lt_of_not_le m2))
    by_cases m3 : m ≤ 3
    · exact Or.inl ⟨n5,m3⟩
    have n4 : n ≤ 4 := Nat.le_of_not_gt (fun e => d e (Nat.lt_of_not_le m3))
    exact Or.inr ⟨n4,Nat.le_trans s n4⟩
  · rintro ⟨_,h|h|h|h⟩
    · exact yes81.shrink h.1 h.2
    · exact yes72.shrink h.1 h.2
    · exact yes53.shrink h.1 h.2
    · exact yes44.shrink h.1 h.2

-- Even without the numerical certificate the rectangular inequality
-- cuts the 4,650 first representatives down to 1,658.
theorem area_gate {c : Cut} (hc : c.parent = (99,92)) (u : c.u ≤ c.i) (g : Good 8 [c]) :
    (c.i,c.j) ∈ rows 92 50 (areaRows 99) :=
  eligible (a:=99) (b:=92) (ms:=areaRows 99)
    (overLimit_sound (by decide +kernel)) hc u g

theorem area_count : (rows 92 50 (areaRows 99)).length = 1658 := by
  rw [row_count]
  decide +kernel

-- For i = 50, 51, ... the surviving interval is [92-m, m].
-- These are data for a conditional reduction, not negative theorems.
def maxima : List Nat := [61,60,59,58,57,56,56,54,53,52,51,50,49,49,48,47,46]
def singles := blockers 92 50 maxima
def candidates := rows 92 50 maxima

theorem single_count : singles.length = 18 := by decide +kernel
theorem candidate_count : candidates.length = 265 := by
  unfold candidates
  rw [row_count]
  decide +kernel
theorem candidate_unique : candidates.Nodup := rows_nodup ..

theorem no_nine_if (first : Excluded 8 singles) (second : PairLoss 7 99 92 candidates) :
    ¬ Can 9 99 92 :=
  boundary_reduction (ms:=maxima) first second

/- This elaborator builds only a closed Script constructor term, never a proof.
   Leading zeros in histories are significant. Missing subtrees stop early. -/
open Lean Elab Term in
private def hexMask (s : String) : TermElabM Nat := do
  if s.isEmpty then throwError "empty mask"
  let mut n := 0
  for c in s.toList do
    let d ← if c.isDigit then pure (c.toNat - 48)
      else if 'a' ≤ c && c ≤ 'f' then pure (c.toNat - 87)
      else throwError "invalid hexadecimal mask"
    n := 16*n + d
  return n

open Lean Elab Term in
elab "readMasks " path:str a:num b:num k:num : term => do
  let data ← IO.FS.readFile path.getString
  let mut tab : Std.HashMap String (Nat × Nat) := {}
  for line in data.splitOn "\n" do
    if line.trim.isEmpty then continue
    let [p,x,y] := line.trim.splitOn " " | throwError "invalid row"
    let h := if p == "-" then "" else p
    if h.length ≥ k.getNat || !h.toList.all (fun c => "012".toList.contains c) ||
       tab.contains h then throwError "bad history {p}"
    let i ← hexMask x
    let j ← hexMask y
    if i ≥ 2^a.getNat || j ≥ 2^b.getNat then throwError "mask exceeds shore"
    tab := tab.insert h (i,j)
  for (h,_) in tab do
    if !h.isEmpty && !tab.contains (h.dropRight 1) then
      throwError "missing parent for {h}"
  let rec build (h : String) : Nat → Expr
    | 0 => mkConst ``Script.finish
    | d+1 =>
      match tab[h]? with
      | none => mkConst ``Script.finish
      | some (x,y) => mkApp5 (mkConst ``Script.test) (mkRawNatLit x) (mkRawNatLit y)
          (build (h ++ "0") d) (build (h ++ "1") d) (build (h ++ "2") d)
  return build "" k.getNat

/-- When A is known, query the bits of B from high to low. -/
def binary : (k : Nat) → Plan k
  | 0 => .done
  | k+1 => .ask ⟨fun _ => false,fun j => j.testBit k⟩ (fun _ => binary k)

theorem binary_bits {k i j a b} (h : (binary k).trace i j = (binary k).trace a b) :
    ∀ m < k, j.testBit m = b.testBit m := by
  induction k with
  | zero => intro m hm; omega
  | succ k ih =>
    simp only [binary,Plan.trace,List.cons.injEq,Query.read] at h
    intro m hm
    by_cases e : m = k
    · subst m
      cases x : j.testBit k <;> cases y : b.testBit k <;> simp [x,y,tally] at h ⊢
    · exact ih h.2 m (by omega)

theorem binary_right {i j a b} (hj : j < 92) (hb : b < 92)
    (h : (binary 7).trace i j = (binary 7).trace a b) : j = b := by
  apply Nat.eq_of_testBit_eq
  intro m
  by_cases e : m < 7
  · exact binary_bits h m e
  · have p : 2^7 ≤ 2^m := Nat.pow_le_pow_right (by decide) (by omega)
    rw [Nat.testBit_lt_two_pow (show j < 2^m by omega),
        Nat.testBit_lt_two_pow (show b < 2^m by omega)]

-- The two pure branches adapt F. Karpelevitch's CC BY 4.0 witness.
-- See FORMAL.md and the attribution in README.md.
set_option maxHeartbeats 30000000 in
def strategy : Script := readMasks "strategy.txt" 98 92 9

set_option maxHeartbeats 30000000 in
theorem strategy_ok : check 9 strategy (full 98 92) = true := by
  apply join <;> apply join <;> apply join <;> decide +kernel

theorem strategy_separates : Separates (interpret 9 strategy) (Grid 98 92) :=
  verified strategy_ok

theorem exact98 : Exact 9 98 92 :=
  exact_succ ⟨_,strategy_separates⟩ fun h => (by decide : ¬ 98*92 ≤ 3^8) h.capacity

def extra : Query := ⟨fun i => decide (i = 98),fun _ => false⟩

theorem add_one (w : Can 9 98 92) : Can 10 99 92 := by
  refine first_test.mpr ⟨extra,?_⟩
  intro r
  cases r with
  | zero =>
    apply Searchable.restrict w
    intro i j h
    simp [branch,Grid,extra,Query.read,tally] at h ⊢
    by_cases e : i = 98
    · simp [e] at h
    · omega
  | one =>
    apply Searchable.pad (k := 7) _ (by decide)
    refine ⟨binary 7,?_⟩
    intro i j a b x y eq
    refine ⟨?_,binary_right x.1.2 y.1.2 eq⟩
    have one : ∀ z, extra.read z 0 = .one → z = 98 := by
      intro z hz
      by_cases u : z = 98
      · exact u
      · simp [extra,Query.read,u,tally] at hz
    exact (one i x.2).trans (one a y.2).symm
  | two =>
    obtain ⟨t,_⟩ := w
    refine ⟨t,?_⟩
    intro i j a b x _ _
    have h := x.2
    by_cases u : i = 98 <;> simp [extra,Query.read,u,tally] at h

theorem upper99 : Can 10 99 92 := add_one exact98.1

theorem no_eight99 : ¬ Can 8 99 92 := fun h => (by decide : ¬ 99*92 ≤ 3^8) h.capacity

theorem result_if (first : Excluded 8 singles) (second : PairLoss 7 99 92 candidates) :
    Exact 10 99 92 ∧ Boundary 9 92 98 :=
  ⟨exact_succ upper99 (no_nine_if first second),
   endpoint (by decide) exact98.1 (no_nine_if first second)⟩

#print axioms count_eq
#print axioms first_test
#print axioms Fits.step
#print axioms Can.sides
#print axioms base_bound
#print axioms normalize
#print axioms lift_column
#print axioms excess_limit
#print axioms reject_sound
#print axioms basis_order
#print axioms three_iff
#print axioms area_gate
#print axioms area_count
#print axioms candidate_count
#print axioms candidate_unique
#print axioms no_nine_if
#print axioms strategy_ok
#print axioms strategy_separates
#print axioms exact98
#print axioms no_eight99
#print axioms upper99
#print axioms result_if

end QGT

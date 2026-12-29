import Boundaries

/-! Coverage by a smaller forest. Vertices may be shared in an embedding.
    Reversing one component therefore requires a new labelled model. -/
namespace QGT.Routes

def twist {k} : Plan k → Plan k
  | .done => .done
  | .ask q f => .ask
      ⟨fun i => if i%2 = 0 then q.left (i/2) else q.right (i/2),
       fun j => if j%2 = 0 then q.right (j/2) else q.left (j/2)⟩
      (fun r => twist (f r))

theorem evenTrace {k} (t : Plan k) (i j : Nat) :
    (twist t).trace (2*i) (2*j) = t.trace i j := by
  induction t with
  | done => rfl
  | ask q f ih => simp [twist,Plan.trace,Query.read,ih]

theorem swapTally (a b : Bool) : tally a b = tally b a := by
  cases a <;> cases b <;> rfl

theorem oddTrace {k} (t : Plan k) (i j : Nat) :
    (twist t).trace (2*j+1) (2*i+1) = t.trace i j := by
  induction t with
  | done => rfl
  | ask q f ih =>
    simp only [twist,Plan.trace,Query.read,show (2*j+1)%2 ≠ 0 by omega,
      show (2*i+1)%2 ≠ 0 by omega, if_false, show (2*j+1)/2 = j by omega,
      show (2*i+1)/2 = i by omega,swapTally (q.right j),ih]

def double (i : Nat) := 2*i
def oddTag (i : Nat) := 2*i+1
def evenEdges (E : Edges) : Edges :=
  fun x y => ∃ i j, x=2*i ∧ y=2*j ∧ E i j

theorem doubleEdges {S E} (e : Embeds S E) : Embeds S (evenEdges E) := by
  induction e with
  | nil => exact .nil
  | @cons S E A B ha hb sub _ ih =>
    have inj : ∀ ⦃i j⦄, double i = double j → i = j := by unfold double; intros; omega
    have e : Embeds (((A.map double).length,(B.map double).length)::S) (evenEdges E) := by
      refine .cons (A.map double) (B.map double) (ha.map _ (fun _ _ h e => h (inj e))) (hb.map _ (fun _ _ h e => h (inj e))) ?_ ?_
      · intro x y a b
        obtain ⟨i,hi,rfl⟩ := List.mem_map.mp a
        obtain ⟨j,hj,rfl⟩ := List.mem_map.mp b
        exact ⟨i,j,rfl,rfl,sub hi hj⟩
      · apply ih.mono
        rintro x y ⟨i,j,rfl,rfl,h,d⟩
        refine ⟨⟨i,j,rfl,rfl,h⟩,?_⟩
        rintro ⟨a,b⟩
        obtain ⟨u,pu,hu⟩ := List.mem_map.mp a
        obtain ⟨v,pv,hv⟩ := List.mem_map.mp b
        have h₁ : u=i := inj hu
        have h₂ : v=j := inj hv
        exact d ⟨h₁ ▸ pu,h₂ ▸ pv⟩
    simpa using e

theorem reverseHead {a b : Nat} {k G} (h : Fits k ((a,b)::G)) :
    Fits k ((b,a)::G) := by
  obtain ⟨E,e,t,good⟩ := h
  cases e with
  | cons A B ha hb sub rest =>
    let F : Edges := fun x y => evenEdges (outside E A B) x y ∨
      ∃ i j, x=2*j+1 ∧ y=2*i+1 ∧ i∈A ∧ j∈B
    refine ⟨F,?_,twist t,?_⟩
    · have inj : ∀ ⦃i j⦄, oddTag i = oddTag j → i=j := by unfold oddTag; intros; omega
      have e : Embeds (((B.map oddTag).length,(A.map oddTag).length)::G) F := by
        refine .cons (B.map oddTag) (A.map oddTag) (hb.map _ (fun _ _ h e => h (inj e))) (ha.map _ (fun _ _ h e => h (inj e))) ?_ ?_
        · intro x y hx hy
          obtain ⟨j,hj,rfl⟩ := List.mem_map.mp hx
          obtain ⟨i,hi,rfl⟩ := List.mem_map.mp hy
          exact Or.inr ⟨i,j,rfl,rfl,hi,hj⟩
        · apply (doubleEdges rest).mono
          intro x y hx
          refine ⟨Or.inl hx,?_⟩
          obtain ⟨i,j,rfl,rfl,_⟩ := hx
          rintro ⟨p,_⟩
          obtain ⟨z,_,hz⟩ := List.mem_map.mp p
          unfold oddTag at hz
          omega
      simpa using e
    · intro x y u v e₁ e₂ eq
      rcases e₁ with ⟨i,j,rfl,rfl,h,d⟩|⟨i,j,rfl,rfl,a,b⟩ <;>
        rcases e₂ with ⟨l,m,rfl,rfl,h',d'⟩|⟨l,m,rfl,rfl,a',b'⟩ <;>
        simp only [evenTrace,oddTrace] at eq
      · obtain ⟨rfl,rfl⟩ := good h h' eq
        exact ⟨rfl,rfl⟩
      · obtain ⟨rfl,rfl⟩ := good h (sub a' b') eq
        exact False.elim (d ⟨a',b'⟩)
      · obtain ⟨rfl,rfl⟩ := good (sub a b) h' eq
        exact False.elim (d' ⟨a,b⟩)
      · obtain ⟨rfl,rfl⟩ := good (sub a b) (sub a' b') eq
        exact ⟨rfl,rfl⟩

theorem takeHead {a b c d k G} (h : Fits k ((a,b)::G)) (p : c ≤ a) (q : d ≤ b) :
    Fits k ((c,d)::G) := by
  obtain ⟨E,e,t⟩ := h
  refine ⟨E,?_,t⟩
  cases e with
  | cons A B ha hb sub rest =>
    have h : Embeds (((A.take c).length,(B.take d).length)::G) E := by
      refine .cons (A.take c) (B.take d) (ha.take) (hb.take) ?_ ?_
      · exact fun _ _ i j => sub (List.mem_of_mem_take i) (List.mem_of_mem_take j)
      · exact rest.mono fun _ _ e => ⟨e.1,fun z => e.2
          ⟨List.mem_of_mem_take z.1,List.mem_of_mem_take z.2⟩⟩
    simpa [List.length_take,Nat.min_eq_left p,Nat.min_eq_left q] using h

def below : State → State → Bool
  | [], [] => true
  | a::s,b::t => (a.1 ≤ b.1 && a.2 ≤ b.2) && below s t
  | _,_ => false

theorem below_ok {k s t} (p : below s t = true) (h : Fits k t) : Fits k s := by
  suffices lift : ∀ u, Fits k (t ++ u) → Fits k (s ++ u) by
    simpa using lift [] (by simpa using h)
  clear h
  induction s generalizing t with
  | nil => cases t <;> simp_all [below]
  | cons a s ih =>
    cases t with
    | nil => simp [below] at p
    | cons b t =>
      simp only [below,Bool.and_eq_true,decide_eq_true_eq] at p
      intro u f
      have m := takeHead (G:=t++u) f p.1.1 p.1.2
      have y := ih p.2 (a::u) (m.perm (List.perm_middle.symm))
      exact y.perm List.perm_middle

def canon (a : Shape) : Shape := (max a.1 a.2,min a.1 a.2)

theorem canon_ok {k s} (h : Fits k s) : Fits k (s.map canon) := by
  suffices lift : ∀ u, Fits k (s++u) → Fits k (s.map canon++u) by
    simpa using lift [] (by simpa using h)
  clear h
  induction s with
  | nil => exact fun _ p => p
  | cons a s ih =>
    intro u f
    have m : Fits k (canon a::(s++u)) := by
      rcases Nat.le_total a.1 a.2 with d | d
      · simpa only [canon,Nat.max_eq_right d,Nat.min_eq_left d] using
          reverseHead (a:=a.1) (b:=a.2) (G:=s++u) f
      · simpa only [canon,Nat.max_eq_left d,Nat.min_eq_right d] using f
    exact (ih (canon a::u) (m.perm List.perm_middle.symm)).perm List.perm_middle

def strip (s : State) : State :=
  ((s.filter (fun r => area r > 1)).map canon).mergeSort (fun a b =>
    decide (128*a.1+a.2 ≥ 128*b.1+b.2))

theorem strip_ok {k s} (h : Fits k s) : Fits k (strip s) :=
  (canon_ok (h.sublist List.filter_sublist)).perm (List.mergeSort_perm _ _).symm

/-- Prices may also be combined into the three budgets of a split. -/
structure Fee (k : Nat) where
  limit : Nat
  weight : Price
  valid : Valid k limit weight

def mass (k) : Fee k := ⟨3^k,area,by intro s h; exact h.capacity⟩

theorem sum_scale (p : Price) (a : Nat) (s : State) :
    total (fun r => a * p r) s = a * total p s := by
  induction s with
  | nil => simp [total]
  | cons r s ih => simp [total,Nat.mul_add] at ih ⊢; exact ih

theorem sum_plus (p q : Price) (s : State) :
    total (fun r => p r + q r) s = total p s + total q s := by
  induction s with
  | nil => simp [total]
  | cons r s ih =>
    simp [total] at ih ⊢
    omega

def Fee.scale {k} (a : Nat) (p : Fee k) : Fee k :=
  ⟨a * p.limit,fun r => a * p.weight r,by
    intro s h
    rw [sum_scale]
    exact Nat.mul_le_mul_left _ (p.valid h)⟩

def Fee.plus {k} (p q : Fee k) : Fee k :=
  ⟨p.limit + q.limit,fun r => p.weight r + q.weight r,by
    intro s h
    rw [sum_plus]
    exact Nat.add_le_add (p.valid h) (q.valid h)⟩

/-- A failed test proves impossibility. A false flag gives no information. -/
def Sound (k : Nat) (flag : State → Bool) := ∀ ⦃s⦄, flag s = true → ¬ Fits k s

def overload {k} (prices : List (Fee k)) (s : State) : Bool :=
  tooLarge k s || prices.any fun p => total p.weight s > p.limit

theorem overload_ok {k} (ps : List (Fee k)) : Sound k (overload ps) := by
  intro s h f
  rcases Bool.or_eq_true_iff.mp h with big | high
  · exact tooLarge_sound big f
  · obtain ⟨p,_,bad⟩ := List.any_eq_true.mp high
    exact Nat.not_lt_of_ge (p.valid f) (of_decide_eq_true bad)

def coverNode (q s : State) : Bool :=
  below q (strip s) || s.any fun r => below q [canon r]

theorem coverNode_ok {s q k} (e : coverNode q s = true) (f : Fits k s) : Fits k q := by
  rcases Bool.or_eq_true_iff.mp e with many | single
  · exact below_ok many (strip_ok f)
  · obtain ⟨r,hr,h⟩ := List.any_eq_true.mp single
    exact below_ok h (canon_ok (f.component hr).fits)

/-- A hint can disable the lookup, never prove a branch on its own.
    Single rectangles from the same page are also available by restriction. -/
def route {k} (prices : List (Fee k)) (states avoid : List State) (s : State) : Bool :=
  overload prices s || (!(avoid.any (below (strip s))) && states.any (fun q => coverNode q s))

theorem route_ok {k} (ps : List (Fee k)) {states : List State}
    (h : ∀ q ∈ states, ¬ Fits k q) (avoid) : Sound k (route ps states avoid) := by
  intro s p f
  rcases Bool.or_eq_true_iff.mp p with fast | cached
  · exact overload_ok ps fast f
  · obtain ⟨q,hq,hit⟩ := List.any_eq_true.mp (Bool.and_eq_true_iff.mp cached).2
    exact h q hq (coverNode_ok hit f)

/-! Join two partial lists of cuts under three integer budgets.
    The first pure coordinate corresponds to reply two. -/
structure Panel (k : Nat) where
  pure : Fee k
  mixed : Fee k

structure Cost where
  a : Nat
  b : Nat
  x : Nat

def Cost.sum (p : Cost) := p.a + p.b + p.x

def Panel.cap {k} (p : Panel k) : Cost := ⟨p.pure.limit,p.pure.limit,p.mixed.limit⟩

abbrev Chunk := List Cut

def price {k} (p : Panel k) (l : Chunk) : Cost :=
  ⟨total p.pure.weight (child l .two),total p.pure.weight (child l .zero),
   total p.mixed.weight (child l .one)⟩

def Within (c l r : Cost) : Prop :=
  l.a+r.a ≤ c.a ∧ l.b+r.b ≤ c.b ∧ l.x+r.x ≤ c.x

theorem child_append (w : Price) (l r : Chunk) (i : Reply) :
    total w (child (l++r) i) = total w (child l i) + total w (child r i) := by
  simp [child,total,List.flatMap_append]

theorem within_ok {k} (p : Panel k) {l r} (h : Good k (l++r)) :
    Within p.cap (price p l) (price p r) := by
  have a := p.pure.valid (h .two)
  have b := p.pure.valid (h .zero)
  have x := p.mixed.valid (h .one)
  rw [child_append] at a b x
  exact ⟨a,b,x⟩

/-- The sum of the independent lower bounds is m+n.
    Both local excesses and the unused first budget are at most the slack. -/
theorem slack {c l r m n} (h : Within c l r) (hl : m ≤ l.sum) (hr : n ≤ r.sum) :
    l.sum - m ≤ c.sum - (m+n) ∧ r.sum - n ≤ c.sum - (m+n) ∧
    c.a - l.a - (c.sum - (m+n)) ≤ r.a := by
  unfold Within at h
  unfold Cost.sum at *
  omega

/-- For any tree layout, the second coordinate only needs a lower bound.
    Inactive leaves contribute an infeasible sentinel in the third coordinate. -/
inductive Tree where
  | empty
  | tip (r : Chunk)
  | fork (t u : Tree)

def Tree.rows : Tree → List Chunk
  | .empty => []
  | .tip r => [r]
  | .fork t u => t.rows ++ u.rows

def Tree.minAt (f : Chunk → Nat) : Tree → Nat
  | .empty => 0
  | .tip r => f r
  | .fork t u => min (t.minAt f) (u.minAt f)

theorem Tree.bound (f : Chunk → Nat) {r t} (hr : r ∈ Tree.rows t) :
    t.minAt f ≤ f r := by
  induction t with
  | empty => simp [rows] at hr
  | tip q => simp [rows] at hr; subst r; exact Nat.le_refl _
  | fork t u it iu =>
    rcases List.mem_append.mp hr with h | h
    · exact Nat.le_trans (Nat.min_le_left _ _) (it h)
    · exact Nat.le_trans (Nat.min_le_right _ _) (iu h)

def active (c l y : Cost) := if l.a + y.a ≤ c.a then y.x else c.x+1

def hits (w : Chunk → Cost) (c l : Cost) (t : Tree) : Bool :=
  decide (l.b + t.minAt (fun r => (w r).b) ≤ c.b ∧
          l.x + t.minAt (fun r => active c l (w r)) ≤ c.x)

theorem hit_of_within {w : Chunk → Cost} {c l r t} (hr : r ∈ Tree.rows t)
    (good : Within c l (w r)) : hits w c l t = true := by
  apply decide_eq_true
  have b := Tree.bound (fun r => (w r).b) hr
  have x := Tree.bound (fun r => active c l (w r)) hr
  simp only [active,if_pos good.1] at x
  exact ⟨Nat.le_trans (Nat.add_le_add_left b _) good.2.1,
         Nat.le_trans (Nat.add_le_add_left x _) good.2.2⟩

def scan (w : Chunk → Cost) (c l : Cost) (test : Chunk → Bool) : Tree → Bool
  | .empty => true
  | .tip r => !hits w c l (.tip r) || test r
  | .fork a b => !hits w c l (.fork a b) ||
      (scan w c l test a && scan w c l test b)

theorem scan_ok {w c l test t r} (m : r ∈ Tree.rows t)
    (budget : Within c l (w r)) (h : scan w c l test t = true) :
    test r = true := by
  induction t with
  | empty => simp [Tree.rows] at m
  | tip q =>
    have e := hit_of_within m budget
    simp only [Tree.rows,List.mem_singleton] at m
    subst r
    simpa [scan,e] using h
  | fork a b ia ib =>
    have e := hit_of_within m budget
    simp [scan,e] at h
    rcases List.mem_append.mp m with p | p
    · exact ia p h.1
    · exact ib p h.2

def leaves : List Chunk → Tree
  | [] => .empty
  | r::rs => .fork (.tip r) (leaves rs)

theorem leaves_rows (s : List Chunk) : (leaves s).rows = s := by
  induction s with
  | nil => rfl
  | cons a s ih => simp [leaves,Tree.rows,ih]

def arrange : Nat → List Chunk → Tree
  | 0,s => leaves s
  | n+1,s =>
    if s.length ≤ 1 then leaves s
    else .fork (arrange n (s.take (s.length/2))) (arrange n (s.drop (s.length/2)))

theorem arrange_rows (n) (s : List Chunk) : (arrange n s).rows = s := by
  induction n generalizing s with
  | zero => exact leaves_rows s
  | succ n ih =>
    rw [arrange]
    split
    · exact leaves_rows s
    · simp only [Tree.rows,ih,List.take_append_drop]

def layout (s : List Chunk) := arrange s.length s

theorem layout_rows (s : List Chunk) : (layout s).rows = s := arrange_rows _ _

/-! Only lower pages may justify a child. Each page can contain both
    singleton exclusions and the minimal mixed states selected for replay. -/
def fails (flag : State → Bool) (cs : Chunk) : Bool :=
  [Reply.two,.zero,.one].any fun i => flag (child cs i)

theorem fails_bad {k flag cs} (f : Sound k flag) (h : fails flag cs = true) :
    ¬ Good k cs := by
  obtain ⟨r,_,bad⟩ := List.any_eq_true.mp h
  exact fun g => f bad (g r)

def choices (flag : State → Bool) (s : State) : List Chunk :=
  (joint s).filter fun cs => !(fails flag cs)

theorem choices_mem {k flag l r} (f : Sound k flag) (g : Good k (l++r)) :
    l ∈ choices flag (l.map Cut.parent) ∧ r ∈ choices flag (r.map Cut.parent) := by
  constructor
  · refine List.mem_filter.mpr ⟨joint_complete _,?_⟩
    rw [Bool.not_eq_true', ← Bool.not_eq_true]
    intro h
    apply fails_bad f h
    intro i
    apply (g i).sublist
    simp only [child,List.flatMap_append]
    exact List.sublist_append_left _ _
  · refine List.mem_filter.mpr ⟨joint_complete _,?_⟩
    rw [Bool.not_eq_true', ← Bool.not_eq_true]
    intro h
    apply fails_bad f h
    intro i
    apply (g i).sublist
    simp only [child,List.flatMap_append]
    exact List.sublist_append_right _ _

def inspect {k} (p : Panel k) (flag : State → Bool) (s : State) : Bool :=
  let cut := s.length / 2
  let t := layout (choices flag (s.drop cut))
  (choices flag (s.take cut)).all fun l =>
    scan (price p) p.cap (price p l) (fun r => fails flag (l++r)) t

theorem inspect_bad {k flag} (f : Sound k flag) (p : Panel k) {s cs}
    (h : inspect p flag s = true) (e : List.map Cut.parent cs = s) :
    ¬ Good k cs := by
  intro good
  let i := s.length / 2
  let l := cs.take i
  let r := cs.drop i
  have parts : l++r = cs := List.take_append_drop _ _
  have g : Good k (l++r) := parts.symm ▸ good
  obtain ⟨left,right⟩ := choices_mem f g
  have lm : l.map Cut.parent = s.take i := by simp [l,List.map_take,e]
  have rm : r.map Cut.parent = s.drop i := by simp [r,List.map_drop,e]
  rw [lm] at left
  rw [rm] at right
  have line := List.all_eq_true.mp h l left
  have member : r ∈ (layout (choices flag (s.drop i))).rows := by
    rwa [layout_rows]
  exact fails_bad f (scan_ok (test := fun z => fails flag (l++z)) member (within_ok p g) line) g

theorem inspect_ok {k flag} (f : Sound k flag) (p : Panel k) {s}
    (h : inspect p flag s = true) : ¬ Fits (k+1) s := by
  intro z
  obtain ⟨cs,e,g⟩ := z.step
  exact inspect_bad f p h e g

/-! A finite starting catalogue. Enumerate multisets of allowed shapes by
    taking one copy or discarding that type. A cut prefix that violates
    the preceding catalogue cannot be extended to a successful choice. -/
theorem total_perm {s t : State} (w : Price) (e : s.Perm t) : total w s = total w t := by
  induction e with
  | nil => rfl
  | cons _ _ ih => simp only [total_cons,ih]
  | swap => simp only [total_cons]; omega
  | trans _ _ a b => exact a.trans b

def pack (low : State → Bool) (pre : Chunk) : State → Bool
  | [] => fails low pre
  | r::s => fails low pre || (allCuts r).all fun c => pack low (pre++[c]) s

theorem pack_ok {k low} (f : Sound k low) {pre : Chunk} (rest : Chunk)
    (g : Good k (pre++rest)) : pack low pre (rest.map Cut.parent) = false := by
  have skip : fails low pre = false := by
    rw [← Bool.not_eq_true]
    intro e
    apply fails_bad f e
    intro r
    apply (g r).sublist
    simp only [child,List.flatMap_append]
    exact List.sublist_append_left _ _
  induction rest generalizing pre with
  | nil => exact skip
  | cons c rest ih =>
    rw [List.map_cons,pack,skip,Bool.false_or,← Bool.not_eq_true]
    intro all
    have h := List.all_eq_true.mp all c (allCuts_complete c)
    have gc : Good k (pre++[c]++rest) := by simpa using g
    have p : fails low (pre++[c]) = false := by
      rw [← Bool.not_eq_true]
      intro e
      apply fails_bad f e
      intro r
      apply (gc r).sublist
      simp only [child,List.flatMap_append]
      exact List.sublist_append_left _ _
    exact Bool.noConfusion (h.symm.trans (ih gc p))

def stop (low : State → Bool) (s : State) := pack low [] s

theorem stop_ok {k low} (f : Sound k low) : Sound (k+1) (stop low) := by
  intro s h fit
  obtain ⟨cs,rfl,g⟩ := fit.step
  have z := pack_ok f (pre:=[]) cs g
  exact Bool.noConfusion (h.symm.trans z)

def bags : Nat → State → Nat → List State
  | 0,_,_ => [[]]
  | _+1,[],_ => [[]]
  | f+1,r::rs,m =>
    bags f rs m ++
    if area r ≤ m then
      (bags f (r::rs) (m-area r)).map (r :: ·)
    else []

theorem bags_ok {k} (fuel : Nat) {s types : State} {m : Nat}
    (f : Fits k s) (budget : total area s ≤ m)
    (depth : s.length + types.length ≤ fuel) (allowed : ∀ r ∈ s, r ∈ types) :
    ∃ t ∈ bags fuel types m, s.Perm t := by
  induction fuel generalizing types s m with
  | zero =>
    have h : s = [] := List.length_eq_zero_iff.mp (by omega)
    subst s
    exact ⟨[],by simp [bags],List.Perm.refl _⟩
  | succ n ih =>
    cases types with
    | nil =>
      cases s with
      | nil => exact ⟨[],by simp [bags],List.Perm.refl _⟩
      | cons a s => exact False.elim (List.not_mem_nil (allowed a (by simp)))
    | cons r rs =>
      rw [bags]
      simp only [List.length_cons] at depth
      by_cases has : r ∈ s
      · obtain ⟨u,v,rfl⟩ := List.mem_iff_append.mp has
        have e : (u++r::v).Perm (r::(u++v)) := List.perm_middle
        have ef := f.perm e
        rw [total_perm area e,total_cons] at budget
        have d : (u++v).length + (r::rs).length ≤ n := by
          simp only [List.length_append,List.length_cons] at depth ⊢
          omega
        have allow : ∀ t ∈ u++v, t ∈ r::rs := by
          intro t ht
          exact allowed t (e.mem_iff.mpr (List.mem_cons_of_mem r ht))
        obtain ⟨z,hz,perm⟩ := ih (m:=m-area r) (ef.sublist (List.Sublist.cons r
          (List.Sublist.refl _))) (by omega) d allow
        have ep := e.trans (perm.cons r)
        refine ⟨r::z,List.mem_append.mpr (Or.inr ?_),ep⟩
        rw [if_pos (show area r ≤ m by omega)]
        exact List.mem_map.mpr ⟨z,hz,rfl⟩
      · have allow : ∀ t ∈ s, t ∈ rs := by
          intro t ht
          rcases List.mem_cons.mp (allowed t ht) with e | a
          · exact False.elim (has (e ▸ ht))
          · exact a
        obtain ⟨z,hz,perm⟩ := ih f budget (by omega) allow
        exact ⟨z,List.mem_append.mpr (Or.inl hz),perm⟩

def types3 : State := basis.reverse.filter fun r => area r > 1

def catalogue (k : Nat) (bad : State → Bool) : List State :=
  (bags (3^k+types3.length) types3 (3^k)).filter
    fun s => !(bad s)

def bare (s : State) : State := (s.filter fun r => area r > 1).map canon

theorem bare_ok {s k} (h : Fits k s) : Fits k (bare s) :=
  canon_ok (h.sublist List.filter_sublist)

theorem canon_bound (a : Shape) : area (canon a) = area a ∧ (canon a).2 ≤ (canon a).1 := by
  rcases Nat.le_total a.1 a.2 with h|h
  · simp [canon,area,Nat.max_eq_right h,Nat.min_eq_left h,h,Nat.mul_comm]
  · simp [canon,area,Nat.max_eq_left h,Nat.min_eq_right h,h]

theorem catalogue_ok {k bad} (h : Sound k bad) (d : k ≤ 3) {s} (fit : Fits k s) :
    ∃ t ∈ catalogue k bad, (bare s).Perm t := by
  have f := bare_ok fit
  have mass : ∀ r ∈ bare s, 1 < area r ∧ r.2 ≤ r.1 := by
    intro r hr
    obtain ⟨a,ha,rfl⟩ := List.mem_map.mp hr
    rw [(canon_bound a).1]
    exact ⟨of_decide_eq_true (List.mem_filter.mp ha).2,(canon_bound a).2⟩
  have len : ∀ t : State, (∀ r ∈ t, 1 < area r ∧ r.2 ≤ r.1) → t.length ≤ total area t := by
    intro t
    induction t with
    | nil => simp
    | cons r t ih =>
      intro z
      have a := (z r (by simp)).1
      have b := ih (fun u h => z u (List.mem_cons_of_mem r h))
      rw [List.length_cons,total_cons]
      omega
  have fromBags : ∀ t ∈ bags (3^k+types3.length) types3 (3^k),
      (bare s).Perm t → t ∈ catalogue k bad := by
    intro t m e
    exact List.mem_filter.mpr ⟨m,by
      rw [Bool.not_eq_true',← Bool.not_eq_true]
      exact fun p => h p (f.perm e)⟩
  suffices z : ∃ t ∈ bags (3^k+types3.length) types3 (3^k),
      (bare s).Perm t by
    obtain ⟨t,m,e⟩ := z
    exact ⟨t,fromBags t m e,e⟩
  apply bags_ok _ f f.capacity
  · exact Nat.add_le_add_right (Nat.le_trans (len _ mass) f.capacity) _
  · intro r hr
    obtain ⟨ar,le⟩ := mass r hr
    have pos : 0 < r.2 := by
      apply Classical.byContradiction
      intro e
      have eq : r.2 = 0 := by omega
      simp [area,eq] at ar
    have a : Can 3 r.1 r.2 := Searchable.pad (f.component hr) d
    exact List.mem_filter.mpr ⟨List.mem_reverse.mpr ((three_iff pos le).mp a),decide_eq_true ar⟩

def absent (k : Nat) (table : List State) (s : State) : Bool :=
  tooLarge k s || !(table.any fun t => (bare s).isPerm t)

theorem absent_ok {k bad} (h : Sound k bad) (d : k ≤ 3) :
    Sound k (absent k (catalogue k bad)) := by
  intro s z f
  rcases Bool.or_eq_true_iff.mp z with big | missing
  · exact tooLarge_sound big f
  · obtain ⟨t,p,e⟩ := catalogue_ok h d f
    rw [Bool.not_eq_true',← Bool.not_eq_true] at missing
    exact missing (List.any_eq_true.mpr ⟨t,p,List.isPerm_iff.mpr e⟩)

def table1 := catalogue 1 (stop (tooLarge 0))
def table2 := catalogue 2 (stop (absent 1 table1))

theorem tiny1 : Sound 1 (absent 1 table1) :=
  absent_ok (stop_ok (fun _ h => tooLarge_sound h)) (by decide)
theorem tiny2 : Sound 2 (absent 2 table2) := absent_ok (stop_ok tiny1) (by decide)

/-- At depth two, at most four nonunits remain. The five possible
    nonunit shapes occupy separate octal digits. A missing count
    vector suffices for refutation, independent of injectivity. -/
def digit : Shape → Nat
  | (2,1) => 1
  | (2,2) => 8
  | (3,1) => 64
  | (3,2) => 512
  | (4,1) => 4096
  | _ => 32768

def inventory := table2.map (total digit)

def indices : Array Bool :=
  Array.ofFn fun i : Fin 4161 => inventory.contains i.val

def present (n : Nat) :=
  if n < 4161 then indices[n]?.getD false else inventory.contains n

theorem present_mem {n : Nat} (h : n ∈ inventory) : present n = true := by
  by_cases a : n < 4161 <;> simp [present,a,indices,h]

def fee2 (r : Shape) := if area r > 1 then digit (canon r) else 0

theorem fee2_total (s) : total fee2 s = total digit (bare s) := by
  induction s with
  | nil => rfl
  | cons a s ih =>
    by_cases g : area a > 1 <;> simp [bare,fee2,g] at ih ⊢ <;> exact ih

theorem present_ok {s} (h : Fits 2 s) : present (total fee2 s) = true := by
  obtain ⟨t,m,e⟩ := catalogue_ok (stop_ok tiny1) (by decide) h
  rw [fee2_total,total_perm _ e]
  exact present_mem (List.mem_map.mpr ⟨t,m,rfl⟩)

/-- Each answer carries a total area and a vector of nonunit counts. -/
structure Load where
  a : Nat
  b : Nat
  x : Nat
  ca : Nat
  cb : Nat
  cx : Nat

def load (cs : Chunk) : Load :=
  ⟨total area (child cs .two),total area (child cs .zero),total area (child cs .one),
   total fee2 (child cs .two),total fee2 (child cs .zero),total fee2 (child cs .one)⟩

def Load.plus (p q : Load) : Load :=
  ⟨p.a+q.a,p.b+q.b,p.x+q.x,p.ca+q.ca,p.cb+q.cb,p.cx+q.cx⟩

def Load.pass (p : Load) : Bool :=
  p.a ≤ 9 && p.b ≤ 9 && p.x ≤ 9 && present p.ca && present p.cb && present p.cx

theorem pass_ok {cs} (h : Good 2 cs) : (load cs).pass = true := by
  simp only [load,Load.pass,Bool.and_eq_true,decide_eq_true_eq]
  exact ⟨⟨⟨⟨⟨(h .two).capacity,(h .zero).capacity⟩,(h .one).capacity⟩,
    present_ok (h .two)⟩,present_ok (h .zero)⟩,present_ok (h .one)⟩

theorem load_add (p q) : (load p).plus (load q) = load (p++q) := by
  simp only [Load.plus,load,child_append]

def moves (r : Shape) := (allCuts r).map fun c => load [c]

def run (p : Load) : List (List Load) → Bool
  | [] => !p.pass
  | a::s => !p.pass || a.all (fun v => run (p.plus v) s)

theorem run_ok {pre : Chunk} (rest : Chunk) (g : Good 2 (pre++rest)) :
    run (load pre) ((rest.map Cut.parent).map moves) = false := by
  induction rest generalizing pre with
  | nil => simp [run,pass_ok (show Good 2 pre by simpa using g)]
  | cons c cs ih =>
    have h : Good 2 pre := by
      intro r
      apply (g r).sublist
      simp only [child,List.flatMap_append]
      exact List.sublist_append_left _ _
    rw [List.map_cons,List.map_cons,run,pass_ok h,Bool.not_true,Bool.false_or,← Bool.not_eq_true]
    intro all
    have m : load [c] ∈ moves c.parent := List.mem_map.mpr ⟨c,allCuts_complete c,rfl⟩
    have z := List.all_eq_true.mp all _ m
    rw [load_add] at z
    have ok : Good 2 (pre++[c]++cs) := by simpa using g
    exact Bool.noConfusion (z.symm.trans (ih ok))

def blocked (s : State) : Bool := run (load []) (s.map moves)

theorem blocked_ok : Sound 3 blocked := by
  intro s h f
  obtain ⟨cs,rfl,g⟩ := f.step
  exact Bool.noConfusion (h.symm.trans (run_ok (pre:=[]) cs g))

def table3 := catalogue 3 blocked
theorem tiny3 : Sound 3 (absent 3 table3) := absent_ok blocked_ok (by decide)

structure Page (k : Nat) where
  prices : List (Fee k)
  budget : State → Panel k
  states : List State
  avoid : List State

def Page.lookup {k} (p : Page k) := route p.prices p.states p.avoid

def Page.proved {k} (p : Page (k+1)) (q : Page k) (low : State → Bool) :=
  p.states.all fun s => overload p.prices s || inspect (q.budget s) low s

theorem Page.checked {k} {p : Page (k+1)} {q : Page k} {low}
    (h : p.proved q low = true) (f : Sound k low) :
    ∀ s ∈ p.states, ¬ Fits (k+1) s := by
  intro s m
  rcases Bool.or_eq_true_iff.mp (List.all_eq_true.mp h s m) with fast | split
  · exact overload_ok _ fast
  · exact inspect_ok f (q.budget s) split

theorem Page.sound {k} {p : Page (k+1)} {q : Page k} {low}
    (h : p.proved q low = true) (f : Sound k low) : Sound (k+1) p.lookup :=
  route_ok _ (Page.checked h f) _

theorem Page.shortcut {k} {p : Page (k+1)} {q : Page k} {low}
    (h : p.proved q low = true) (f : Sound k low) :
    Sound (k+1) (route p.prices (p.states.filter (fun s => s.length == 1)) []) :=
  route_ok _ (fun s m => Page.checked h f s (List.mem_filter.mp m).1) _

def bottom (p : Page 4) (s : State) : Bool :=
  overload p.prices s || stop (absent 3 table3) (strip s)

theorem bottom_ok (p) : Sound 4 (bottom p) := by
  intro s h f
  rcases Bool.or_eq_true_iff.mp h with a | b
  · exact overload_ok _ a f
  · exact stop_ok tiny3 b (strip_ok f)

structure Book where
  four : Page 4
  five : Page 5
  six : Page 6
  seven : Page 7

def Book.validated (b : Book) :=
  b.five.proved b.four (bottom b.four) &&
  b.six.proved b.five b.five.lookup &&
  b.seven.proved b.six b.six.lookup

theorem Book.sound {b : Book} (h : b.validated = true) : Sound 7 b.seven.lookup := by
  simp only [Book.validated,Bool.and_eq_true] at h
  exact Page.sound h.2 (Page.sound h.1.2 (Page.sound h.1.1 (bottom_ok _)))

def covered (p : Problem) :=
  p.singles.all (fun r => p.walls.any (fun t => below [t] [canon r]))

theorem walls_cover80 : covered batch80 = true := by decide +kernel
theorem walls_cover92 : covered batch92 = true := by decide +kernel

def pair (p : Problem) (ij : Nat × Nat) : State :=
  [(ij.1,p.b-ij.2),(p.root-ij.1,ij.2)]

def Book.checkRoot (b : Book) (s : State) : Bool :=
  inspect (b.seven.budget s) b.seven.lookup s

def Book.accept (b : Book) (p : Problem) :=
  b.validated && covered p && p.walls.all (fun t => b.checkRoot [t]) &&
    p.candidates.all (fun ij => b.checkRoot (pair p ij))

/-- The finite check must establish both the proposed cover and all its
    exclusions. The concrete C++ replay is an external computation. -/
theorem result {p : Problem} {b : Book} (ok : b.accept p = true) :
    p.Conclusion := by
  simp only [Book.accept,Bool.and_eq_true] at ok
  have f := Book.sound ok.1.1.1
  apply Problem.result_if (p:=p)
  · intro r m can
    have cv := ok.1.1.2
    unfold covered at cv
    obtain ⟨t,mt,sub⟩ := List.any_eq_true.mp (List.all_eq_true.mp cv r m)
    have h : Fits 8 [canon r] := canon_ok can.fits
    exact inspect_ok f (b.seven.budget [t]) (List.all_eq_true.mp ok.1.2 t mt) (below_ok sub h)
  · intro ij m x y hx hy
    have no := inspect_bad f (b.seven.budget (pair p ij)) (cs:=[x,y])
      (List.all_eq_true.mp ok.2 ij m) (by simp [pair,hx,hy])
    exact Classical.byContradiction (fun none => no (fun r =>
      Classical.byContradiction (fun bad => none ⟨r,bad⟩)))

#print axioms reverseHead
#print axioms strip_ok
#print axioms below_ok
#print axioms route_ok
#print axioms Fee.scale
#print axioms Fee.plus
#print axioms slack
#print axioms scan_ok
#print axioms inspect_bad
#print axioms Book.sound
#print axioms walls_cover80
#print axioms walls_cover92
#print axioms result

/-! Derive the first integer prices from arbitrary lists of raw coefficients.
    Basis entries follow Basis.lean's basis_order. All costs are exact naturals. -/
def scale : Nat := 100000000

def seedRate (row : List Nat) (r : Shape) : Nat :=
  if area r = 0 then 0 else row[basis.idxOf (canon r)]?.getD 0

theorem canon_twice (r : Shape) : canon (canon r) = canon r := by
  have b := (canon_bound r).2
  exact Prod.ext (Nat.max_eq_left b) (Nat.min_eq_right b)

theorem seed_invariant (row) (r : Shape) : seedRate row (canon r) = seedRate row r := by
  simp only [seedRate,(canon_bound r).1,canon_twice]

theorem no_unit {r : Shape} (e : r ≠ (1,1)) (h : ¬ area r > 1) : area r = 0 := by
  obtain ⟨a,b⟩ := r
  cases a <;> cases b <;> simp [area,Nat.succ_mul,Nat.mul_succ] at h e ⊢
  omega

theorem bare_total {s} (q : core s = s) {w : Price}
    (sw : ∀ r, w (canon r) = w r) (emp : ∀ r, area r = 0 → w r = 0) :
    total w (bare s) = total w s := by
  have no : ∀ r ∈ s, r ≠ (1,1) := by
    intro r hr
    rw [← q] at hr
    exact bne_iff_ne.mp (List.mem_filter.mp hr).2
  clear q
  induction s with
  | nil => rfl
  | cons r s ih =>
    have t := ih (fun v h => no v (List.mem_cons_of_mem _ h))
    by_cases p : area r > 1
    · simp [bare,p,sw] at t ⊢
      exact t
    · have a := emp r (no_unit (no r (by simp)) p)
      simp [bare,p,a] at t ⊢
      exact t

def filled (w : Price) (s : State) := total w s + (27 - total area s)*w (1,1)

def highest (w : Price) (t : List State) (z : Nat) :=
  t.foldl (fun n s => max n (filled w s)) z

theorem max_bounds (w : Price) (t) (z) :
    z ≤ highest w t z ∧ ∀ s ∈ t, filled w s ≤ highest w t z := by
  induction t generalizing z with
  | nil => exact ⟨Nat.le_refl _,by simp⟩
  | cons r rs ih =>
    have p := ih (max z (filled w r))
    refine ⟨Nat.le_trans (Nat.le_max_left _ _) p.1,?_⟩
    intro s m
    rcases List.mem_cons.mp m with a|a
    · subst s; exact Nat.le_trans (Nat.le_max_right _ _) p.1
    · exact p.2 _ a

def maximum (w : Price) (t : List State) := highest w t 1

theorem max_ge (w : Price) {s t} (m : s ∈ t) : filled w s ≤ maximum w t :=
  (max_bounds w t 1).2 _ m

theorem max_pos (w : Price) (t) : 0 < maximum w t := (max_bounds w t 1).1

theorem seed_bound (row) : Valid 3 (maximum (seedRate row) table3) (seedRate row) := by
  apply base_bound
  intro s fit clean
  obtain ⟨t,m,e⟩ := catalogue_ok blocked_ok (by decide) fit
  have q := max_ge (seedRate row) m
  have a := bare_total clean (w:=area) (fun r => (canon_bound r).1) (fun _ h => h)
  have b := bare_total clean (seed_invariant row) (by intro r h; simp [seedRate,h])
  rw [filled,← total_perm _ e,← total_perm area e,a,b] at q
  exact q

structure Column (k : Nat) where
  rate : Price
  valid : Valid k scale rate

/-! Store a catalogue row once for all directions. Slot zero represents
    a zero-area rectangle. The other slots use the basis order. -/
def slot (r : Shape) :=
  if area r = 0 then 0 else basis.idxOf (canon r) + 1

def indexed (s : State) := (s.map slot,27 - total area s)
def vectors := table3.map indexed

def rate (a : Array Nat) (i : Nat) := a[i]?.getD 0

theorem rate_ok (row : List Nat) (r : Shape) :
    rate (0::row).toArray (slot r) = seedRate row r := by
  by_cases h : area r = 0 <;> simp [rate,slot,seedRate,h]

def dot (a : Array Nat) (v : List Nat × Nat) :=
  total (rate a) v.1 + v.2 * rate a (slot (1,1))

theorem dot_ok (row : List Nat) (s) :
    dot (0::row).toArray (indexed s) = filled (seedRate row) s := by
  simp only [dot,indexed,filled,total,List.map_map,Function.comp_def,rate_ok]

def denominator3 (row : List Nat) :=
  let a := (0::row).toArray
  vectors.foldl (fun n v => max n (dot a v)) 1

theorem denominator_ok (row : List Nat) :
    denominator3 row = maximum (seedRate row) table3 := by
  suffices h : ∀ s : List State, ∀ n : Nat, (s.map indexed).foldl
      (fun m v => max m (dot (0::row).toArray v)) n = highest (seedRate row) s n from h _ _
  intro s
  induction s with
  | nil => exact fun _ => rfl
  | cons r s ih =>
    intro n
    rw [List.map_cons,List.foldl_cons,dot_ok]
    exact ih _

def seed (row : List Nat) : Column 3 :=
  let w := seedRate row
  let d := denominator3 row
  ⟨fun r => scale * w r / d,by
    dsimp only [d]
    rw [denominator_ok]
    exact normalize (seed_bound row) (max_pos _ _) scale⟩

/-! The cache is an optimization. Outside the fixed window, a cached
    price is zero and a cut lookup falls back to the full list. -/
def inside (k : Nat) (r : Shape) : Bool :=
  0 < r.2 && r.2 ≤ r.1 && r.1 ≤ 2^k && area r ≤ 3^k

abbrev Matrix (α : Type) := Array (Array (Option α))

def memo {α : Type} (k : Nat) (value : Shape → α) : Matrix α :=
  Array.ofFn fun i : Fin 78 => Array.ofFn fun j : Fin 62 =>
    let r := (i.val,j.val)
    if inside k r then some (value r) else none

def entry {α : Type} (table : Matrix α) (r : Shape) :=
  (table[r.1]?.getD #[])[r.2]?.join

theorem memo_hit {α} (k) (value : Shape → α) (r : Shape) :
    entry (memo k value) r = if r.1 < 78 ∧ r.2 < 62 ∧ inside k r = true then some (value r) else none := by
  obtain ⟨i,j⟩ := r
  by_cases u : i < 78 <;> by_cases v : j < 62 <;>
    simp [entry,memo,u,v] <;> split <;> rfl

def localPrice (t : Matrix Nat) (r : Shape) := (entry t (canon r)).getD 0

theorem taking_less {k m w t} (ok : Valid k m w) (bound : ∀ a, t a ≤ w (canon a)) :
    Valid k m t := by
  intro s fit
  apply Nat.le_trans _ (ok (canon_ok fit))
  clear fit
  induction s with
  | nil => exact Nat.le_refl 0
  | cons a s ih =>
    rw [List.map_cons,total_cons,total_cons]
    exact Nat.add_le_add (bound a) ih

theorem local_ok {k m w} (ok : Valid k m w) : Valid k m (localPrice (memo k w)) := by
  apply taking_less ok
  intro a
  simp only [localPrice,memo_hit]
  split <;> simp

def Column.cached {k} (c : Column k) : Column k :=
  let t := memo k c.rate
  ⟨localPrice t,local_ok c.valid⟩

def Fee.cached {k} (c : Fee k) : Fee k :=
  let t := memo k c.weight
  ⟨c.limit,localPrice t,local_ok c.valid⟩

def legal (flag : State → Bool) (r : Shape) :=
  (allCuts r).filter fun c => !(fails flag [c])

def retrieve (tab : Matrix (List Cut)) (flag : State → Bool) (r : Shape) : List Cut :=
  match entry tab r with
    | some cs => cs
    | none => legal flag r

theorem reuse_hit (k flag r) : retrieve (memo (k+1) (legal flag)) flag r = legal flag r := by
  simp only [retrieve,memo_hit]
  by_cases g : r.1 < 78 ∧ r.2 < 62 ∧ inside (k+1) r = true <;> simp [g]

theorem locally_possible {k flag} (low : Sound k flag) {c : Cut}
    (g : ∀ i, Fits k (c.parts i)) : c ∈ retrieve (memo (k+1) (legal flag)) flag c.parent := by
  rw [reuse_hit]
  refine List.mem_filter.mpr ⟨allCuts_complete c,?_⟩
  rw [Bool.not_eq_true',← Bool.not_eq_true]
  exact fun h => fails_bad low h (by intro i; simpa [child] using g i)

def sideFailure (k : Nat) (s : State) := s.any fun r =>
  decide ((r.2 > 0 ∧ r.1 > 2^k) ∨ (r.1 > 0 ∧ r.2 > 2^k))

theorem sides_ok (k) : Sound k (sideFailure k) := by
  intro s fail fit
  obtain ⟨r,m,h⟩ := List.any_eq_true.mp fail
  have p := (fit.component m).sides
  rcases of_decide_eq_true h with ⟨a,b⟩|⟨a,b⟩
  · exact Nat.not_lt_of_ge (p.1 a) b
  · exact Nat.not_lt_of_ge (p.2 a) b

def shapeFailure (s : State) :=
  s.any fun r => decide (area r > 0) && !basis.contains (canon r)

theorem shape_ok : Sound 3 shapeFailure := by
  intro s h fit
  obtain ⟨r,m,b⟩ := List.any_eq_true.mp h
  have a : 0 < area r := of_decide_eq_true (Bool.and_eq_true_iff.mp b).1
  have q := (Bool.and_eq_true_iff.mp b).2
  rw [Bool.not_eq_true',← Bool.not_eq_true] at q
  apply q
  apply List.contains_iff_mem.mpr
  have pos : 0 < (canon r).2 := by
    rw [← (canon_bound r).1] at a
    by_cases e : (canon r).2 = 0
    · simp [area,e] at a
    · omega
  have x : Fits 3 [canon r] := canon_ok (fit.component m).fits
  exact (three_iff pos (canon_bound r).2).mp x.single

/-! Turn plain data into checked prices and menus. Unused entries,
    zero denominators and out-of-range references confer no extra power. -/
def blank (k) : Column k := ⟨fun _ => 0, by
  intro s f
  clear f
  induction s with
  | nil => exact Nat.zero_le _
  | cons r s ih => simpa only [total_cons,Nat.zero_add] using ih⟩

abbrev Row := List (Nat × Nat)

def choose {k} (prev : List (Column k)) (q : Nat × Nat) : TermCost :=
  if q.1 < prev.length then
    ⟨q.2,0,(prev[q.1]?.getD (blank k)).rate⟩
  else
    ⟨0,q.2,(prev[q.1-prev.length]?.getD (blank k)).rate⟩

theorem rules_ok {k} (prev : List (Column k)) (row : Row) :
    RuleOK k scale (row.map (choose prev)) := by
  intro t ht
  obtain ⟨q,_,rfl⟩ := List.mem_map.mp ht
  unfold choose
  split <;> exact Column.valid _

def floorRate (ts : List TermCost) (cs : List Cut) :=
  cs.foldl (fun n c => min n (charge ts c)) scale

theorem floorRate_le {ts} {c : Cut} {cs} (m : c ∈ cs) :
    floorRate ts cs ≤ charge ts c := by
  suffices bound : ∀ s : List Cut, ∀ z : Nat,
      let n := s.foldl (fun v d => min v (charge ts d)) z
      n ≤ z ∧ (c ∈ s → n ≤ charge ts c) from (bound cs scale).2 m
  intro s
  induction s with
  | nil => intro z; simp
  | cons d ds ih =>
    intro z
    have a := ih (min z (charge ts d))
    refine ⟨Nat.le_trans a.1 (Nat.min_le_left _ _),?_⟩
    intro h
    rcases List.mem_cons.mp h with e|p
    · subst d; exact Nat.le_trans a.1 (Nat.min_le_right _ _)
    · exact a.2 p

def propagate {k} (options : Shape → List Cut)
    (keeps : ∀ c : Cut, (∀ i, Fits k (c.parts i)) → c ∈ options c.parent)
    (prev : List (Column k)) (row : Row) : Column (k+1) :=
  let ts := row.map (choose prev)
  if d : 0 < denominator ts then
    ⟨fun r => floorRate ts (options r),by
      apply lift_column (rules_ok prev row) d
      intro c h
      exact floorRate_le (keeps c h)⟩
  else blank _

def Column.fee {k} (p : Column k) : Fee k := ⟨scale,p.rate,p.valid⟩

def bills {k} (cols : List (Column k)) : Row → Panel k
  | [] => ⟨(blank k).fee.scale 0,(blank k).fee.scale 0⟩
  | (i,a)::rest =>
    let p := bills cols rest
    if i < cols.length then
      ⟨p.pure.plus ((cols[i]?.getD (blank k)).fee.scale a),p.mixed⟩
    else
      ⟨p.pure,p.mixed.plus ((cols[i-cols.length]?.getD (blank k)).fee.scale (2*a))⟩

def death {k flag} (f : Sound k flag) : Fee k :=
  ⟨0,fun r => if flag [r] then 1 else 0,by
    intro s h
    have z : ∀ r ∈ s, flag [r] = false := by
      intro r m
      rw [← Bool.not_eq_true]
      exact fun b => f b (h.component m).fits
    clear h
    induction s with
    | nil => simp
    | cons r s ih =>
      have a := z r (by simp)
      simpa [a] using ih (fun u hu => z u (List.mem_cons_of_mem r hu))⟩

structure DataPage where
  rows : List Row
  pivot : Row
  states : List State
  avoid : List State

def build {k flag} (h : Sound k flag) (prev : List (Column k)) (d : DataPage) :
    List (Column (k+1)) × Page (k+1) :=
  let table := memo (k+1) (legal flag)
  let cells := retrieve table flag
  let next := propagate (k:=k) cells (fun _ g => locally_possible h g) prev
  let cols := d.rows.map fun row => (next row).cached
  let tests := death (sides_ok (k+1)) :: (death (stop_ok h)).cached :: cols.map Column.fee
  (cols,⟨tests,fun _ => bills cols d.pivot,d.states,d.avoid⟩)

def firstPage (raw : List (List Nat)) (four : DataPage) :=
  let cols := raw.map fun row => (seed row).cached
  build (overload_ok (death shape_ok :: cols.map Column.fee)) cols four

structure Data where
  raw : List (List Nat)
  four : DataPage
  five : DataPage
  six : DataPage
  seven : DataPage

/-- Pricing and replay can be interleaved. A depth-five or depth-six
    exclusion must pass before a new price can use it. -/
def Data.book (d : Data) : Option Book :=
  let p := firstPage d.raw d.four
  let q := build (overload_ok p.2.prices) p.1 d.five
  if h : q.2.proved p.2 (bottom p.2) = true then
    let oq := Page.sound h (bottom_ok p.2)
    let r := build (Page.shortcut h (bottom_ok p.2)) q.1 d.six
    if g : r.2.proved q.2 q.2.lookup = true then
      let u := build (Page.shortcut g oq) r.1 d.seven
      some ⟨p.2,q.2,r.2,u.2⟩
    else none
  else none

def Data.check (d : Data) (p : Problem) := d.book.any (fun b => b.accept p)

/-- A purely finite premise with no proofs supplied by the caller. -/
theorem fromData {p : Problem} {d : Data} (ok : d.check p = true) : p.Conclusion := by
  unfold Data.check at ok
  cases h : d.book with
  | none => simp [h] at ok
  | some b => exact result (p:=p) (b:=b) (by simpa [h] using ok)

#print axioms tiny3
#print axioms seed_bound
#print axioms propagate
#print axioms death
#print axioms fromData
end QGT.Routes

namespace QGT.Routes

theorem two_test_vectors :
    inventory = [0,1,2,3,4,8,9,10,64,65,66,67,72,73,128,129,512,513,4096,4097,4098,4160] :=
  by decide +kernel

#print axioms two_test_vectors
#print axioms denominator_ok
#print axioms seed
end QGT.Routes

namespace QGT.Routes

/-! The public QGT1 input. A line is a finite list of natural numbers.
    Both the sizes and the zero-based references of the lifted rows are checked. -/
structure Rates where
  raw : List (List Nat)
  four : List Row
  five : List Row
  six : List Row
  seven : List Row

def pairs (width : Nat) : List Nat → Option Row
  | [] => some []
  | [_] => none
  | i::v::xs => do
    guard (i < 2*width && 0 < v)
    return (i,v) :: (← pairs width xs)

def parseRow (width : Nat) : List Nat → Option Row
  | [] => none
  | n::xs => do
    let row ← pairs width xs
    guard (0 < n && n == row.length)
    return row

abbrev Lines := List (List Nat)

def readLayer (k width expected : Nat) : Lines → Option (List Row × Lines)
  | [level,n]::s => do
    guard (level == k && n == expected && n ≤ s.length)
    let rows ← (s.take n).mapM (parseRow width)
    return (rows,s.drop n)
  | _ => none

def decodeLines : Lines → Option Rates
  | [3,50]::s => do
    let raw := s.take 50
    guard (raw.length == 50 && raw.all (fun r => r.length == basis.length))
    let (a,t) ← readLayer 4 50 46 (s.drop 50)
    let (b,t) ← readLayer 5 46 65 t
    let (c,t) ← readLayer 6 65 63 t
    let (d,t) ← readLayer 7 63 68 t
    guard t.isEmpty
    return ⟨raw,a,b,c,d⟩
  | _ => none

def decode (input : String) : Option Rates := do
  let lines := ((input.replace "\r" "").splitOn "\n").filter (!·.isEmpty)
  match lines with
  | "QGT1"::s =>
    let data ← s.mapM (fun line =>
      ((line.splitOn " ").filter (!·.isEmpty)).mapM String.toNat?)
    decodeLines data
  | _ => none

def supplied := decode (include_str "../certificates/coeff.txt")

def census : IO Unit := do
  let some p := supplied | throw (IO.userError "Invalid QGT1 data")
  IO.println s!"catalogues {table1.length} {table2.length} {table3.length}"
  IO.println s!"directions {p.raw.length} {p.four.length} {p.five.length} {p.six.length} {p.seven.length}"
  let ds := p.raw.map denominator3
  IO.println s!"denominators {ds}"

end QGT.Routes

namespace QGT.Routes

/-- The public replay can print the remaining mixed states. Search order and
    claimed outcomes do not enter this data. -/
structure Frontier where
  five : List State
  six : List State
  seven : List State

def fromCode (t : String) : Option Shape := do
  let n ← t.toNat?
  let r : Shape := (n/128,n%128)
  guard (1 < area r && r.2 ≤ r.1 && r.1 ≤ 77 && r.2 ≤ 61)
  return r

def record (s : Option Frontier) (line : String) : Option Frontier := do
  let t ← s
  match line.splitOn " " with
  | "page"::k::xs =>
    guard (2 ≤ xs.length && xs.length ≤ 8)
    let row ← xs.mapM fromCode
    match k with
    | "5" => return {t with five := row::t.five}
    | "6" => return {t with six := row::t.six}
    | "7" => return {t with seven := row::t.seven}
    | _ => none
  | _ => return t

def parse (s : String) : Option Frontier :=
  ((s.replace "\r" "").splitOn "\n").foldl record (some ⟨[],[],[]⟩)

def atSix : State :=
  [(51,5),(43,7),(39,8),(34,10),(32,11),(30,12),(26,14),(23,16)]

def atSeven : State :=
  [(74,12),(70,13),(67,14),(64,15),(61,16),(59,17),(56,18),(54,19),
   (46,23),(44,24),(42,25),(41,26),(39,27),(38,28),(37,29)]

def instanceData (p : Rates) (t : Frontier) : Data where
  raw := p.raw
  four := ⟨p.four,[(0,1),(46,1)],[],[]⟩
  five := ⟨p.five,[(0,1),(65,1)],t.five,[]⟩
  six := ⟨p.six,[(0,1),(63,1)],atSix.map (fun r => [r]) ++ t.six,[]⟩
  seven := ⟨p.seven,[(0,1),(68,1)],atSeven.map (fun r => [r]) ++ t.seven,[]⟩

def finalCheck (q : Problem) (rates : Option Rates) (nodes : Option Frontier) :=
  rates.any fun p => nodes.any fun t => (instanceData p t).check q

def replay (q : Problem) (report : String) := finalCheck q supplied (parse report)

/-- A soundness theorem. No concrete large replay is assumed to have reduced. -/
theorem fromReport {q : Problem} {report : String} (ok : replay q report = true) :
    q.Conclusion := by
  suffices h : ∀ rates nodes, finalCheck q rates nodes = true → q.Conclusion from
    h supplied (parse report) ok
  intro rates nodes h
  cases rates with
  | none => contradiction
  | some p =>
    cases nodes with
    | none => contradiction
    | some t => exact fromData (p:=q) (d:=instanceData p t) h

theorem fromReport80 {s : String} (h : replay batch80 s = true) :
    Exact 10 113 80 ∧ Boundary 9 80 112 := fromReport h

theorem fromReport92 {s : String} (h : replay batch92 s = true) :
    Exact 10 99 92 ∧ Boundary 9 92 98 := fromReport h

#print axioms fromReport
#print axioms fromReport80
#print axioms fromReport92
end QGT.Routes

-- Evaluator diagnostics, separate from the theorems above.
#eval QGT.Routes.census

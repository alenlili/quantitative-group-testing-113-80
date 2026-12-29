import Tests113

/-!
All pricing data are constructed here, starting with capacity alone.
Indices of vertices and replies follow the imported QGT model. A price row
is valid on an entire forest, so the two mixed parts share a single budget.
-/
namespace QGT.Sieve

def C : Nat := 100000000

structure Cell where
  live : Bool
  weights : Array Nat

def Cell.atCol (t : Cell) (i : Nat) : Nat := t.weights[i]?.getD 0
def unknown : Cell := ⟨true, #[]⟩
def dead : Cell := ⟨false, #[]⟩

abbrev GridTable := Array (Array Cell)
def cell (t : GridTable) (r : Shape) : Cell :=
  ((t[r.1]?.getD #[])[r.2]?).getD unknown

def price (t : GridTable) (i : Nat) : Price := fun r => (cell t r).atCol i

structure Correct (k : Nat) (t : GridTable) : Prop where
  live_of_can : ∀ r : Shape, Can k r.1 r.2 → (cell t r).live = true
  column : ∀ i, Valid k C (price t i)

def tabulate (a b : Nat) (f : Shape → Cell) : GridTable :=
  Array.ofFn fun i : Fin (a+1) => Array.ofFn fun j : Fin (b+1) => f (i.val,j.val)

theorem lookup (a b : Nat) (f : Shape → Cell) (r : Shape) :
    cell (tabulate a b f) r = if r.1 ≤ a ∧ r.2 ≤ b then f r else unknown := by
  obtain ⟨i,j⟩ := r
  by_cases ha : i < a+1 <;> by_cases hb : j < b+1 <;>
    simp [cell, tabulate, ha, hb, ← Nat.lt_succ_iff]

theorem weaken {k B} {f g : Price} (h : Valid k B g)
    (p : ∀ r, f r ≤ g r) : Valid k B f := by
  intro G s
  apply Nat.le_trans _ (h s)
  clear s
  induction G with
  | nil => exact Nat.le_refl _
  | cons r G ih => rw [total_cons,total_cons]; exact Nat.add_le_add (p r) ih

theorem tabulate_correct {k a b f}
    (live : ∀ r : Shape, Can k r.1 r.2 → (f r : Cell).live = true)
    (bound : ∀ i, Valid k C (fun r => (f r).atCol i)) :
    Correct k (tabulate a b f) := by
  constructor
  · intro r h
    rw [lookup]
    split
    · exact live r h
    · rfl
  · intro i
    apply weaken (bound i)
    intro r
    rw [price,lookup]
    split
    · exact Nat.le_refl _
    · simp [unknown,Cell.atCol]

def within (k : Nat) (r : Shape) : Bool :=
  r.1 == 0 || r.2 == 0 ||
  (r.1 ≤ 2^k && r.2 ≤ 2^k && area r ≤ limit k)

theorem within_ok {k} {r : Shape} (h : Can k r.1 r.2) : within k r = true := by
  rcases Nat.eq_zero_or_pos r.1 with a | a
  · simp [within,a]
  rcases Nat.eq_zero_or_pos r.2 with b | b
  · simp [within,b]
  simp [within, h.sides.1 b, h.sides.2 a, area, h.rectangle]

theorem area_valid (k : Nat) : Valid k (3^k) area := fun _ h => h.capacity

theorem half_valid : Valid 1 1 (fun r => area r / 2) := by
  intro G h
  have d := floor_sum area 2 G
  have c : total area G ≤ 3 := h.capacity
  omega

def initialCell (r : Shape) : Cell :=
  ⟨within 1 r, #[C * area r / 3, C * (area r / 2)]⟩
def initial : GridTable := tabulate 77 61 initialCell

theorem initial_ok : Correct 1 initial := by
  apply tabulate_correct
  · exact fun _ h => within_ok h
  · intro i
    match i with
    | 0 => exact normalize (area_valid 1) (by decide) C
    | 1 => simpa only [Nat.div_one] using normalize half_valid (by decide) C
    | i+2 =>
      apply weaken (normalize half_valid (by decide) C)
      intro r
      simp [initialCell,Cell.atCol]

-- A missing column is identically zero. Unavailable shapes outside the
-- computed grid are never rejected on sight.
def together (count : Nat) (x y : Cell) : Bool :=
  (List.range count).all fun j => x.atCol j + y.atCol j ≤ C

theorem together_ok {k t} (ok : Correct k t) {x y} (h : Fits k [x,y]) (count : Nat) :
    together count (cell t x) (cell t y) = true := by
  apply List.all_eq_true.mpr
  intro i _
  exact decide_eq_true (by simpa [price] using ok.column i h)

def eligibleCut (t : GridTable) (count : Nat) (c : Cut) : Bool :=
  let x := cell t (c.i,c.v)
  let y := cell t (c.u,c.j)
  (cell t (c.i,c.j)).live && (cell t (c.u,c.v)).live &&
  x.live && y.live && together count x y

theorem eligible_ok {k t} (ok : Correct k t) {c : Cut}
    (h : ∀ r, Fits k (c.parts r)) (count : Nat) : eligibleCut t count c = true := by
  have a := ok.live_of_can _ (h .two).single
  have b := ok.live_of_can _ (h .zero).single
  have hm : Fits k [(c.i,c.v),(c.u,c.j)] := h .one
  have x := ok.live_of_can (c.i,c.v) (hm.component (by simp))
  have y := ok.live_of_can (c.u,c.j) (hm.component (by simp))
  simp only [eligibleCut,a,b,x,y,together_ok ok hm count,Bool.and_self]

def localCuts (t : GridTable) (count : Nat) (r : Shape) : List Cut :=
  (allCuts r).filter (eligibleCut t count)

theorem local_mem {k t} (ok : Correct k t) {c : Cut}
    (h : ∀ r, Fits k (c.parts r)) (count : Nat) : c ∈ localCuts t count c.parent :=
  List.mem_filter.mpr ⟨allCuts_complete c, eligible_ok ok h count⟩

def leastCost (ts : List TermCost) (cs : List Cut) : Nat :=
  cs.foldl (fun x c => min x (charge ts c)) C

theorem least_le {ts : List TermCost} {c : Cut} {cs : List Cut} (p : c ∈ cs) :
    leastCost ts cs ≤ charge ts c := by
  suffices aux : ∀ s : List Cut, ∀ n : Nat, s.foldl (fun x y => min x (charge ts y)) n ≤ n ∧
      (c ∈ s → s.foldl (fun x y => min x (charge ts y)) n ≤ charge ts c) from
    (aux cs C).2 p
  intro s
  induction s with
  | nil => intro n; simp
  | cons y s ih =>
    intro n
    rw [List.foldl_cons]
    have g := ih (min n (charge ts y))
    refine ⟨Nat.le_trans g.1 (Nat.min_le_left ..), ?_⟩
    intro h
    rcases List.mem_cons.mp h with h | h
    · subst y; exact Nat.le_trans g.1 (Nat.min_le_right ..)
    · exact g.2 h

-- Complement all tested vertices. Pure outcomes are interchanged and
-- the two mixed rectangles occur in reverse order. The charge is unchanged.
def halfCuts (t : GridTable) (count : Nat) (r : Shape) : List Cut :=
  (allCuts r).filter fun c => decide (c.u ≤ c.i) && eligibleCut t count c

theorem parent_flip (c : Cut) : c.flip.parent = c.parent := by
  simp [Cut.flip,Cut.parent,Nat.add_comm]

theorem charge_flip (ts : List TermCost) (c : Cut) : charge ts c.flip = charge ts c := by
  have p (v : TermCost) : v.cost c.flip = v.cost c := by
    simp only [TermCost.cost,Cut.flip,Cut.parts,total_cons,total_nil,Nat.add_zero]
    rw [Nat.add_comm (v.w (c.i,c.j)),Nat.add_comm (v.w (c.u,c.j))]
  unfold charge raw
  simp only [p]

theorem half_mem {k t} (ok : Correct k t) {c : Cut}
    (h : ∀ r, Fits k (c.parts r)) (ord : c.u ≤ c.i) (n : Nat) :
    c ∈ halfCuts t n c.parent :=
  List.mem_filter.mpr ⟨allCuts_complete c,
    by simp [ord,eligible_ok ok h n]⟩

theorem half_cost {k t} (ok : Correct k t) {c : Cut}
    (h : ∀ r, Fits k (c.parts r)) (n : Nat) (ts : List TermCost) :
    leastCost ts (halfCuts t n c.parent) ≤ charge ts c := by
  rcases Nat.le_total c.u c.i with d | d
  · exact least_le (half_mem ok h d n)
  · have g : Good k [c] := fun r => by simpa [child] using h r
    have h' := (flip_good g).localCut (c:=c.flip) (by simp)
    have p := least_le (ts:=ts) (half_mem ok h' d n)
    rwa [parent_flip,charge_flip] at p

structure Factor where
  index : Nat
  a : Nat
  b : Nat
abbrev Rule := List Factor

def terms (t : GridTable) (rule : Rule) :=
  rule.map fun v => TermCost.mk v.a v.b (price t v.index)

def nextCell (k count : Nat) (rules : Array Rule) (t : GridTable) (r : Shape) : Cell :=
  if within (k+1) r then
    let cs := halfCuts t count r
    ⟨!cs.isEmpty, rules.map fun row =>
      let ts := terms t row
      if denominator ts == 0 then 0 else leastCost ts cs⟩
  else dead

def advance (k a b count : Nat) (rules : Array Rule) (t : GridTable) :=
  tabulate a b (nextCell k count rules t)

theorem advance_ok {k t} (ok : Correct k t) (a b count : Nat) (rules : Array Rule) :
    Correct (k+1) (advance k a b count rules t) := by
  apply tabulate_correct
  · intro r h
    obtain ⟨c,hc,ord,g⟩ := root_cut h
    have m := half_mem ok (g.localCut (c:=c) (by simp)) ord count
    rw [hc] at m
    have ne := List.ne_nil_of_mem m
    simp [nextCell,within_ok h, ne]
  · intro i
    by_cases hi : i < rules.size
    · let ts := terms t rules[i]
      have rule : RuleOK k C ts := by
        intro u p
        obtain ⟨v,_,rfl⟩ := List.mem_map.mp p
        exact ok.column v.index
      rcases Nat.eq_zero_or_pos (denominator ts) with e | d
      · apply weaken (normalize (area_valid (k+1)) (Nat.pow_pos (by decide)) C)
        intro r
        change denominator (terms t rules[i]) = 0 at e
        simp only [nextCell]
        split <;> simp [dead, Cell.atCol, hi, e]
      · apply lift_column rule d
        intro c h
        have m := half_cost ok h count ts
        have nz : denominator (terms t rules[i]) ≠ 0 := Nat.ne_of_gt d
        simp only [nextCell]
        split
        · simpa [Cell.atCol,hi,nz,ts] using m
        · simp [dead,Cell.atCol]
    · apply weaken (normalize (area_valid (k+1)) (Nat.pow_pos (by decide)) C)
      intro r
      unfold nextCell
      split <;> simp [dead,Cell.atCol,Nat.le_of_not_gt hi]

-- Level 2 and 3 seeds are elementary lifts. At later levels the comment
-- beside a rule is its zero-based row number in the published coeff.txt.

def rules2 : Array Rule := #[
  [⟨0,2,1⟩], -- 0
  [⟨1,2,0⟩, ⟨0,0,3⟩], -- 1
  [⟨0,0,1⟩], -- 2
  [⟨1,0,1⟩]  -- 3
]

def rules3 : Array Rule := #[
  [⟨0,2,1⟩], -- 0
  [⟨1,0,1⟩], -- 1
  [⟨1,10,0⟩, ⟨0,0,9⟩], -- 3
  [⟨1,0,5⟩, ⟨2,0,3⟩], -- 4
  [⟨2,0,1⟩], -- 5
  [⟨3,2,0⟩, ⟨1,0,5⟩], -- 6
  [⟨0,0,501849⟩, ⟨1,0,192035⟩, ⟨2,299858,6257⟩], -- 7
  [⟨0,0,291858⟩, ⟨1,0,399672⟩, ⟨2,194572,48643⟩, ⟨3,65254,0⟩], -- 8
  [⟨0,259780,442085⟩, ⟨1,246792,1106⟩, ⟨2,50237,0⟩], -- 9
  [⟨0,0,312598⟩, ⟨1,0,434573⟩, ⟨2,208398,26659⟩, ⟨3,17772,0⟩], -- 10
  [⟨0,11433,483910⟩, ⟨1,449141,6205⟩, ⟨2,49311,0⟩], -- 11
  [⟨0,111504,465579⟩, ⟨1,359015,6094⟩, ⟨2,57809,0⟩], -- 12
  [⟨0,666667,333333⟩], -- 13
  [⟨0,0,329890⟩, ⟨1,0,386435⟩, ⟨2,219927,46544⟩, ⟨3,17205,0⟩], -- 14
  [⟨0,125023,477062⟩, ⟨1,339526,0⟩, ⟨2,58389,0⟩], -- 15
  [⟨0,35843,486134⟩, ⟨1,398720,6845⟩, ⟨2,72457,0⟩], -- 16
  [⟨0,666667,333333⟩], -- 17
  [⟨0,261217,430217⟩, ⟨1,272068,0⟩, ⟨2,36499,0⟩], -- 18
  [⟨0,666667,333333⟩]  -- 19
]

def rules4 : Array Rule := #[
  [⟨0,6666667,0⟩, ⟨0,0,3333333⟩], -- 0
  [⟨2,0,10000000⟩], -- 1
  [⟨5,4242424,0⟩, ⟨2,0,5757576⟩], -- 3
  [⟨2,5846154,0⟩, ⟨0,0,4153846⟩], -- 5
  [⟨1,0,10000000⟩], -- 6
  [⟨1,1351351,0⟩, ⟨4,1351351,0⟩, ⟨0,0,7297297⟩], -- 13
  [⟨1,2830189,0⟩, ⟨2,0,7169811⟩], -- 15
  [⟨3,1367521,0⟩, ⟨4,512821,0⟩, ⟨2,0,8119658⟩], -- 19
  [⟨6,0,10000000⟩], -- 20
  [⟨7,4030601,0⟩, ⟨8,0,5969399⟩], -- 21
  [⟨9,3806485,0⟩, ⟨10,0,6193515⟩], -- 22
  [⟨11,5835648,0⟩, ⟨12,0,4164352⟩], -- 23
  [⟨13,3922321,0⟩, ⟨14,0,6077679⟩], -- 24
  [⟨15,5733333,0⟩, ⟨16,0,4266667⟩], -- 25
  [⟨17,6077824,0⟩, ⟨0,0,3922176⟩], -- 26
  [⟨18,6666667,0⟩, ⟨18,0,3333333⟩]  -- 27
]

def rules5 : Array Rule := #[
  [⟨2,0,10000000⟩], -- 1
  [⟨5,0,9670193⟩, ⟨6,0,329807⟩], -- 13
  [⟨6,4491525,0⟩, ⟨3,0,5508475⟩], -- 19
  [⟨4,301678,0⟩, ⟨6,1582064,0⟩, ⟨7,1969165,0⟩, ⟨0,0,2958035⟩, ⟨3,0,3189057⟩], -- 48
  [⟨8,2251135,0⟩, ⟨9,0,7748865⟩], -- 49
  [⟨10,4634682,0⟩, ⟨11,0,5365318⟩], -- 50
  [⟨12,4853798,0⟩, ⟨13,0,5146202⟩], -- 51
  [⟨14,6295935,0⟩, ⟨15,0,3704065⟩]  -- 52
]

def rules6 : Array Rule := #[
  [⟨2,0,10000000⟩], -- 11
  [⟨3,0,10000000⟩], -- 39
  [⟨4,3701960,0⟩, ⟨5,0,6298040⟩], -- 55
  [⟨6,5429238,0⟩, ⟨7,0,4570762⟩]  -- 56
]

def rules7 : Array Rule := #[
  [⟨2,4558732,0⟩, ⟨3,0,5441268⟩], -- 55
  [⟨2,4497100,0⟩, ⟨3,0,5502900⟩], -- 58
  [⟨2,4492844,0⟩, ⟨3,0,5507156⟩]  -- 66
]

/-! The mixed branch of the second test contains four rectangles at once.
    For any fixed valid column, even the two independent minima must fit. -/
def mixedCost (t : GridTable) (j : Nat) (c : Cut) : Nat :=
  price t j (c.i,c.v) + price t j (c.u,c.j)

def mixedMin (t : GridTable) (j : Nat) (cs : List Cut) : Nat :=
  cs.foldl (fun z c => min z (mixedCost t j c)) C

theorem mixed_le {t : GridTable} {j : Nat} {cs : List Cut} {c : Cut} (p : c ∈ cs) :
    mixedMin t j cs ≤ mixedCost t j c := by
  suffices h : ∀ xs : List Cut, ∀ n : Nat,
      xs.foldl (fun z d => min z (mixedCost t j d)) n ≤ n ∧
      (c ∈ xs → xs.foldl (fun z d => min z (mixedCost t j d)) n ≤ mixedCost t j c)
      from (h cs C).2 p
  intro xs
  induction xs with
  | nil => intro n; simp
  | cons d xs ih =>
    intro n
    rw [List.foldl_cons]
    have e := ih (min n (mixedCost t j d))
    refine ⟨Nat.le_trans e.1 (Nat.min_le_left ..),?_⟩
    intro h
    rcases List.mem_cons.mp h with u | u
    · subst c; exact Nat.le_trans e.1 (Nat.min_le_right ..)
    · exact e.2 u

/-! A common exclusion may also be used after exchanging the two shores. -/
def turn {k} (t : Plan k) : Plan k :=
  match t with
  | .done => .done
  | .ask q f => .ask ⟨q.right,q.left⟩ (fun r => turn (f r))

theorem tally_comm (a b) : tally a b = tally b a := by
  cases a <;> cases b <;> rfl

theorem turn_trace {k} (t : Plan k) (i j) : (turn t).trace i j = t.trace j i := by
  induction t with
  | done => rfl
  | ask q f ih => simp only [turn,Plan.trace,Query.read,tally_comm (q.right i),ih]

theorem exchange {k a b} (h : Can k a b) : Can k b a := by
  obtain ⟨t,ht⟩ := h
  refine ⟨turn t,?_⟩
  intro i j u v x y eq
  rw [turn_trace,turn_trace] at eq
  have e := ht (i:=j) (j:=i) (i':=v) (j':=u) ⟨x.2,x.1⟩ ⟨y.2,y.1⟩ eq
  exact ⟨e.2,e.1⟩

def containsEither (r s : Shape) : Bool :=
  (s.1 ≤ r.1 && s.2 ≤ r.2) || (s.1 ≤ r.2 && s.2 ≤ r.1)

theorem reduceSingles {k : Nat} {small big : State}
    (cover : big.all (fun r => small.any (containsEither r)) = true)
    (h : Excluded k small) : Excluded k big := by
  intro r hr good
  obtain ⟨s,hs,e⟩ := List.any_eq_true.mp (List.all_eq_true.mp cover r hr)
  apply h s hs
  simp only [containsEither,Bool.or_eq_true,Bool.and_eq_true,decide_eq_true_eq] at e
  rcases e with e | e
  · exact good.shrink e.1 e.2
  · exact (exchange good).shrink e.1 e.2

/-! Symmetry and simultaneous tests on both mixed components. -/
def SingleCases (k : Nat) (t : GridTable) (count : Nat) (rs : State) : Prop :=
  ∀ r ∈ rs, ∀ c ∈ halfCuts t count r, ∃ z, ¬ Fits k (c.parts z)

theorem single_cases {k t} (ok : Correct k t) {count rs}
    (h : SingleCases k t count rs) : Excluded (k+1) rs := by
  intro r hr s
  obtain ⟨c,hc,hu,g⟩ := root_cut s
  have p := g.localCut (c:=c) (by simp)
  have m := half_mem ok p hu count
  rw [hc] at m
  obtain ⟨z,bad⟩ := h r hr c m
  exact bad (p z)

theorem joint_flip {k x y} (g : Good k [x,y]) : Good k [x.flip,y.flip] := by
  intro r
  cases r with
  | zero => exact g .two
  | two => exact g .zero
  | one =>
    apply (g .one).perm
    exact (List.Perm.swap _ _ []).append (List.Perm.swap _ _ [])

structure Window where
  left : List Cut
  right : List Cut

def thin (t : GridTable) (s : Window) (j : Nat) : Window :=
  let a := mixedMin t j s.left
  let b := mixedMin t j s.right
  ⟨s.left.filter fun x => mixedCost t j x + b ≤ C,
   s.right.filter fun y => a + mixedCost t j y ≤ C⟩

theorem budget {k t} (ok : Correct k t) {x y : Cut} (g : Good k [x,y]) (j : Nat) :
    mixedCost t j x + mixedCost t j y ≤ C := by
  simpa [mixedCost,child,Cut.parts,Nat.add_assoc] using ok.column j (g .one)

theorem survive {k t} (ok : Correct k t) {x y : Cut} (g : Good k [x,y])
    (js : List Nat) (s : Window) (mx : x ∈ s.left) (my : y ∈ s.right) :
    x ∈ (js.foldl (thin t) s).left ∧ y ∈ (js.foldl (thin t) s).right := by
  induction js generalizing s with
  | nil => exact ⟨mx,my⟩
  | cons j js ih =>
    apply ih (thin t s j)
    · refine List.mem_filter.mpr ⟨mx,decide_eq_true ?_⟩
      exact Nat.le_trans (Nat.add_le_add_left (mixed_le my) _) (budget ok g j)
    · refine List.mem_filter.mpr ⟨my,decide_eq_true ?_⟩
      exact Nat.le_trans (Nat.add_le_add_right (mixed_le mx) _) (budget ok g j)

def window (t : GridTable) (n : Nat) (a b : Nat) (ij : Shape) : Window :=
  (List.range n).foldl (thin t)
    ⟨halfCuts t n (ij.1,b-ij.2),localCuts t n (a-ij.1,ij.2)⟩

def compatible (t : GridTable) (n : Nat) (x y : Cut) : Bool :=
  together n (cell t (x.i,x.j)) (cell t (y.i,y.j)) &&
  together n (cell t (x.u,x.v)) (cell t (y.u,y.v)) &&
  (List.range n).all fun j => mixedCost t j x + mixedCost t j y ≤ C

theorem compatible_ok {k t} (ok : Correct k t) {x y : Cut} (g : Good k [x,y])
    (n : Nat) : compatible t n x y = true := by
  simp only [compatible,Bool.and_eq_true,List.all_eq_true]
  exact ⟨⟨together_ok ok (x:=(x.i,x.j)) (y:=(y.i,y.j)) (g .two) n,
          together_ok ok (x:=(x.u,x.v)) (y:=(y.u,y.v)) (g .zero) n⟩,
        fun j _ => decide_eq_true (budget ok g j)⟩

def pairs (t : GridTable) (n a b : Nat) (ij : Shape) : List (Cut × Cut) :=
  let w := window t n a b ij
  w.left.flatMap fun x => (w.right.filter (compatible t n x)).map (fun y => (x,y))

theorem pair_mem {k t} (ok : Correct k t) {x y : Cut} (g : Good k [x,y])
    {a b : Nat} {ij : Shape} (px : x.parent = (ij.1,b-ij.2))
    (py : y.parent = (a-ij.1,ij.2)) (lt : x.u ≤ x.i) (n : Nat) :
    (x,y) ∈ pairs t n a b ij := by
  have mx := half_mem ok (g.localCut (c:=x) (by simp)) lt n
  have my := local_mem ok (g.localCut (c:=y) (by simp)) n
  rw [px] at mx
  rw [py] at my
  have m : x ∈ (window t n a b ij).left ∧ y ∈ (window t n a b ij).right :=
    survive ok g (List.range n) ⟨halfCuts t n (ij.1,b-ij.2),localCuts t n (a-ij.1,ij.2)⟩
      mx my
  exact List.mem_flatMap.mpr ⟨x,m.1,List.mem_map.mpr
    ⟨y,List.mem_filter.mpr ⟨m.2,compatible_ok ok g n⟩,rfl⟩⟩

def PairCases (k : Nat) (t : GridTable) (n a b : Nat) (rs : State) : Prop :=
  ∀ ij ∈ rs, ∀ p ∈ pairs t n a b ij, ∃ r, ¬ Fits k (child [p.1,p.2] r)

theorem pair_cases {k t} (ok : Correct k t) {n a b rs}
    (h : PairCases k t n a b rs) : PairLoss k a b rs := by
  intro ij h₀ x y px py
  apply Classical.byContradiction
  intro hn
  have g : Good k [x,y] := by
    intro r
    exact Classical.byContradiction fun bad => hn ⟨r,bad⟩
  rcases Nat.le_total x.u x.i with d | d
  · exact hn (h ij h₀ (x,y) (pair_mem ok g px py d n))
  · have gf := joint_flip g
    obtain ⟨r,bad⟩ := h ij h₀ (x.flip,y.flip)
      (pair_mem ok gf ((parent_flip x).trans px) ((parent_flip y).trans py) d n)
    exact bad (gf r)

/-! Small integer prices to settle two actual auxiliary exclusions in
    the kernel. No large arrays or coefficient generator are needed. -/
namespace Narrow

def half : Price := fun r => area r / 2
def zero : Price := fun _ => 0
def w₂ : Price := fun r => area r - min r.1 r.2
def v₂ : Price := fun r =>
  if (max r.1 r.2 == 4 && 0 < min r.1 r.2) || area r == 6 then 1 else 0

def w₃ : Price := fun r =>
  let a := max r.1 r.2
  match min r.1 r.2 with
  | 1 => a - 5
  | 2 => a - (if 6 ≤ a then 2 else 3)
  | _ => 0

def v₃ : Price := fun r =>
  let a := max r.1 r.2
  match min r.1 r.2 with
  | 1 => a - 4
  | 2 => a - (if 7 ≤ a then 1 else 2)
  | _ => 0

def contribution (f g : Price) (c : Cut) :=
  f (c.u,c.v) + f (c.i,c.j) + (g (c.i,c.v) + g (c.u,c.j))

theorem components {k} {c : Cut} (h : ∀ r, Fits k (c.parts r)) :
    Can k (max c.i c.u) (max c.j c.v) := by
  have x : Fits k [(c.i,c.v),(c.u,c.j)] := h .one
  rw [Nat.max_def,Nat.max_def]
  split <;> split
  · exact (h .zero).single
  · exact x.component (r:=(c.u,c.j)) (by simp)
  · exact x.component (r:=(c.i,c.v)) (by simp)
  · exact (h .two).single

def inspect (k : Nat) (f g w : Price) : Bool :=
  let z := List.range (2^k+1)
  z.all fun i => z.all fun u => z.all fun j => z.all fun v =>
    if max i u * max j v ≤ limit k then
      decide (w (i+u,j+v) ≤ contribution f g ⟨i,u,j,v⟩)
    else true

theorem inspect_ok {k f g w} (check : inspect k f g w = true)
    (empty : ∀ a b, a = 0 ∨ b = 0 → w (a,b) = 0)
    {c : Cut} (h : ∀ r, Fits k (c.parts r)) :
    w c.parent ≤ contribution f g c := by
  have p := components h
  obtain ⟨i,u,j,v⟩ := c
  change Can k (max i u) (max j v) at p
  change w (i+u,j+v) ≤ _
  by_cases ha : max i u = 0
  · rw [empty (i+u) (j+v) (Or.inl (by omega))]
    exact Nat.zero_le _
  by_cases hb : max j v = 0
  · rw [empty (i+u) (j+v) (Or.inr (by omega))]
    exact Nat.zero_le _
  have l := p.sides.1 (Nat.pos_of_ne_zero hb)
  have r := p.sides.2 (Nat.pos_of_ne_zero ha)
  simp only [inspect,List.all_eq_true,List.mem_range] at check
  have good := check i (by omega) u (by omega) j (by omega) v (by omega)
  simpa only [if_pos p.rectangle,decide_eq_true_eq] using good

theorem sums (f g : Price) (cs : List Cut) :
    total (contribution f g) cs =
      total f (child cs .zero) + total f (child cs .two) + total g (child cs .one) := by
  induction cs with
  | nil => simp [child]
  | cons c cs ih =>
    simp only [total_cons,ih,contribution,child,List.flatMap_cons,Cut.parts,
      total_append,total_nil,Nat.add_zero] at *
    omega

theorem lift {k a b f g w} (hf : Valid k a f) (hg : Valid k b g)
    (check : inspect k f g w = true)
    (empty : ∀ i j, i = 0 ∨ j = 0 → w (i,j) = 0) : Valid (k+1) (a+a+b) w := by
  intro s hs
  obtain ⟨cs,rfl,h⟩ := hs.step
  refine Nat.le_trans (m:=total (contribution f g) cs) ?_ ?_
  · have m : ∀ c ∈ cs, w c.parent ≤ contribution f g c :=
      fun c p => inspect_ok check empty (h.localCut p)
    clear h hs
    induction cs with
    | nil => exact Nat.le_refl _
    | cons c cs ih =>
      rw [List.map_cons,total_cons,total_cons]
      exact Nat.add_le_add (m c (by simp)) (ih (fun x hx => m x (by simp [hx])))
  · rw [sums]
    exact Nat.add_le_add (Nat.add_le_add (hf (h .zero)) (hf (h .two))) (hg (h .one))

theorem zero_ok (k) : Valid k 0 zero := by
  intro s h
  clear h
  induction s <;> simp_all [zero, total]

theorem w₂_ok : Valid 2 5 w₂ :=
  lift (f:=half) half_valid (area_valid 1) (by decide +kernel)
    (by intro i j h; rcases h with rfl|rfl <;> simp [w₂,area])

theorem v₂_ok : Valid 2 1 v₂ :=
  lift (g:=half) (zero_ok 1) half_valid (by decide +kernel)
    (by intro i j h; rcases h with rfl|rfl <;> simp [v₂,area])

theorem w₃_ok : Valid 3 5 w₃ :=
  lift (zero_ok 2) w₂_ok (by decide +kernel)
    (by intro i j h; rcases h with rfl|rfl <;> simp [w₃])

theorem v₃_ok : Valid 3 7 v₃ :=
  lift v₂_ok w₂_ok (by decide +kernel)
    (by intro i j h; rcases h with rfl|rfl <;> simp [v₃])

-- The second shore here has at most four vertices. Larger inputs may
-- pass these tests as well. Only necessary conditions are used.
def box3 (a b : Nat) : Bool :=
  decide ((1 ≤ b → a ≤ 8) ∧ (2 ≤ b → a ≤ 7) ∧
          (3 ≤ b → a ≤ 5) ∧ (4 ≤ b → a ≤ 4))

theorem box3_ok {a b} (h : Can 3 a b) : box3 a b = true := by
  apply decide_eq_true
  refine ⟨fun e => h.sides.1 e, ?_, ?_, ?_⟩
  · intro e; exact Nat.le_of_not_gt fun d => no82 (h.shrink d e)
  · intro e; exact Nat.le_of_not_gt fun d => no63 (h.shrink d e)
  · intro e
    exact Nat.le_of_not_gt fun d =>
      (by decide : ¬5*4 ≤ limit 3) (h.shrink d e).rectangle

def shortlist (box : Nat → Nat → Bool) (r : Shape) : List Cut :=
  (allCuts r).filter fun c => box (max c.i c.u) (max c.j c.v)

theorem shortlist_ok {k box}
    (test : ∀ {a b}, Can k a b → box a b = true)
    {c : Cut} (h : ∀ r, Fits k (c.parts r)) :
    c ∈ shortlist box c.parent :=
  List.mem_filter.mpr ⟨allCuts_complete c, test (components h)⟩

def meet3 (s : State) : Bool := total w₃ s ≤ 5 && total v₃ s ≤ 7

theorem meet3_ok {s} (h : Fits 3 s) : meet3 s = true := by
  simp [meet3,w₃_ok h,v₃_ok h]

def discard4 (r : Shape) : Bool :=
  (shortlist box3 r).all fun c => !(meet3 (c.parts .one))

theorem discard4_ok {r} (p : discard4 r = true) : ¬ Can 4 r.1 r.2 := by
  intro h
  obtain ⟨c,e,_,g⟩ := root_cut h
  have m := g.localCut (c:=c) (by simp)
  have q := shortlist_ok box3_ok m
  rw [e] at q
  have w := List.all_eq_true.mp p c q
  simp [meet3_ok (m .one)] at w

theorem corners4 : Excluded 4 [(16,2),(13,3),(11,4)] := by
  intro r p
  apply discard4_ok
  simp only [List.mem_cons,List.not_mem_nil,or_false] at p
  rcases p with rfl|rfl|rfl <;> decide +kernel

def box4 (a b : Nat) : Bool :=
  decide ((1 ≤ b → a ≤ 16) ∧ (2 ≤ b → a ≤ 15) ∧
          (3 ≤ b → a ≤ 12) ∧ (4 ≤ b → a ≤ 10))

theorem box4_ok {a b} (h : Can 4 a b) : box4 a b = true := by
  apply decide_eq_true
  refine ⟨fun e => h.sides.1 e, ?_, ?_, ?_⟩
  · intro e
    exact Nat.le_of_not_gt fun d => corners4 (16,2) (by simp) (h.shrink d e)
  · intro e
    exact Nat.le_of_not_gt fun d => corners4 (13,3) (by simp) (h.shrink d e)
  · intro e
    exact Nat.le_of_not_gt fun d => corners4 (11,4) (by simp) (h.shrink d e)

def block (x y : Cut) : Bool :=
  !(meet3 (child [x,y] .zero) && meet3 (child [x,y] .two) && meet3 (child [x,y] .one))

def discard5 (r : Shape) : Bool :=
  (shortlist box4 r).all fun c =>
    (shortlist box3 (c.i,c.v)).all fun x => (shortlist box3 (c.u,c.j)).all (block x)

theorem discard5_ok {r} (test : discard5 r = true) : ¬ Can 5 r.1 r.2 := by
  intro h
  obtain ⟨c,e,_,g⟩ := root_cut h
  have m := g.localCut (c:=c) (by simp)
  have q := shortlist_ok box4_ok m
  rw [e] at q
  have a := List.all_eq_true.mp test c q
  have f : Fits 4 [(c.i,c.v),(c.u,c.j)] := m .one
  obtain ⟨cs,ec,good⟩ := f.step
  obtain ⟨x,ds,rfl,hx,hd⟩ := List.map_eq_cons_iff.mp ec
  obtain ⟨y,rfl,hy⟩ := List.map_eq_singleton_iff.mp hd
  have mx := shortlist_ok box3_ok (good.localCut (c:=x) (by simp))
  have my := shortlist_ok box3_ok (good.localCut (c:=y) (by simp))
  rw [hx] at mx
  rw [hy] at my
  have fail := List.all_eq_true.mp (List.all_eq_true.mp a x mx) y my
  simp [block,meet3_ok (good .zero),meet3_ok (good .two),meet3_ok (good .one)] at fail

theorem no28 : ¬ Can 5 28 3 :=
  discard5_ok (r:=(28,3)) (by decide +kernel)

theorem no25 : ¬ Can 5 25 4 :=
  discard5_ok (r:=(25,4)) (by decide +kernel)

theorem fixed5 : Excluded 5 [(28,3),(25,4)] := by
  intro r e
  simp only [List.mem_cons,List.not_mem_nil,or_false] at e
  rcases e with rfl|rfl
  · exact no28
  · exact no25

end Narrow

/-! A further local check, useful for isolated boundary rectangles.
    Each feasible mixed pair must itself have a joint cut. -/
def noPair (t : GridTable) (n : Nat) (r s : Shape) : Bool :=
  (pairs t n (r.1+s.1) (r.2+s.2) (r.1,s.2)).isEmpty

theorem noPair_sound {k t} (ok : Correct k t) {n r s}
    (p : noPair t n r s = true) : ¬ Fits (k+1) [r,s] := by
  intro h
  obtain ⟨cs,e,g⟩ := h.step
  obtain ⟨x,ds,rfl,hx,hd⟩ := List.map_eq_cons_iff.mp e
  obtain ⟨y,rfl,hy⟩ := List.map_eq_singleton_iff.mp hd
  let a := r.1+s.1
  let b := r.2+s.2
  let ij := (r.1,s.2)
  have px : x.parent = (ij.1,b-ij.2) := by simp [ij,b,hx]
  have py : y.parent = (a-ij.1,ij.2) := by simp [ij,a,hy]
  have empty : pairs t n a b ij = [] := List.isEmpty_iff.mp p
  rcases Nat.le_total x.u x.i with d | d
  · exact List.ne_nil_of_mem (pair_mem ok g px py d n) empty
  · exact List.ne_nil_of_mem (pair_mem ok (joint_flip g)
      ((parent_flip x).trans px) ((parent_flip y).trans py) d n) empty

def audit (t u : GridTable) (n m : Nat) (rs : State) : State :=
  rs.filter fun r => (halfCuts t n r).all fun c => noPair u m (c.i,c.v) (c.u,c.j)

theorem audit_ok {k t u} (ht : Correct (k+1) t) (hu : Correct k u) (n m rs) :
    Excluded (k+2) (audit t u n m rs) := by
  apply single_cases ht (count:=n)
  intro r hr c hc
  have e := List.all_eq_true.mp (List.mem_filter.mp hr).2 c hc
  exact ⟨.one,noPair_sound hu e⟩

def prune (t : GridTable) (rs : State) : GridTable :=
  tabulate 77 61 fun r =>
    ⟨(cell t r).live && !rs.any (containsEither r), (cell t r).weights⟩

theorem prune_ok {k t rs} (ok : Correct k t) (bad : Excluded k rs) :
    Correct k (prune t rs) := by
  apply tabulate_correct
  · intro r h
    have miss : rs.any (containsEither r) = false := by
      cases e : rs.any (containsEither r) with
      | false => rfl
      | true =>
        have ex : Excluded k [r] := reduceSingles (by simpa using e) bad
        exact False.elim (ex r (by simp) h)
    simp [ok.live_of_can r h,miss]
  · exact ok.column

def targets5 : State := [(28,3),(25,4)]
def targets6 : State :=
  [(64,2),(62,3),(61,3),(57,4),(56,4),(47,6),(30,12),(28,13),(25,15),(22,17)]

def up (k count : Nat) (rules : Array Rule) (t : GridTable) :=
  advance k 77 61 count rules t

def layer2 := up 1 2 rules2 initial
def layer3 := up 2 rules2.size rules3 layer2
def layer4 := up 3 rules3.size rules4 layer3
def cut5 := targets5
def layer5 := prune (up 4 rules4.size rules5 layer4) cut5
def cut6 := audit layer5 layer4 rules5.size rules4.size targets6
def layer6 := prune (up 5 rules5.size rules6 layer5) cut6
def layer7 := up 6 rules6.size rules7 layer6

theorem layer2_ok : Correct 2 layer2 := advance_ok initial_ok ..
theorem layer3_ok : Correct 3 layer3 := advance_ok layer2_ok ..
theorem layer4_ok : Correct 4 layer4 := advance_ok layer3_ok ..
theorem cut5_ok : Excluded 5 cut5 := Narrow.fixed5
theorem layer5_ok : Correct 5 layer5 := prune_ok (advance_ok layer4_ok ..) cut5_ok
theorem cut6_ok : Excluded 6 cut6 := audit_ok layer5_ok layer4_ok rules5.size rules4.size targets6
theorem layer6_ok : Correct 6 layer6 := prune_ok (advance_ok layer5_ok ..) cut6_ok
theorem layer7_ok : Correct 7 layer7 := advance_ok layer6_ok ..

/-! The covering step uses exchange of shores and inclusion only.
    The remaining two premises speak entirely about depth seven. -/
def short : State :=
  [(77,40),(75,41),(72,43),(70,44),(69,45),
   (67,46),(66,47),(65,48),(64,49),(62,50),
   (61,51),(60,52),(59,53),(58,54),(57,55)]

theorem covered : singles.all (fun r => short.any (containsEither r)) = true := by
  decide +kernel

theorem result_from_seven
    (first : SingleCases 7 layer7 rules7.size short)
    (second : PairCases 7 layer7 rules7.size 113 80 candidates) :
    Exact 10 113 80 ∧ Boundary 9 80 112 :=
  result_if (reduceSingles covered (single_cases layer7_ok first))
    (pair_cases layer7_ok second)

-- These diagnostics use the evaluator. The theorem above does not assume
-- any of these cardinalities.
def census (t : GridTable) :=
  let s := short.map fun r => (halfCuts t rules7.size r).length
  let p := candidates.map fun ij => (pairs t rules7.size 113 80 ij).length
  (s, p, s.sum, (p.filter (· > 0)).length, p.sum)

def report (t : GridTable) : IO Unit := do
  let (s,p,ns,nr,np) := census t
  IO.println s!"Single cuts by shape = {String.intercalate "," (s.map toString)}"
  IO.println s!"Joint cuts by root = {String.intercalate "," (p.map toString)}"
  IO.println s!"Single cuts = {ns}, nonempty roots = {nr}, joint cuts = {np}"

#eval cut5
#eval cut6
#eval report layer7
#print axioms Narrow.fixed5
#print axioms layer7_ok
#print axioms covered
#print axioms result_from_seven

end QGT.Sieve

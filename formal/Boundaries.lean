import Basis

namespace QGT

def Plan.thenRun {k l} (a : Plan k) (b : Plan l) : Plan (l+k) :=
  match a with
  | .done => b
  | .ask q f => .ask q (fun r => (f r).thenRun b)

theorem Plan.trace_length {k} (t : Plan k) (i j) : (t.trace i j).length = k := by
  induction t with
  | done => rfl
  | ask q f ih => simp [trace,ih]

theorem Plan.trace_then {k l} (t : Plan k) (u : Plan l) (i j) :
    (t.thenRun u).trace i j = t.trace i j ++ u.trace i j := by
  induction t with
  | done => rfl
  | ask q f ih => simp [thenRun,trace,ih]

def block : Script := readMasks "../certificates/block.txt" 11 11 5

theorem block_ok : check 5 block (full 11 11) = true := by decide +kernel

def ten : Plan 10 :=
  let t := interpret 5 block
  (t.pull (· / 11) (· / 11)).thenRun (t.pull (· % 11) (· % 11))

theorem ten_separates : Separates ten (Grid 113 80) := by
  intro i j a b h h' he
  unfold Grid at h h'
  simp only [ten, Plan.trace_then, Plan.trace_pull] at he
  obtain ⟨hi,lo⟩ := List.append_inj he (by rw [Plan.trace_length, Plan.trace_length])
  have hhi := verified block_ok (i := i/11) (j := j/11) (i' := a/11) (j' := b/11)
    (by unfold Grid; omega) (by unfold Grid; omega) hi
  have hlo := verified block_ok (i := i%11) (j := j%11) (i' := a%11) (j' := b%11)
    (by unfold Grid; omega) (by unfold Grid; omega) lo
  omega

theorem upper113 : Can 10 113 80 := ⟨ten,ten_separates⟩

theorem no_eight113 : ¬ Can 8 113 80 := fun h => (by decide : ¬ 113*80 ≤ 3^8) h.capacity

-- Adapted from F. Karpelevitch's CC BY 4.0 witness at Zenodo 23006289.
-- See NOTICE.md for the source, label assignment and reconstruction.
set_option maxHeartbeats 30000000 in
def neighbor : Script := readMasks "../certificates/80/tree.txt" 112 80 9

set_option maxHeartbeats 30000000 in
theorem neighbor_ok : check 9 neighbor (full 112 80) = true := by
  apply join <;> apply join <;> apply join <;> decide +kernel

theorem neighbor_separates : Separates (interpret 9 neighbor) (Grid 112 80) :=
  verified neighbor_ok

theorem exact112 : Exact 9 112 80 :=
  exact_succ ⟨_,neighbor_separates⟩ fun h => (by decide : ¬ 112*80 ≤ 3^8) h.capacity

-- The two pure branches adapt F. Karpelevitch's CC BY 4.0 witness.
-- See NOTICE.md for attribution.
set_option maxHeartbeats 30000000 in
def strategy : Script := readMasks "../certificates/92/tree.txt" 98 92 9

set_option maxHeartbeats 30000000 in
theorem strategy_ok : check 9 strategy (full 98 92) = true := by
  apply join <;> apply join <;> apply join <;> decide +kernel

theorem strategy_separates : Separates (interpret 9 strategy) (Grid 98 92) :=
  verified strategy_ok

theorem exact98 : Exact 9 98 92 :=
  exact_succ ⟨_,strategy_separates⟩ fun h => (by decide : ¬ 98*92 ≤ 3^8) h.capacity


theorem upper99 : Can 10 99 92 := add_one (by decide : 0 < 98) exact98.1
theorem no_eight99 : ¬ Can 8 99 92 := fun h => (by decide : ¬ 99*92 ≤ 3^8) h.capacity

/-- Parameters, positive proof and proposed root cover. Neither the cutoffs
    nor the wall shapes carry any hypothesis of infeasibility. -/
structure Problem where
  a : Nat
  b : Nat
  positive : 0 < a
  ordered : b ≤ a
  witness : Exact 9 a b
  maxima : List Nat
  walls : State

namespace Problem
def root (p : Problem) := p.a + 1
def start (p : Problem) := (p.root+1)/2
def singles (p : Problem) := blockers p.b p.start p.maxima
def candidates (p : Problem) := rows p.b p.start p.maxima
def Conclusion (p : Problem) := Exact 10 p.root p.b ∧ Boundary 9 p.b p.a

theorem candidate_unique (p : Problem) : p.candidates.Nodup := rows_nodup ..

theorem no_nine_if {p : Problem} (first : Excluded 8 p.singles)
    (second : PairLoss 7 p.root p.b p.candidates) : ¬ Can 9 p.root p.b :=
  boundary_reduction (ms:=p.maxima) first second

theorem result_if {p : Problem} (first : Excluded 8 p.singles)
    (second : PairLoss 7 p.root p.b p.candidates) : p.Conclusion :=
  adjacent p.positive p.ordered p.witness.1 (no_nine_if (p:=p) first second)
end Problem

def commonWalls : State :=
  [(67,46),(66,47),(65,48),(64,49),(62,50),(61,51),(60,52),(59,53),(58,54),(57,55)]

def batch80 : Problem :=
  ⟨112,80,by decide,by decide,exact112,
    [54,53,52,51,50,49,49,48,47,46,45,45,44,43,43,42,42,42,40,40],
    commonWalls ++ [(77,40),(75,41),(72,43),(70,44),(69,45)]⟩
def batch92 : Problem :=
  ⟨98,92,by decide,by decide,exact98,
    [61,60,59,58,57,56,56,54,53,52,51,50,49,49,48,47,46],commonWalls⟩

namespace batch80
-- Even without the numerical certificate the rectangular inequality
-- cuts the 4,617 first representatives down to 1,692.
theorem area_gate {c : Cut} (hc : c.parent = (113,80)) (u : c.u ≤ c.i) (g : Good 8 [c]) :
    (c.i,c.j) ∈ rows 80 57 (areaRows 113) :=
  eligible (a:=113) (b:=80) (ms:=areaRows 113)
    (overLimit_sound (by decide +kernel)) hc u g

theorem area_count : (rows 80 57 (areaRows 113)).length = 1692 := by
  rw [row_count]
  decide +kernel

theorem single_count : batch80.singles.length = 21 := by decide +kernel
theorem candidate_count : batch80.candidates.length = 270 := by
  unfold Problem.candidates
  rw [row_count]
  decide +kernel

#print axioms area_gate
#print axioms area_count
#print axioms single_count
#print axioms candidate_count
end batch80

namespace batch92
-- Even without the numerical certificate the rectangular inequality
-- cuts the 4,650 first representatives down to 1,658.
theorem area_gate {c : Cut} (hc : c.parent = (99,92)) (u : c.u ≤ c.i) (g : Good 8 [c]) :
    (c.i,c.j) ∈ rows 92 50 (areaRows 99) :=
  eligible (a:=99) (b:=92) (ms:=areaRows 99)
    (overLimit_sound (by decide +kernel)) hc u g

theorem area_count : (rows 92 50 (areaRows 99)).length = 1658 := by
  rw [row_count]
  decide +kernel

theorem single_count : batch92.singles.length = 18 := by decide +kernel
theorem candidate_count : batch92.candidates.length = 265 := by
  unfold Problem.candidates
  rw [row_count]
  decide +kernel

#print axioms area_gate
#print axioms area_count
#print axioms single_count
#print axioms candidate_count
end batch92

#print axioms block_ok
#print axioms ten_separates
#print axioms neighbor_ok
#print axioms neighbor_separates
#print axioms exact112
#print axioms no_eight113
#print axioms upper113
#print axioms strategy_ok
#print axioms strategy_separates
#print axioms exact98
#print axioms no_eight99
#print axioms upper99
#print axioms Problem.candidate_unique
#print axioms Problem.no_nine_if
#print axioms Problem.result_if
end QGT

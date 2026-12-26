import Lean
import Std
set_option linter.unusedVariables false

-- Distinct atomic propositions; each has a canonical proof for closing
-- the illustrative goals after the highlighted tactic.
inductive P : Prop where | mk
inductive Q : Prop where | mk
inductive R : Prop where | mk
inductive S : Prop where | mk

-- swap is defined here (not a core tactic in Lean 4.19.0).
open Lean Elab Tactic
elab "swap" : tactic => do
  match ← getGoals with
  | a :: b :: rest => setGoals (b :: a :: rest)
  | _ => throwError "two goals required"


def twice (n : Nat) : Nat := n + n
def pick (n : Nat) : Nat := match n with | 0 => 0 | k+1 => k
def countdown : Nat → Nat
  | 0 => 0
  | n+1 => countdown n

-- @entry swap
example : P ∧ Q ∧ R := by
  refine ⟨?_, ?_, ?_⟩
  swap -- @focus
  all_goals constructor


-- @entry exact h
example (h : P) : P ∧ Q ∧ R := by
  refine ⟨?_, ?_, ?_⟩
  exact h -- @focus
  all_goals constructor


-- @entry rotate_left
example : P ∧ Q ∧ R := by
  refine ⟨?_, ?_, ?_⟩
  rotate_left -- @focus
  all_goals constructor


-- @entry rotate_right
example : P ∧ Q ∧ R := by
  refine ⟨?_, ?_, ?_⟩
  rotate_right -- @focus
  all_goals constructor


-- @entry intro h
example (hr : R) : P → Q := by
  intro h -- @focus
  exact Q.mk


-- @entry revert h
example (hr : R) (h : P) : Q := by
  revert h -- @focus
  exact fun _ => Q.mk


-- @entry apply f
example (f : P → Q) : Q := by
  apply f -- @focus
  exact P.mk


-- @entry have h
example (f : P → Q) : Q := by
  have h : P := ?_ -- @focus
  · exact f h
  · exact P.mk


-- @entry left
example (hr : R) : P ∨ Q := by
  left -- @focus
  exact P.mk


-- @entry right
example (hr : R) : P ∨ Q := by
  right -- @focus
  exact Q.mk


-- @entry constructor
example (hr : R) : P ∧ Q := by
  constructor -- @focus
  · exact P.mk
  · exact Q.mk


-- @entry cases h
example (h : P ∨ Q) : R := by
  cases h -- @focus
  all_goals exact R.mk


-- @entry rw [h]
example (h : P ↔ Q) : P ∧ True := by
  rw [h] -- @focus
  exact ⟨Q.mk, trivial⟩


-- @entry simp [h]
example (h : P ↔ Q) : P ∧ True := by
  simp [h] -- @focus
  exact Q.mk


-- @entry induction n
example (A : Nat → Prop) (z : A 0)
    (s : ∀ k, A k → A (k+1)) (n : Nat) : A n := by
  induction n -- @focus
  case zero => exact z
  case succ k ih => exact s k ih


-- @entry repeat left
example : (P ∨ Q) ∨ R := by
  repeat left -- @focus
  exact P.mk


-- @entry all_goals
example : (P ∨ Q) ∧ (R ∨ S) := by
  constructor
  all_goals left -- @focus
  all_goals constructor


-- @entry any_goals
example : (P ∨ Q) ∧ Q ∧ (R ∨ S) := by
  refine ⟨?_, ?_, ?_⟩
  any_goals left -- @focus
  all_goals constructor


-- @entry first
example (h : R) : P ∧ Q := by
  first | exact h | constructor | skip -- @focus
  · exact P.mk
  · exact Q.mk


-- @entry <;>
example : ((P ∨ Q) ∧ (R ∨ P)) ∧ S := by
  constructor
  constructor <;> left -- @focus
  all_goals constructor


-- @entry parentheses
example : P := by
  (exact P.mk) -- @focus


-- @entry introMatch
example : P ∨ Q → Q ∨ P := by
  intro | Or.inl hp => exact Or.inr hp | Or.inr hq => exact Or.inl hq -- @focus


-- @entry match
example (h : P ∨ Q) : Q ∨ P := by
  match h with | Or.inl hp => exact Or.inr hp | Or.inr hq => exact Or.inl hq -- @focus


-- @entry open
example : Nat := by
  open Nat in exact zero -- @focus


-- @entry set_option
example : True := by
  set_option pp.universes true in trace_state -- @focus
  trivial


-- @entry if then else
example (b : Bool) : P ∨ Q := by
  if b then exact Or.inl P.mk else exact Or.inr Q.mk -- @focus


-- @entry if h then else
example (b : Bool) : b = true ∨ b = false := by
  if h : b then exact Or.inl h else exact Or.inr (by cases b <;> simp_all) -- @focus


-- @entry bullet
example : P ∧ Q := by
  constructor
  · exact P.mk -- @focus
  exact Q.mk


-- @entry and_intros
example : P ∧ Q ∧ R := by
  and_intros -- @focus
  all_goals constructor


-- @entry assumption
example (h : P) : P := by
  assumption -- @focus


-- @entry apply_assumption
example (f : P → Q) (h : P) : Q := by
  apply_assumption -- @focus
  exact h


-- @entry apply_rules
example (f : P → Q) (h : P) : Q := by
  apply_rules [f, h] -- @focus


-- @entry apply?
example (f : P → Q) (h : P) : Q := by
  apply? -- @focus


-- @entry exact?
example (h : P) : P := by
  exact? -- @focus


-- @entry apply_rfl
example : P ↔ P := by
  apply_rfl -- @focus


-- @entry eq_refl
example (n : Nat) : n = n := by
  eq_refl -- @focus


-- @entry rfl
example (n : Nat) : n = n := by
  rfl -- @focus


-- @entry rfl'
example (n : Nat) : twice n = n + n := by
  rfl' -- @focus


-- @entry as_aux_lemma
example : P := by
  as_aux_lemma => exact P.mk -- @focus


-- @entry by_cases
example (p : Prop) : True := by
  classical
  by_cases h : p -- @focus
  all_goals trivial


-- @entry case
example : P ∧ Q := by
  constructor
  case left => exact P.mk -- @focus
  exact Q.mk


-- @entry case'
example : (P ∨ Q) ∧ R := by
  constructor
  case' left => left -- @focus
  all_goals constructor


-- @entry next
example : P ∧ Q := by
  constructor
  next => exact P.mk -- @focus
  exact Q.mk


-- @entry change
example (n : Nat) : twice n = n + n := by
  change n + n = n + n -- @focus
  rfl


-- @entry classical
example (p : Prop) : p ∨ ¬p := by
  classical exact if h : p then Or.inl h else Or.inr h -- @focus


-- @entry clear
example (h : P) (hq : Q) : Q := by
  clear h -- @focus
  exact hq


-- @entry congr
example (a b : Nat) (h : a = b ∧ True) : Nat.succ a = Nat.succ b := by
  congr 1 -- @focus
  exact h.1


-- @entry contradiction
example (p : Prop) (h : p) (hn : ¬p) : Q := by
  contradiction -- @focus


-- @entry exfalso
example (h : False) : P := by
  exfalso -- @focus
  exact h


-- @entry exists
example : ∃ n : Nat, n = 0 ∧ P := by
  exists 0 -- @focus
  exact ⟨rfl, P.mk⟩


-- @entry expose_names
example : P → P := by
  intro
  expose_names -- @focus
  assumption


-- @entry false_or_by_contra
example (h : False) : P := by
  false_or_by_contra -- @focus
  exact h


-- @entry focus
example : P ∧ Q := by
  constructor
  focus exact P.mk -- @focus
  exact Q.mk


-- @entry funext
example (f g : Nat → Nat) (h : ∀ x, f x = g x) : f = g := by
  funext x -- @focus
  exact h x


-- @entry ext
example (f g : Nat → Nat) (h : ∀ x, f x = g x) : f = g := by
  ext x -- @focus
  exact h x


-- @entry ext1
example (f g : Nat → Nat) (h : ∀ x, f x = g x) : f = g := by
  ext1 x -- @focus
  exact h x


-- @entry apply_ext_theorem
example (f g : Nat → Nat) (h : ∀ x, f x = g x) : f = g := by
  apply_ext_theorem -- @focus
  intro x; exact h x


-- @entry fun_cases
example (n : Nat) : pick n ≤ n := by
  fun_cases pick n -- @focus
  all_goals simp_all [pick]


-- @entry fun_induction
example (n : Nat) : countdown n = 0 := by
  fun_induction countdown n -- @focus
  all_goals simp_all [countdown]


-- @entry generalize
example (n : Nat) : twice n = twice n := by
  generalize h : twice n = k -- @focus
  rfl


-- @entry guard_expr
example : P := by
  guard_expr (1+1 : Nat) = 2 -- @focus
  exact P.mk


-- @entry guard_hyp
example (h : P) : P := by
  guard_hyp h : P -- @focus
  exact h


-- @entry guard_target
example : P := by
  guard_target = P -- @focus
  exact P.mk


-- @entry have'
example (f : P → Q) : Q := by
  have' h : P := ?_ -- @focus
  · exact f h
  · exact P.mk


-- @entry haveI
example : Nonempty Nat := by
  haveI : Nonempty Nat := ⟨0⟩ -- @focus
  infer_instance


-- @entry infer_instance
example : Nonempty Nat := by
  infer_instance -- @focus


-- @entry injection
example (a b : Nat) (h : Nat.succ a = Nat.succ b) : P := by
  injection h -- @focus
  exact P.mk


-- @entry injections
example (a b : Nat) (h : some (some a) = some (some b)) : P := by
  injections -- @focus
  exact P.mk


-- @entry intros
example : P → Q → P := by
  intros -- @focus
  assumption


-- @entry iterate
example : (P ∨ Q) ∨ R := by
  iterate 2 left -- @focus
  exact P.mk


-- @entry let
example : Nat := by
  let x : Nat := 2 -- @focus
  exact x


-- @entry let rec
example : Nat := by
  let rec f : Nat → Nat := fun n => n -- @focus
  exact f 2


-- @entry let'
example : Nat := by
  let' x : Nat := 2 -- @focus
  exact x


-- @entry letI
example : Nonempty Nat := by
  letI : Nonempty Nat := ⟨0⟩ -- @focus
  infer_instance


-- @entry nofun
example : False → P := by
  nofun -- @focus


-- @entry nomatch
example (h : False) : P := by
  nomatch h -- @focus


-- @entry obtain
example (h : P ∧ Q) : P := by
  obtain ⟨hp, hq⟩ := h -- @focus
  exact hp


-- @entry rcases
example (h : P ∧ Q) : P := by
  rcases h with ⟨hp, hq⟩ -- @focus
  exact hp


-- @entry refine
example : P ∧ Q := by
  refine ⟨?_, ?_⟩ -- @focus
  all_goals constructor


-- @entry refine'
example : P ∧ Q := by
  refine' ⟨?_, ?_⟩ -- @focus
  all_goals constructor


-- @entry rename
example (h : P) : P := by
  rename P => hp -- @focus
  exact hp


-- @entry rename_i
example : P → P := by
  intro
  rename_i hp -- @focus
  exact hp


-- @entry repeat'
example : P ∧ Q ∧ R := by
  repeat' constructor -- @focus


-- @entry repeat1'
example : P ∧ Q ∧ R := by
  repeat1' constructor -- @focus


-- @entry replace
example (h : P) (f : P → Q) : Q := by
  replace h := f h -- @focus
  exact h


-- @entry rintro
example : P ∧ Q → P := by
  rintro ⟨hp, hq⟩ -- @focus
  exact hp


-- @entry run_tac
example : P := by
  run_tac Lean.Elab.Tactic.evalTactic (← `(tactic| exact P.mk)) -- @focus


-- @entry show
example (n : Nat) : twice n = n + n := by
  show n + n = n + n -- @focus
  rfl


-- @entry show_term
example : P ∧ Q := by
  show_term constructor -- @focus
  all_goals constructor


-- @entry specialize
example (h : P → Q) (hp : P) : Q := by
  specialize h hp -- @focus
  exact h


-- @entry split
example (b : Bool) : (if b then 1 else 1) = 1 := by
  split -- @focus
  all_goals rfl


-- @entry subst
example (x y : Nat) (h : x = y) : x + 1 = y + 1 := by
  subst y -- @focus
  rfl


-- @entry subst_eqs
example (x y : Nat) (h : x = y) : x + 1 = y + 1 := by
  subst_eqs -- @focus
  rfl


-- @entry subst_vars
example (x y : Nat) (h : x = y) : x + 1 = y + 1 := by
  subst_vars -- @focus
  rfl


-- @entry suffices
example (f : P → Q) : Q := by
  suffices h : P from f h -- @focus
  exact P.mk


-- @entry symm
example (x y : Nat) (h : x = y) : y = x := by
  symm -- @focus
  exact h


-- @entry symm_saturate
example (x y : Nat) (h : x = y) : y = x := by
  symm_saturate -- @focus
  assumption


-- @entry trivial
example : True := by
  trivial -- @focus


-- @entry try
example : P := by
  try left -- @focus
  exact P.mk


-- @entry try?
example : True := by
  try? -- @focus


-- @entry solve
example : P ∧ Q := by
  solve | constructor | exact ⟨P.mk, Q.mk⟩ -- @focus


-- @entry solve_by_elim
example (h : P) (f : P → Q) : Q := by
  solve_by_elim -- @focus


-- @entry fail_if_success
example : P := by
  fail_if_success left -- @focus
  exact P.mk


-- @entry done
example : True := by
  trivial
  done -- @focus


-- @entry skip
example : P := by
  skip -- @focus
  exact P.mk


-- @entry sleep
example : P := by
  sleep 0 -- @focus
  exact P.mk


-- @entry trace
example : P := by
  trace "hello" -- @focus
  exact P.mk


-- @entry dbg_trace
example : P := by
  dbg_trace "hello" -- @focus
  exact P.mk


-- @entry trace_state
example : P := by
  trace_state -- @focus
  exact P.mk


-- @entry unhygienic
example : ∀ n : Nat, n = n := by
  unhygienic intro -- @focus
  rfl


-- @entry with_reducible
example : True := by
  with_reducible trivial -- @focus


-- @entry with_reducible_and_instances
example : True := by
  with_reducible_and_instances trivial -- @focus


-- @entry with_unfolding_all
example (n : Nat) : twice n = n + n := by
  with_unfolding_all rfl -- @focus


-- @entry calc
example (x y z : Nat) (h : x = y) (k : y = z) : x = z := by
  calc x = z := h.trans k -- @focus


-- @entry delta
example (n : Nat) : twice n = n + n := by
  delta twice -- @focus
  rfl


-- @entry unfold
example (n : Nat) : twice n = n + n := by
  unfold twice -- @focus
  rfl


-- @entry dsimp
example (n m : Nat) (h : n + n = m) : twice n = m := by
  dsimp [twice] -- @focus
  exact h


-- @entry dsimp!
example (n m : Nat) (h : n = m) : pick (n+1) = m := by
  dsimp! [pick] -- @focus
  exact h


-- @entry dsimp?
example (n m : Nat) (h : n + n = m) : twice n = m := by
  dsimp? [twice] -- @focus
  exact h


-- @entry dsimp?!
example (n m : Nat) (h : n + n = m) : twice n = m := by
  dsimp?! [twice] -- @focus
  exact h


-- @entry rewrite
example (h : P ↔ Q) : P := by
  rewrite [h] -- @focus
  exact Q.mk


-- @entry erw
example (h : P ↔ Q) : P := by
  erw [h] -- @focus
  exact Q.mk


-- @entry rw?
example (x y : Nat) (h : x = y) : y = x := by
  rw? -- @focus


-- @entry rwa
example (h : P ↔ Q) (hq : Q) : P := by
  rwa [h] -- @focus


-- @entry simp!
example (n : Nat) : n + 0 = n ∧ P := by
  simp! -- @focus
  exact P.mk


-- @entry simp?
example (n : Nat) : n + 0 = n ∧ P := by
  simp? -- @focus
  exact P.mk


-- @entry simp?!
example (n : Nat) : n + 0 = n ∧ P := by
  simp?! -- @focus
  exact P.mk


-- @entry simp_all
example (n : Nat) : n + 0 = n ∧ P := by
  simp_all -- @focus
  exact P.mk


-- @entry simp_all!
example (n : Nat) : n + 0 = n ∧ P := by
  simp_all! -- @focus
  exact P.mk


-- @entry simp_all?
example (n : Nat) : n + 0 = n ∧ P := by
  simp_all? -- @focus
  exact P.mk


-- @entry simp_all?!
example (n : Nat) : n + 0 = n ∧ P := by
  simp_all?! -- @focus
  exact P.mk


-- @entry simpa
example (n m : Nat) (h : n = m) : n + 0 = m := by
  simpa using h -- @focus


-- @entry simpa!
example (n m : Nat) (h : n = m) : n + 0 = m := by
  simpa! using h -- @focus


-- @entry simpa?
example (n m : Nat) (h : n = m) : n + 0 = m := by
  simpa? using h -- @focus


-- @entry simpa?!
example (n m : Nat) (h : n = m) : n + 0 = m := by
  simpa?! using h -- @focus


-- @entry ac_nf
example (a b c d : Nat) (h : c + a + b = d) : a + (b + c) = d := by
  ac_nf -- @focus
  ac_nf at h


-- @entry ac_nf0
example (a b c : Nat) : a + (b + c) = c + a + b := by
  ac_nf0 -- @focus
  rfl


-- @entry ac_rfl
example (a b c : Nat) : a + (b + c) = c + a + b := by
  ac_rfl -- @focus


-- @entry omega
example (a b : Nat) (h : a < b) : a + 1 ≤ b := by
  omega -- @focus


-- @entry grind
example (x y : Nat) (h : x = y) : x+1 = y+1 := by
  grind -- @focus


-- @entry grind?
example (x y : Nat) (h : x = y) : x+1 = y+1 := by
  grind? -- @focus


-- @entry decide
example : 2 + 3 = 5 := by
  decide -- @focus


-- @entry native_decide
example : 2 + 3 = 5 := by
  native_decide -- @focus


-- @entry norm_cast
example (n m : Nat) (h : n = m ∧ True) : (n : Int) = (m : Int) := by
  norm_cast -- @focus
  exact h.1


-- @entry norm_cast0
example (n m : Nat) (h : n = m) : (n : Int) = (m : Int) := by
  norm_cast0 -- @focus
  assumption


-- @entry push_cast
example (n m : Nat) : ((n + m : Nat) : Int) = (n : Int) + m := by
  push_cast -- @focus
  rfl


-- @entry apply_mod_cast
example (n m : Nat) (h : (n : Int) ≤ m) : n ≤ m := by
  apply_mod_cast h -- @focus


-- @entry exact_mod_cast
example (n m : Nat) (h : n ≤ m) : (n : Int) ≤ (m : Int) := by
  exact_mod_cast h -- @focus


-- @entry assumption_mod_cast
example (n m : Nat) (h : n ≤ m) : (n : Int) ≤ (m : Int) := by
  assumption_mod_cast -- @focus


-- @entry rw_mod_cast
example (n m : Nat) (h : n = m) : (n : Int) = (m : Int) := by
  rw_mod_cast [h] at * -- @focus


-- @entry conv
example (n : Nat) : n + 0 = n := by
  conv => lhs; rw [Nat.add_zero] -- @focus


-- @entry conv'
example (n : Nat) : n + 0 = n := by
  conv' => rw [Nat.add_zero] -- @focus
  rfl


-- @entry get_elem_tactic
example (a : Array Nat) (i : Nat) (h : i < a.size) : i < a.size := by
  get_elem_tactic -- @focus


-- @entry get_elem_tactic_trivial
example (a : Array Nat) (i : Nat) (h : i < a.size) : i < a.size := by
  get_elem_tactic_trivial -- @focus


-- @entry decreasing_trivial
example (n : Nat) : n < n+1 := by
  decreasing_trivial -- @focus


-- @entry decreasing_trivial_pre_omega
example (n : Nat) (h : n ≠ 0) : n - 1 < n := by
  decreasing_trivial_pre_omega -- @focus


-- @entry decreasing_tactic
example (n : Nat) : n < n+1 := by
  decreasing_tactic -- @focus


-- @entry decreasing_with
example (n : Nat) : n < n+1 := by
  decreasing_with omega -- @focus


-- @entry simp_wf
example (n : Nat) : n + 0 = n := by
  simp_wf -- @focus


-- @entry clean_wf
example (n : Nat) : n + 0 = n := by
  clean_wf -- @focus
  rfl


-- @entry sizeOf_list_dec
example (a : Nat) (l : List Nat) (h : a ∈ l) : sizeOf a < sizeOf l := by
  sizeOf_list_dec -- @focus


-- @entry array_mem_dec
example (a : Nat) (l : Array Nat) (h : a ∈ l) : sizeOf a < sizeOf l := by
  array_mem_dec -- @focus


-- @entry array_get_dec
example (l : Array Nat) (i : Nat) (h : i < l.size) : sizeOf l[i] < sizeOf l := by
  array_get_dec -- @focus


-- @entry bv_decide
example (x : BitVec 8) : x ^^^ x = 0 := by
  bv_decide -- @focus


-- @entry bv_decide?
example (x y : BitVec 8) : (x &&& y) + (x ^^^ y) = x ||| y := by
  bv_decide? -- @focus


-- @entry bv_normalize
example (x : BitVec 8) : x ^^^ x = 0 := by
  bv_normalize -- @focus


-- @entry bv_omega
example (x : BitVec 8) : x.toNat < 256 := by
  bv_omega -- @focus


-- @entry refine_lift
example : P ∧ Q := by
  refine_lift ⟨?_, ?_⟩ -- @focus
  exact Q.mk
  exact P.mk

-- @entry refine_lift'
example : P ∧ Q := by
  refine_lift' ⟨?_, ?_⟩ -- @focus
  exact Q.mk
  exact P.mk

-- @entry nestedTactic
example : P := by
  { exact P.mk } -- @focus

-- @entry bv_check
example (x y : BitVec 8) : (x &&& y) + (x ^^^ y) = x ||| y := by
  bv_check "cached-proof.lrat" -- @focus


-- @entry have' :=
example : P := by
  have' h := P.mk -- @focus
  exact h

import Lean
import Std
-- These examples deliberately introduce sorryAx; NOT verified proofs.
-- @entry sorry
example : False := by
  sorry -- @focus

-- @entry admit
example : False := by
  admit -- @focus

-- @entry stop
example : False ∧ False := by
  constructor
  stop skip -- @focus

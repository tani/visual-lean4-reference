import Lean
import Lean.Server.InfoUtils
open Lean Elab

-- A bounded projection of the actual elaborated expression, not a reparsed string.
partial def visualTree (e : Expr) (fuel : Nat := 2) : MetaM Json := do
  let e ← instantiateMVars e
  let label := (← Meta.ppExpr e).pretty
  let leaf := Json.mkObj [("label", toJson label), ("op", toJson ""), ("children", toJson (#[] : Array Json))]
  if fuel == 0 then return leaf
  let f := e.getAppFn
  let args := e.getAppArgs
  let mk (op : String) (children : Array Expr) : MetaM Json := do
    let cs ← children.mapM fun a => visualTree a (fuel - 1)
    return Json.mkObj [("label", toJson label), ("op", toJson op), ("children", toJson cs)]
  if f.isConstOf ``And && args.size == 2 then return ← mk "かつ" args
  if f.isConstOf ``Or && args.size == 2 then return ← mk "または" args
  if f.isConstOf ``Iff && args.size == 2 then return ← mk "同値" args
  if f.isConstOf ``Not && args.size == 1 then return ← mk "否定" args
  if f.isConstOf ``Eq && args.size == 3 then return ← mk "等しい" (args.extract 1 3)
  if f.isConstOf ``Prod && args.size == 2 then return ← mk "組" args
  if f.isConstOf ``HAdd.hAdd && args.size >= 2 then return ← mk "加算" (args.extract (args.size-2) args.size)
  if f.isConstOf ``HMul.hMul && args.size >= 2 then return ← mk "乗算" (args.extract (args.size-2) args.size)
  if f.isConstOf ``LT.lt && args.size >= 2 then return ← mk "未満" (args.extract (args.size-2) args.size)
  if f.isConstOf ``LE.le && args.size >= 2 then return ← mk "以下" (args.extract (args.size-2) args.size)
  match e with
  | .forallE n d b bi =>
    if !b.hasLooseBVars then
      return ← mk (if ← Meta.isProp d then "なら" else "写像") #[d,b]
    else
      Meta.withLocalDecl n bi d fun x => mk "全称" #[d,b.instantiate1 x]
  | _ => return leaf

-- Extract one TacticInfo from the exact highlighted source range.
def extractStates (ctx : ContextInfo) (ti : TacticInfo) : IO Json := do
  let render (mc : MetavarContext) (gs : List MVarId) : IO Json := do
    let ctx := { ctx with mctx := mc }
    let pretty ← gs.mapM fun g => ctx.runMetaM {} do
      let pp ← Meta.ppGoal g
      pure pp.pretty
    let goals ← ctx.runMetaM {} do
      gs.mapM fun g => g.withContext do
        let mut hyps := #[]
        for decl in ← getLCtx do
          unless decl.isImplementationDetail do
            let ty ← Meta.ppExpr (← instantiateMVars decl.type)
            hyps := hyps.push (Json.mkObj [("name", toJson decl.userName.toString), ("type", toJson ty.pretty), ("tree", ← visualTree decl.type)])
        let target ← Meta.ppExpr (← instantiateMVars (← g.getType))
        pure <| Json.mkObj [("hyps", toJson hyps), ("target", toJson target.pretty), ("tree", ← visualTree (← g.getType)), ("id", toJson g.name.toString)]
    return Json.mkObj [("pretty", toJson pretty), ("goals", toJson goals)]
  let b ← render ti.mctxBefore ti.goalsBefore
  let a ← render ti.mctxAfter ti.goalsAfter
  return Json.mkObj [("before", b), ("after", a)]

def main (args : List String) : IO UInt32 := do
  let path := args.headD "Examples.lean"
  let input ← IO.FS.readFile path
  initSearchPath (← findSysroot)
  let inputCtx := Parser.mkInputContext input path
  let (header, ps, msgs) ← Parser.parseHeader inputCtx
  let opts := Elab.async.set {} false
  let (env, msgs) ← processHeader header opts msgs inputCtx
  let cs := Command.mkState env msgs opts
  let s ← IO.processCommands inputCtx ps cs
  if s.commandState.messages.hasErrors then
    for msg in s.commandState.messages.toList do
      IO.eprintln (← msg.toString)
    return 1
  let mut out := #[]
  for tree in s.commandState.infoState.trees do
    out ← tree.foldInfoM (fun ctx info acc => do
      match info with
      | .ofTacticInfo ti =>
        match ti.stx.getRange? (canonicalOnly := true) with
        | none => return acc
        | some r =>
          let text := input.extract r.start r.stop
          let p := inputCtx.fileMap.toPosition r.start
          let endp := inputCtx.fileMap.toPosition r.stop
          let ln := (input.splitOn "\n").getD (p.line - 1) ""
          -- Only a node spanning the complete highlighted tactic, not an inner child.
          if p.line == endp.line && ln.endsWith " -- @focus" &&
             text.trim == (ln.dropRight " -- @focus".length).trim then
            let st ← extractStates ctx ti
            return acc.push (Json.mkObj [
              ("line", toJson p.line), ("column", toJson p.column),
              ("endColumn", toJson endp.column), ("tactic", toJson text.trim),
              ("kind", toJson ti.stx.getKind.toString), ("states", st)])
          else return acc
      | _ => return acc) out
  IO.println (Json.compress (toJson out))
  return 0

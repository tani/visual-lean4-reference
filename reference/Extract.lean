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

-- Preserve expression structure (not just pretty-printed names). Lean's own
-- expression traversal below independently collects direct dependencies.
abbrev ExprGraphState := Std.HashMap Expr Nat × Array Json
partial def exprNode (e : Expr) : StateM ExprGraphState Nat := do
  if let some i := (← get).1[e]? then return i
  let arr (tag : String) (xs : Array Json) := Json.arr (#[toJson tag] ++ xs)
  let node ← match e with
    | .bvar i => pure (arr "bvar" #[toJson i])
    | .fvar i => pure (arr "fvar" #[toJson i.name.toString])
    | .mvar i => pure (arr "mvar" #[toJson i.name.toString])
    | .sort l => pure (arr "sort" #[toJson (toString l)])
    | .const n ls => pure (arr "const" #[toJson n.toString, toJson (ls.map toString)])
    | .app f a => pure (arr "app" #[toJson (← exprNode f), toJson (← exprNode a)])
    | .lam n d b bi => pure (arr "lam" #[toJson n.toString, toJson (reprStr bi), toJson (← exprNode d), toJson (← exprNode b)])
    | .forallE n d b bi => pure (arr "forall" #[toJson n.toString, toJson (reprStr bi), toJson (← exprNode d), toJson (← exprNode b)])
    | .letE n t v b nondep => pure (arr "let" #[toJson n.toString, toJson nondep, toJson (← exprNode t), toJson (← exprNode v), toJson (← exprNode b)])
    | .lit l => pure (arr "lit" #[toJson (reprStr l)])
    | .mdata _ b => pure (arr "mdata" #[toJson (← exprNode b)])
    | .proj n i b => pure (arr "proj" #[toJson n.toString, toJson i, toJson (← exprNode b)])
  let (m, nodes) ← get
  let i := nodes.size
  set (m.insert e i, nodes.push node)
  pure i

def exprJson (e : Expr) : Json :=
  let (root, (_, nodes)) := (exprNode e).run ({}, #[])
  Json.mkObj [("root", toJson root), ("nodes", toJson nodes)]

def rawMVars (e : Expr) : Array MVarId := (e.collectMVars {}).result

def rawFVars (e : Expr) : Array FVarId := (Lean.collectFVars {} e).fvarIds

-- One graph per observed tactic. Every node is a concrete entry of the
-- post-tactic MetavarContext, or an open goal with no assignment. Delayed
-- abstraction assignments are not confused with ordinary expression terms.
def extractAssignments (ctx : ContextInfo) (ti : TacticInfo) : IO Json := do
  let mc := ti.mctxAfter
  let ctx := {ctx with mctx := mc}
  ctx.runMetaM {} do
    let mut queue := ti.goalsBefore.toArray ++ ti.goalsAfter.toArray
    let mut seen : Std.HashSet MVarId := {}
    let mut nodes : Array Json := #[]
    let mut cursor := 0
    while cursor < queue.size do
      let g := queue[cursor]!
      cursor := cursor + 1
      if seen.contains g then continue
      seen := seen.insert g
      let gid := g.name.toString
      let decl? := mc.findDecl? g <|> ti.mctxBefore.findDecl? g
      match mc.getExprAssignmentCore? g with
      | some term =>
        let deps := rawMVars term
        queue := queue ++ deps
        let (pretty, checked, error) ← match decl? with
          | none => pure ("", false, "missing declaration")
          | some decl => Meta.withLCtx decl.lctx decl.localInstances do
            let pretty := (← Meta.ppExpr term).pretty
            -- Check the assignment in an isolated meta-context. Internal
            -- nodes may have transient declaration scopes; check the composed
            -- proof at the ORIGINAL before-goal separately below.
            let result ← try
              Meta.withNewMCtxDepth do
                let expanded ← instantiateMVars term
                let expected ← instantiateMVars decl.type
                Meta.check expanded
                let ty ← Meta.inferType expanded
                let ok ← Meta.isDefEq ty expected
                let error ← if ok then pure "" else pure s!"type: {← Meta.ppExpr ty}; expected: {← Meta.ppExpr expected}"
                pure (ok, error)
              catch e => pure (false, ← e.toMessageData.toString)
            pure (pretty, result.1, result.2)
        nodes := nodes.push <| Json.mkObj [
          ("id", toJson gid), ("kind", toJson "expr"), ("term", exprJson term),
          ("pretty", toJson pretty), ("typeChecked", toJson checked), ("checkError", toJson error),
          ("refs", toJson (deps.map (·.name.toString))),
          ("fvars", toJson ((rawFVars term).map (·.name.toString)))]
      | none =>
        match mc.getDelayedMVarAssignmentCore? g with
        | some d =>
          queue := queue.push d.mvarIdPending
          nodes := nodes.push <| Json.mkObj [
            ("id", toJson gid), ("kind", toJson "delayed"),
            ("pending", toJson d.mvarIdPending.name.toString),
            ("fvars", toJson (d.fvars.map exprJson))]
        | none =>
          nodes := nodes.push <| Json.mkObj [("id", toJson gid), ("kind", toJson "open")]
    -- Independently inspect the fully composed assignment from each actual
    -- original goal, in its pre-tactic local context. This avoids treating
    -- internal delayed-abstraction bookkeeping as user-visible goals.
    let rootChecks ← ti.goalsBefore.mapM fun g => do
      let some decl := ti.mctxBefore.findDecl? g | throwError "missing original goal declaration"
      Meta.withLCtx decl.lctx decl.localInstances do
        let expanded ← instantiateMVars (mkMVar g)
        let refs ← Meta.getMVars expanded
        let visibleRefs := ti.goalsAfter.filter fun h => refs.contains h
        let (checked, error) ← try
          Meta.withNewMCtxDepth do
            Meta.check expanded
            let ty ← Meta.inferType expanded
            let expected ← instantiateMVars decl.type
            let ok ← Meta.isDefEq ty expected
            let error ← if ok then pure "" else pure s!"type: {← Meta.ppExpr ty}; expected: {← Meta.ppExpr expected}"
            pure (ok, error)
          catch e => pure (false, ← e.toMessageData.toString)
        pure <| Json.mkObj [
          ("id", toJson g.name.toString), ("afterRefs", toJson (visibleRefs.map (·.name.toString))),
          ("typeChecked", toJson checked), ("checkError", toJson error),
          ("composed", toJson (← Meta.ppExpr expanded).pretty)]
    return Json.mkObj [("nodes", toJson nodes), ("rootChecks", toJson rootChecks)]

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
            hyps := hyps.push (Json.mkObj [("name", toJson decl.userName.toString), ("fid", toJson decl.fvarId.name.toString), ("type", toJson ty.pretty), ("tree", ← visualTree decl.type), ("value", toJson (← decl.value?.mapM fun v => Meta.ppExpr v <&> (·.pretty)))])
        let target ← Meta.ppExpr (← instantiateMVars (← g.getType))
        pure <| Json.mkObj [("hyps", toJson hyps), ("target", toJson target.pretty), ("tree", ← visualTree (← g.getType)), ("id", toJson g.name.toString)]
    return Json.mkObj [("pretty", toJson pretty), ("goals", toJson goals)]
  let b ← render ti.mctxBefore ti.goalsBefore
  let a ← render ti.mctxAfter ti.goalsAfter
  let assignments ← extractAssignments ctx ti
  return Json.mkObj [("before", b), ("after", a), ("assignments", assignments)]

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
          if !([`Lean.Parser.Tactic.tacticSeq, `Lean.Parser.Tactic.tacticSeq1Indented].contains ti.stx.getKind) && p.line == endp.line && ln.endsWith " -- @focus" &&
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

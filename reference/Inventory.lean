import Lean
import Std
open Lean Elab Tactic
open Lean.Elab.Tactic.Doc
open Lean.Parser.Tactic.Doc
#eval show MetaM Unit from do
  let ds ← allTacticDocs
  let env ← getEnv
  let docs ← ds.mapM fun d => do
    let alts ← aliases d.internalName
    return Json.mkObj [
      ("kind", toJson d.internalName.toString),
      ("name", toJson d.userName),
      ("tags", toJson (d.tags.toArray.map Name.toString)),
      ("aliases", toJson (alts.toArray.map Name.toString)),
      ("doc", toJson d.docString)]
  IO.FS.writeFile "inventory.json" (Json.compress (toJson docs))

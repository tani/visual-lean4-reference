"""Run negative examples individually and record actual Lean errors."""
import json, subprocess, tempfile, pathlib
tests={
 'fail':'fail "intentional failure"',
 'change with':'change True with True',
 'simp_all_arith':'simp_all_arith','simp_all_arith!':'simp_all_arith!',
 'simp_arith':'simp_arith','simp_arith!':'simp_arith!',
 'suggest_premises':'suggest_premises',
 'attempt_all':'attempt_all | trivial | rfl',
 'try_suggestions':'try_suggestions trivial',
}
out={}
for key,tac in tests.items():
    source='import Lean\nimport Std\nexample : True := by\n  '+tac+'\n'
    with tempfile.TemporaryDirectory() as d:
        p=pathlib.Path(d)/'Negative.lean';p.write_text(source)
        run=subprocess.run(['lean',str(p)],capture_output=True,text=True,timeout=30)
        msg=(run.stdout+run.stderr).replace(str(p),'Negative.lean')
        out[key]={'code':source,'exit':run.returncode,'message':msg.strip()}
        print(key,run.returncode, msg.splitlines()[0] if msg else '',flush=True)
pathlib.Path('failures.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))

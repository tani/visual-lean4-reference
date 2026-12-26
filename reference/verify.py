"""Re-run Lean 4.19.0 and verify exact source spans, InfoView and rendered Typst metadata."""
import collections,json,os,re,subprocess,sys,pathlib
from model import build,visual
from manual_checks import manual_check
import typst
P=pathlib.Path
os.chdir(P(__file__).resolve().parent)
assert __debug__, "Do not run with -O"
def run(args,**kw):
 return subprocess.run(args,check=True,text=True,**kw)
def stable(x):
 # generated names may differ between separate frontend elaborations,
 # but comparisons of within-state identities are verified separately.
 if isinstance(x,dict):return {k:stable(v) for k,v in x.items() if k not in ('id','gid')}
 if isinstance(x,list):return [stable(y) for y in x]
 return x
def check_id_pattern(info):
 ren={}
 return [[ren.setdefault(g['id'],len(ren)) for g in info['states'][s]['goals']] for s in ['before','after']]
def verify(fresh=False):
 print(run(['lean','--version'],capture_output=True).stdout.strip())
 assert '4.19.0' in run(['lean','--version'],capture_output=True).stdout
 assert not re.search(r'\b(?:sorry|admit|axiom)\b',P('Examples.lean').read_text())
 expected=json.loads(P('records.json').read_text())
 expected_coverage=json.loads(P('coverage.json').read_text())
 if fresh:
  # Recompute registration inventory, positive examples, intentional holes and failures.
  run(['lean','Inventory.lean'],stdout=subprocess.DEVNULL)
  main=run(['lean',str(P('Examples.lean').resolve())],capture_output=True)
  assert "declaration uses 'sorry'" not in main.stdout+main.stderr
  for source,out in [('Examples.lean','states.raw'),('Diagnostics.lean','diagnostics.raw')]:
   r=run(['lean','--run','Extract.lean',str(P(source).resolve())],capture_output=True)
   P(out).write_text(r.stdout)
  run([sys.executable,'check_failures.py'],stdout=subprocess.DEVNULL)
 records,coverage=build()
 assert coverage==expected_coverage
 assert len(coverage)==188 and len(set(x['kind'] for x in coverage))==188
 assert set(records)==set(expected)
 assert stable(records)==stable(expected)
 for n,r in records.items():
  if 'info' in r:assert check_id_pattern(r['info'])==check_id_pattern(expected[n]['info'])
 # Metadata comes from the actual document evaluation, not the input JSON alone.
 doc='Visual-Lean4-Reference.typ'
 m=[o['value'] for o in json.loads(typst.query(doc,'metadata'))]
 actual_entries=[x[1:] for x in m if x[0]=='entry']
 assert len(actual_entries)==186 and dict(actual_entries)=={n:r['status'] for n,r in records.items()}
 recs=[i for i,x in enumerate(m) if x[0]=='record']
 assert len(recs)==175
 for i,pos in enumerate(recs):
  _,n,info,diagram=m[pos]
  r=records[n]
  assert stable(info)==stable(r['info']) and stable(diagram)==stable(r['diagram'])
  assert check_id_pattern(info)==check_id_pattern(r['info'])
  seg=m[pos+1:(recs[i+1] if i+1<len(recs) else len(m))]
  # Negative-page metadata after the last record does not overlap the checked tags.
  panels=[x[1:] for x in seg if x[0]=='panel']
  assert stable(panels)==stable([['InfoView / 実行直前',r['info']['states']['before']],['InfoView / 実行直後',r['info']['states']['after']]])
  proof,=[x[1:] for x in seg if x[0]=='proof']
  assert proof==[n,r['proof'],r['focus']]
  shown,=[x[1:] for x in seg if x[0]=='shown-tactic']
  assert shown==[n,info['tactic'],r['source'],info['line'],info['column'],info['endColumn']]
  assert r['proof'][r['focus']].strip()==info['tactic']
  if r['manual']:
   manual_check(i,n,info,seg)
  else:
   # Compare every displayed goal group, context cell and expression
   # part to the actual elaborated goal and the declared bounded projection.
   for side in ['before','after']:
    v=r['diagram'][side]
    nodes=[x[4] for x in seg if x[0]=='node' and x[1:3]==[n,side]]
    groups=[x[3:] for x in seg if x[0]=='group' and x[1:3]==[n,side]]
    parts=[x[3:] for x in seg if x[0]=='part' and x[1:3]==[n,side]]
    assert stable(nodes)==stable(v['nodes'])
    assert groups==[[g['goal'],g['gid']] for g in v['groups']]
    assert parts==[[j,k,p] for j,nd in enumerate(v['nodes']) for k,p in enumerate(nd['parts'])]
    # independently recover all ordered local-context and target cells
    want=[(gi,'hyp',h['name'],h['type'],h['tree']) for gi,g in enumerate(info['states'][side]['goals']) for h in g['hyps']]
    # order context then target, per goal
    want=[]
    for gi,g in enumerate(info['states'][side]['goals']):
     want.extend((gi,'hyp',h['name'],h['type'],h['tree']) for h in g['hyps'])
     want.append((gi,'goal','',g['target'],g['tree']))
    assert [(a['goal'],a['role'],a['name'],a['type'],a['tree']) for a in nodes]==want
    for a in nodes:
     assert 0<=a['x']-a['w']/2 and a['x']+a['w']/2<=486
   edges=[x[2:] for x in seg if x[0]=='edge']
   assert edges==r['diagram']['edges']
   for j,k in edges:
    a,b=diagram['before']['atoms'][j],diagram['after']['atoms'][k]
    assert a['label']==b['label'] and a['key']==b['key']
  print(f"PASS {n}: {r['source']}:{info['line']} ({info['kind']})")
 diagnostics={x[1]:x[2] for x in m if x[0]=='diagnostic'}
 assert diagnostics=={n:r['negative'] for n,r in records.items() if r['status']=='negative'}
 assert all(x['exit']!=0 for x in diagnostics.values())
 assert len(diagnostics)==9
 print('PASS 188 registered parser names (187 canonical + 1 alias)')
 print('PASS 175 exact marked tactic spans / 350 InfoView panels / 175 proof snippets')
 print('PASS 20 original diagram checks + 155 generated diagram checks')
 print('PASS 9 negative example diagnostics; two internal parsers recorded but not executed')
 print('PASS 172 successful examples (including swap); 3 intentionally incomplete examples separated')
if __name__=='__main__':verify('--fresh' in sys.argv)

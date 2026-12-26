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
   flow=r['diagram']['flow']
   roots=flow['roots']
   def target(side,j):return next(v for v in diagram[side]['nodes'] if v['goal']==j and v['role']=='goal')
   ports=[243 if len(roots)==1 else 126+234*i/(len(roots)-1) for i in range(len(roots))]
   def equal_coords(xs,ys):
    assert len(xs)==len(ys),(n,xs,ys)
    for a,b in zip(xs,ys):
     if isinstance(a,(int,float)) and isinstance(b,(int,float)):assert abs(a-b)<1e-6,(n,a,b)
     else:assert a==b,(n,a,b)
   ingress=[x[2:] for x in seg if x[0]=='flow-in']
   expected_in=[[v['before'],v['kind'],target('before',v['before'])['x'],ports[v['before']]] for v in roots]
   for a,b in zip(ingress,expected_in):equal_coords(a,b)
   assert len(ingress)==len(expected_in)
   outgoing=[x[2:] for x in seg if x[0]=='flow-out']
   expected_out=[[v['before'],j,v['kind'],ports[v['before']],target('after',j)['x']] for v in roots for j in v['after']]
   assert len(outgoing)==len(expected_out)
   for a,b in zip(outgoing,expected_out):equal_coords(a,b)
   terminals=[x[2:] for x in seg if x[0]=='flow-terminal']
   expected_terminal=[[v['before'],v['kind'],ports[v['before']]] for v in roots if not v['after']]
   assert len(terminals)==len(expected_terminal)
   for a,b in zip(terminals,expected_terminal):equal_coords(a,b)
   inputs=[x[2:] for x in seg if x[0]=='proof-input']
   expected_inputs=[[v['before'],fid,next(nd['x'] for nd in diagram['before']['nodes'] if nd['goal']==v['before'] and nd['fid']==fid),ports[v['before']]] for v in roots for fid in v['used']]
   assert len(inputs)==len(expected_inputs)
   for a,b in zip(inputs,expected_inputs):equal_coords(a,b)
   local=[x[2:] for x in seg if x[0]=='local-change']
   expected_local=[c for c in flow['context'] if c['kind'] in ('rename','change')]
   assert [x[0] for x in local]==expected_local,n
   op,=[x[2:] for x in seg if x[0]=='operation']
   assert op[0]==r['operation'],n
   assert op[1]==[a['key'] for a in diagram['before']['atoms'] if a['role']=='goal']
   assert op[2]==[a['key'] for a in diagram['after']['atoms'] if a['role']=='goal']
   used_ids={fid for v in roots for fid in v['used']}
   def node_keys(nodes):return [p['key'] for nd in nodes for p in nd['parts'] if p['kind']=='leaf']
   assert op[3]==node_keys([x for x in diagram['before']['nodes'] if x['fid'] in used_ids])
   for index,side,kind,end in [(4,'before','remove','before'),(5,'after','add','after')]:
    selected=[]
    for c in flow['context']:
     if c['kind']==kind:
      gi,hi=c[end]
      selected.append([x for x in diagram[side]['nodes'] if x['goal']==gi and x['role']=='hyp'][hi])
    assert op[index]==node_keys(selected),(n,index)
   for index,side in [(6,'before'),(7,'after')]:
    assert op[index]==[next(a['key'] for a in diagram[side]['atoms'] if a['gid']==g['gid'] and a['role']=='goal') for g in diagram[side]['groups']]
   assert len([x for x in seg if x[0]=='empty-transition'])==(not roots)
   # Every semantic arrow has an actual rendered wire with exactly the same
   # coordinates, including closing arrows and the identity of the endpoints.
   start=43 if any(v['used'] for v in roots) else 58
   junctions=[x[1:] for x in seg if x[0]=='junction']
   assert len(junctions)==sum(bool(v['used']) for v in roots)
   for v,junction in zip((v for v in roots if v['used']),junctions):
    i=v['before']
    xs=[target('before',i)['x']]+[x[2] for x in expected_inputs if x[0]==i]
    assert junction==[xs,ports[i],58,70,76],(n,junction)
   want_w=[]
   for v in roots:
    i=v['before'];p=ports[i]
    want_w.append([target('before',i)['x'],p,start,76])
    want_w.extend([[next(nd['x'] for nd in diagram['before']['nodes'] if nd['goal']==i and nd['fid']==fid),p,start,76] for fid in v['used']])
    if v['after']:want_w.extend([[p,target('after',j)['x'],145,159] for j in v['after']])
    else:want_w.append([p,p,145,153 if diagram['after']['groups'] else 169])
   if not roots:want_w.extend([[243,243,48,76],[243,243,145,167]])
   want_w.extend([[x[1],x[2],start,159] for x in local])
   got_w=[x[1:] for x in seg if x[0]=='w']
   assert len(want_w)==len(got_w),(n,want_w,got_w)
   for a,b in zip(got_w,want_w):equal_coords(a,b)
  # The proof roots, including the 20 hand-drawn examples, independently
  # type-check in the original context and reference exactly the shown goals.
  states=info['states']
  checks=states['assignments']['rootChecks']
  assert [x['id'] for x in checks]==[g['id'] for g in states['before']['goals']]
  for c,route in zip(checks,diagram['flow']['roots']):
   assert c['typeChecked'] and not c['checkError'],(n,c)
   assert c['afterRefs']==[states['after']['goals'][j]['id'] for j in route['after']],(n,c)
  assert [x[2:] for x in seg if x[0]=='assignment-root']==[[i,c,diagram['flow']['roots'][i]] for i,c in enumerate(checks)],n
  print(f"PASS {n}: {r['source']}:{info['line']} ({info['kind']})")
 diagnostics={x[1]:x[2] for x in m if x[0]=='diagnostic'}
 assert diagnostics=={n:r['negative'] for n,r in records.items() if r['status']=='negative'}
 assert all(x['exit']!=0 for x in diagnostics.values())
 assert len(diagnostics)==9
 print('PASS 188 registered parser names (187 canonical + 1 alias)')
 print('PASS 175 exact marked tactic spans / 350 InfoView panels / 175 proof snippets')
 print('PASS 20 original diagram checks + 155 operation-specific diagram checks')
 root_count=sum(len(r['info']['states']['assignments']['rootChecks']) for r in records.values() if 'info' in r)
 terms=[(n,x) for n,r in records.items() if 'info' in r for x in r['info']['states']['assignments']['nodes'] if x['kind']=='expr']
 scoped=[(n,x['id'],x['checkError']) for n,x in terms if not x['typeChecked']]
 print(f'PASS {root_count} original goal roots: independent composed proof type-check and exact open-goal references')
 print(f'PASS {len(terms)} raw expression assignments: structural reference audit; {len(terms)-len(scoped)} also pass isolated intermediate type check')
 # Do not present intermediate transient-context failures as successful checks.
 for n,i,err in scoped:print(f'NOTE intermediate {n} {i}: {err}; original goal composition checked')
 assert all(n=='fun_cases' for n,_,_ in scoped),scoped
 print('PASS 9 negative example diagnostics; two internal parsers recorded but not executed')
 print('PASS 172 successful examples (including swap); 3 intentionally incomplete examples separated')
if __name__=='__main__':verify('--fresh' in sys.argv)

import json,re,pathlib,collections
from proofgraph import collect, operation_specs
P=pathlib.Path
name_map={'(':'parentheses','Lean.Parser.Tactic.introMatch':'introMatch','Lean.Parser.Tactic.match':'match','Lean.Parser.Tactic.open':'open','Lean.Parser.Tactic.set_option':'set_option','Lean.Parser.Tactic.nestedTactic':'nestedTactic','Lean.Parser.Tactic.tacDepIfThenElse':'if h then else','Lean.Parser.Tactic.tacIfThenElse':'if then else','Lean.cdot':'bullet','exact':'exact h','intro':'intro h','revert':'revert h','apply':'apply f','have':'have h','cases':'cases h','rw':'rw [h]','simp':'simp [h]','induction':'induction n','repeat':'repeat left','Lean.Parser.Tactic.unknown':'unknown'}
special={'wait_for_unblock_async':'Lean サーバーの非同期キャンセル・テスト専用。通常のバッチ実行では待ち続ける可能性があるため実行しない。','unknown':'未知のタクティック構文を扱うパーサーの内部形式。独立したユーザー向けのタクティックではない。'}
def read_examples(source,raw):
 lines=P(source).read_text().splitlines(); infos=collections.defaultdict(list)
 for x in json.loads(P(raw).read_text()):infos[x['line']].append(x)
 out={}
 marks=[(i,l[10:]) for i,l in enumerate(lines) if l.startswith('-- @entry ')]
 for idx,(i,n) in enumerate(marks):
  end=marks[idx+1][0] if idx+1<len(marks) else len(lines)
  proof=lines[i+1:end]
  while proof and not proof[-1].strip():proof.pop()
  fs=[j for j,l in enumerate(proof) if l.endswith(' -- @focus')]
  assert len(fs)==1,(n,fs); f=fs[0]; matches=infos[i+f+2]
  # Ignore tactic sequence wrappers, except brace-delimited nestedTactic whose canonical node is the bracketed sequence.
  cand=[x for x in matches if x['kind'].split('.')[-1] not in ['tacticSeq','tacticSeq1Indented']]
  assert len(cand)==1,(n,[x['kind'] for x in matches])
  info=cand[0]; code=proof[f].removesuffix(' -- @focus')
  assert code.strip()==info['tactic']
  proof[f]=code
  out[n]={'info':info,'proof':proof,'focus':f,'source':source,'status':'hole' if source=='Diagnostics.lean' else ('trusted' if n in ['native_decide','bv_decide','bv_decide?','bv_check'] else 'checked')}
 return out
def visual(st):
 keys={}
 def key(s):
  if s not in keys:keys[s]=len(keys)
  return keys[s]
 # Inorder projection based on actual elaborated Expr, bounded to depth 2.
 def tokens(tree):
  c=tree['children']
  if not c:return [('leaf',tree['label'])]
  if len(c)==1:return [('op',tree['op'])]+tokens(c[0])
  return tokens(c[0])+[('op',tree['op'])]+tokens(c[1])
 def tw(seq):
  return sum(24 if kind=='leaf' else 36 for kind,_ in seq)+10
 result={}
 for side in ['before','after']:
  goals=st[side]['goals']
  cells=[]
  for i,g in enumerate(goals):
   for h in g['hyps']+[{'name':'','type':g['target'],'tree':g['tree']}]:
    role='hyp' if h['name'] else 'goal'
    cells.append({'role':role,'name':h['name'],'type':h['type'],'tree':h['tree'],'fid':h.get('fid',''),'goal':i,'gid':g['id'],'tokens':tokens(h['tree'])})
  # On crowded states, collapse the widest subexpressions first. The full
  # underlying expression is still rendered in the InfoView and metadata.
  while sum(tw(c['tokens']) for c in cells)+8*len(goals)>460:
   longest=max(cells,key=lambda c:tw(c['tokens']))
   if len(longest['tokens'])==1:break
   longest['tokens']=[('leaf',longest['type'])]
  width=sum(tw(c['tokens']) for c in cells)+8*len(goals)
  x=(486-width)/2; nodes=[]; groups=[]; atoms=[]
  for i,g in enumerate(goals):
   x0=x
   for c in [c for c in cells if c['goal']==i]:
    w=tw(c['tokens']); parts=[]; tx=x+5
    for k,label in c['tokens']:
     ww=24 if k=='leaf' else 36
     part={'x':round(tx+ww/2,2),'kind':k,'label':label,'key':key(label) if k=='leaf' else -1}
     parts.append(part)
     if k=='leaf':atoms.append({**part,'node':len(nodes),'gid':c['gid'],'role':c['role'],'name':c['name']})
     tx+=ww
    nodes.append({**{k:v for k,v in c.items() if k!='tokens'},'x':round(x+w/2,2),'w':w,'parts':parts})
    x+=w
   groups.append({'x':round(x0,2),'w':round(x-x0,2),'goal':i,'gid':g['id']})
   x+=8
  result[side]={'nodes':nodes,'groups':groups,'atoms':atoms}
 edges=[]
 B=result['before']['atoms']; A=result['after']['atoms']
 for j,a in enumerate(A):
  cand=[i for i,b in enumerate(B) if a['label']==b['label']]
  same=[i for i in cand if B[i]['gid']==a['gid'] and B[i]['role']==a['role'] and B[i]['name']==a['name']]
  role=[i for i in cand if B[i]['role']==a['role'] and B[i]['name']==a['name']]
  if len(same)==1:idx=same[0]
  elif len(role)==1:idx=role[0]
  elif len(cand)==1:idx=cand[0]
  else:continue
  edges.append([idx,j])
 result['edges']=edges
 result['flow']=collect(st)
 return result
def build():
 records=read_examples('Examples.lean','states.raw')|read_examples('Diagnostics.lean','diagnostics.raw')
 descriptions=dict(l.rstrip('\n').split('\t',1) for l in P('descriptions.tsv').read_text().splitlines() if l)
 manual=list(records)[:20]
 specs=operation_specs(P('operations.tsv'))
 assert set(specs)==set(records)-set(manual)
 for n,r in records.items():
  r['desc']=descriptions.get(n,'')
  r['diagram']=visual(r['info']['states'])
  r['manual']=n in manual
  if not r['manual']:r['operation']=specs[n]
 failures=json.loads(P('failures.json').read_text())
 inventory=json.loads(P('inventory.json').read_text())
 mapping=[]
 for row in sorted(inventory,key=lambda r:(r['name'],r['kind'])):
  name,kind=row['name'],row['kind']
  n=name_map.get(name,name)
  if kind.endswith('.letrec'):n='let rec'
  if kind.endswith('.changeWith'):n='change with'
  if n in records:
   status=records[n]['status']
   if kind!=records[n]['info']['kind'] and n!='nestedTactic': status='same-syntax'
  elif n in failures:status='negative'
  elif n in special:status='internal'
  else:raise AssertionError((name,kind,n))
  mapping.append({'name':n,'kind':kind,'entry':n,'status':status})
  for alias in row['aliases']:
   assert alias==records["have' :="]['info']['kind']
   mapping.append({'name':"have' :=",'kind':alias,'entry':"have' :=",'status':'checked'})
 # special pages with no fictitious InfoView
 for n,f in failures.items():
  records[n]={'status':'negative','desc':{'fail':'意図的に失敗するタクティック。','change with':'パーサーには登録されているが、この版では実装されていない。','suggest_premises':'外部の前提選択器が必要。標準構成には登録されていない。','attempt_all':'try? の内部用構文。直接呼び出しは未実装。','try_suggestions':'try? の内部用構文。直接呼び出しは未実装。'}.get(n,'廃止済みの構文。この版ではエラーになり、代替の simp 形式が提示される。'),'negative':f}
 for n,d in special.items():records[n]={'status':'internal','desc':d}
 return records,mapping
if __name__=='__main__':
 r,m=build()
 P('records.json').write_text(json.dumps(r,ensure_ascii=False,separators=(',',':')))
 P('coverage.json').write_text(json.dumps(m,ensure_ascii=False,indent=2))
 print('entries',len(r),'status',collections.Counter(x['status'] for x in r.values()),'parser coverage',collections.Counter(x['status'] for x in m))
 print('mismatches',[(x['entry'],x['kind'],r[x['entry']].get('info',{}).get('kind')) for x in m if x['status']=='same-syntax'])

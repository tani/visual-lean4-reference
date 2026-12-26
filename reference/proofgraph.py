"""Interpret the actual Lean metavariable assignment graph, without guessing
goal lineage from equal pretty-printed expressions."""
from collections import deque

def leaves(term, tag):
    """Read the nodes reachable from the root of a structurally shared Expr DAG."""
    nodes=term['nodes']; root=term['root']
    assert isinstance(root,int) and 0<=root<len(nodes)
    children={'app':(1,2),'lam':(3,4),'forall':(3,4),'let':(3,4,5),'mdata':(1,),'proj':(3,)}
    atoms={'bvar','fvar','mvar','sort','const','lit'}
    seen=set(); found=[]; todo=[root]
    while todo:
        i=todo.pop()
        if i in seen:continue
        seen.add(i)
        node=nodes[i]; kind=node[0]
        assert kind in atoms or kind in children
        if kind==tag:found.append(node[1])
        for pos in children.get(kind,()):
            child=node[pos]
            assert isinstance(child,int) and 0<=child<i,(i,child)
            todo.append(child)
    assert len(seen)==len(nodes), "Unreachable expression DAG nodes"
    return found

def collect(states):
    before,after=states['before']['goals'],states['after']['goals']
    nodes=states['assignments']['nodes']
    graph={v['id']:v for v in nodes}
    assert len(graph)==len(nodes)
    after_ids=[g['id'] for g in after]
    for v in nodes:
        if v['kind']=='expr':
            assert set(leaves(v['term'],'mvar'))==set(v['refs']),v['id']
            assert set(leaves(v['term'],'fvar'))==set(v['fvars']),v['id']
            assert all(d in graph for d in v['refs'])
        elif v['kind']=='delayed':
            assert v['pending'] in graph
        else: assert v['kind']=='open'
    # Use the actual graph; delayed abstraction is an edge to a pending metavariable.
    def closure(i):
        seen=set(); queue=deque([i])
        while queue:
            j=queue.popleft()
            if j in seen:continue
            seen.add(j)
            v=graph[j]
            queue.extend(v['refs'] if v['kind']=='expr' else [v['pending']] if v['kind']=='delayed' else [])
        return seen
    roots=[]; context=[]; all_reachable=set()
    for i,b in enumerate(before):
        bid=b['id']; root=graph[bid]; reach=closure(bid); all_reachable |= reach
        targets=[j for j,g in enumerate(after) if g['id'] in reach]
        assigned=[graph[k] for k in graph if k in reach and graph[k]['kind']=='expr']
        used=set().union(*(set(v['fvars']) for v in assigned)) if assigned else set()
        holes=any('sorryAx' in leaves(v['term'],'const') for v in assigned)
        extra=[k for k in graph if k in reach and graph[k]['kind']=='open' and k not in after_ids]
        assert root['kind']!='open' or bid in after_ids, ('unassigned disappearing goal',bid)
        assert not (root['kind']=='open' and targets!=[after_ids.index(bid)])
        kind='retain' if root['kind']=='open' else 'hole' if holes else 'transform' if targets else 'pending' if extra else 'close'
        # An identity route can still have changed display/locals (e.g. rename).
        if kind=='retain' and targets:
            a=after[targets[0]]
            if (b['target'],b['hyps'])!=(a['target'],a['hyps']): kind='update'
        roots.append({'before':i,'kind':kind,'after':targets,'used':[h['fid'] for h in b['hyps'] if h['fid'] in used],
                      'openOutside':len(extra),'assigned':len(assigned),'sorry':holes})
        for j in targets:
            a=after[j]
            old={h['fid']:h for h in b['hyps']}; new={h['fid']:h for h in a['hyps']}
            for k,h in enumerate(b['hyps']):
                if h['fid'] in new:
                    v=new[h['fid']]; l=next(t for t,w in enumerate(a['hyps']) if w['fid']==h['fid'])
                    change='same' if h==v else 'rename' if h['type']==v['type'] and h['value']==v['value'] else 'change'
                    context.append({'before':[i,k],'after':[j,l],'kind':change})
                else:context.append({'before':[i,k],'after':[j,-1],'kind':'remove'})
            for l,v in enumerate(a['hyps']):
                if v['fid'] not in old: context.append({'before':[i,-1],'after':[j,l],'kind':'add'})
    assert set(after_ids)<=all_reachable, ('unreachable after goals',set(after_ids)-all_reachable)
    assert all(graph[g]['kind']=='open' for g in after_ids)
    # An independent check uses Lean's own instantiateMVars/getMVars on the
    # composed proof and Meta.check + isDefEq under the ORIGINAL goal context.
    checks=states['assignments']['rootChecks']
    assert [c['id'] for c in checks]==[g['id'] for g in before]
    for root,c in zip(roots,checks):
        assert c['typeChecked'] and not c['checkError'], c
        assert c['afterRefs']==[after_ids[j] for j in root['after']], c
    return {'roots':roots,'context':context}

def operation_specs(path):
    rows=[l.split('\t') for l in path.read_text().splitlines() if l]
    assert all(len(row)==4 for row in rows)
    specs={n:{'mode':mode,'label':label,'variant':variant} for n,mode,label,variant in rows}
    assert len(rows)==len(specs)==155
    return specs

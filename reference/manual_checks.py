"""Independent structural checks preserved for the twenty original illustrations."""
def tokens(t):
    if t.startswith("A "):
        return ["P",{
            "A 0":"ゼロ","A n":"n のとき",
            "A n✝":"n✝","A (n✝ + 1)":"n✝ の次"}[t]]
    lut={"P":"P","Q":"Q","R":"R","S":"S","∧":"かつ","∨":"または",
         "→":"なら","↔":"同値","True":"常に真"}
    return [lut[a] for a in t.replace("(","").replace(")","").split()]

def graphic(items,after):
    marks=[]
    for v in items:
        if v[0] not in ("p","t"): continue
        kind,x,y,k=v
        if y!=(174 if after else 30):continue
        if kind=="p":marks.append((x,"PQRS"[k]))
        elif k in ["かつ","なら","または","同値","常に真","ゼロ","n のとき","n✝","n✝ の次"]:
            marks.append((x,k))
    return [k for _,k in sorted(marks)]

def typed(st):
    return [([v["type"] for v in g["hyps"]],g["target"]) for g in st["goals"]]
def projection(n,st,after):
    if n=="induction n":
        common=["Nat → Prop","A 0","∀ (k : Nat), A k → A (k + 1)"]
        assert [c for c,g in st]==([common,common+["Nat","A n✝"]] if after else [common+["Nat"]])
        return tokens(st[0][1])+(tokens(st[1][0][-1])+tokens(st[1][1]) if after else [])
    if n in ("exact h","first"):
        h="R" if n=="first" else "P"
        assert all(c==[h] for c,g in st)
        return ([] if after else [h])+sum([tokens(g) for c,g in st],[])
    return sum([tokens(t) for c,g in st for t in c+[g]],[])

# Independent expectations on ordered local-context types and goal types.
expect=[
 ("P;Q;R","Q;P;R"),("P:P;P:Q;P:R","P:Q;P:R"),
 ("P;Q;R","Q;R;P"),("P;Q;R","R;P;Q"),
 ("R:P → Q","R,P:Q"),("R,P:Q","R:P → Q"),
 ("P → Q:Q","P → Q:P"),("P → Q:Q","P → Q,P:Q;P → Q:P"),
 ("R:P ∨ Q","R:P"),("R:P ∨ Q","R:Q"),
 ("R:P ∧ Q","R:P;R:Q"),("P ∨ Q:R","P:R;Q:R"),
 ("P ↔ Q:P ∧ True","P ↔ Q:Q ∧ True"),("P ↔ Q:P ∧ True","P ↔ Q:Q"),
 ("A n","A 0;A (n✝ + 1)"),("(P ∨ Q) ∨ R","P"),
 ("P ∨ Q;R ∨ S","P;R"),("P ∨ Q;Q;R ∨ S","P;Q;R"),
 ("R:P ∧ Q","R:P;R:Q"),("(P ∨ Q) ∧ (R ∨ P);S","P;R;S")]
# For the simple moves, check that each displayed incoming arrow starts
# at the symbol corresponding to the one it reaches.
origin={0:[1,0,2],1:[2,3],2:[1,2,0],3:[2,0,1],
        4:[0,1,2],5:[0,1,2],6:[0,1,0],
        8:[0,1],9:[0,2],10:[0,1,0,2],11:[0,2,1,2]}
def manual_check(i,name,info,items):
    for a,key in enumerate(("before","after")):
        st=typed(info["states"][key])
        sig=";".join((",".join(c)+":" if c and name!="induction n" else "")+g for c,g in st)
        assert sig==expect[i][a],(name,sig,expect[i][a])
        got=graphic(items,a)
        want=projection(name,st,a)
        assert got==want,(name,key,got,want)
    if i in origin:
        pts=lambda y: sorted((v[1],v[3]) for v in items if v[0]=="p" and v[2]==y)
        before,after=pts(30),pts(174)
        wires=sorted((v[2],v[1]) for v in items if v[0]=="w" and v[3:]==[48,156])
        assert len(wires)==len(after)==len(origin[i]),name
        for (z,x),(out,k),j in zip(wires,after,origin[i]):
            assert z==out and (x,k)==before[j],(name,x,z,k)
    # Inspect the actual metavariable IDs for unchanged goals.
    before=[g["id"] for g in info["states"]["before"]["goals"]]
    after=[g["id"] for g in info["states"]["after"]["goals"]]
    if i<4:
        order=[[1,0,2],[1,2],[1,2,0],[2,0,1]][i]
        assert after==[before[j] for j in order],name
    if name=="any_goals":
        assert before[1]==after[1],name
        assert len([v for v in items if v[0]=="t" and v[-1]=="失敗"])==1
    if name=="<;>":
        assert before[-1]==after[-1],name
    if name=="have h":
        # The formula P is specified by the command, not inherited from
        # the old context; the continuation and side goal are different.
        assert info["tactic"]=="have h : P := ?_"
        assert [h["name"] for h in info["states"]["after"]["goals"][0]["hyps"]]==["f","h"]
        assert [h["name"] for h in info["states"]["after"]["goals"][1]["hyps"]]==["f"]
        assert sorted(v[1:] for v in items if v[0]=="w")==sorted([
            [140,63,48,156],[140,331,48,156],[345,206,48,156],
            [447,141,98,156],[447,442,98,156]])

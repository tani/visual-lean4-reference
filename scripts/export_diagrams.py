"""Export the original Typst figures, without the surrounding PDF layout."""
from pathlib import Path
import json, sys, typst
from xml.etree import ElementTree as ET
src=Path(sys.argv[1]).resolve()
output=Path(sys.argv[2]).resolve()
output.mkdir(parents=True,exist_ok=True)
s=(src/'Visual-Lean4-Reference.typ').read_text()
records=json.loads((src/'records.json').read_text())
start=s.index('#let entry(t,desc,code,fig)')
end=s.index('#let seq(',start)
head=s[:start]
head+='''
#set page(width:486pt,height:268pt,margin:0pt,footer:none)
#let entry(t,desc,code,fig) = {
  pagebreak(weak:true)
  assert(code==records.at(t).info.tactic)
  metadata(("web-entry",t))
  block(width:100%,height:268pt,stroke:0.7pt+pale,radius:5pt)[
    #at(11,8,label-small("実行前"))
    #at(0,30,block(width:486pt,height:213pt,fig))
    #at(11,247,label-small("実行後"))
  ]
}
'''
body=s[end:s.index('#let negative-page',end)]
manual=s[s.index('#seq("swap"'):s.index('#for (t,r) in records.pairs()',s.index('#seq("swap"'))]
endcode='''
#for (t,r) in records.pairs() {
  if "info" in r and not r.manual {entry(t,r.desc,r.info.tactic,auto-fig(t))}
}
'''
temp=output.parent/'diagram-export.typ'
temp.write_text(head+body+manual+endcode)
pages=typst.compile(str(temp),format="svg")
print(type(pages),len(pages))
assert isinstance(pages,list)
names=[k for k,v in records.items() if 'info' in v]
meta=json.loads(typst.query(str(temp), "metadata"))
actual=[m["value"][1] for m in meta if m.get("value",[])[0:1]==["web-entry"]]
assert actual==names, (actual,names)
# Verify the actual SVG-rendering document emits the same assignment-edge
# metadata as the source record; the arrow rendering is the same Typst code
# that the PDF verifier inspects.
from collections import defaultdict
metadata=defaultdict(list)
for x in meta:
    v=x.get("value",[])
    if isinstance(v,list) and len(v)>1 and v[0] in ("operation","flow-in","flow-out","flow-terminal","proof-input","empty-transition"):
        metadata[v[1]].append(v)
for n in names:
    r=records[n]
    if r["manual"]:continue
    flow=r["diagram"]["flow"]["roots"]
    ms=metadata[n]
    assert [x[2] for x in ms if x[0]=="operation"]==[r["operation"]]
    assert [(x[2],x[3]) for x in ms if x[0]=="flow-in"]==[(v["before"],v["kind"]) for v in flow]
    assert [(x[2],x[3],x[4]) for x in ms if x[0]=="flow-out"]==[(v["before"],j,v["kind"]) for v in flow for j in v["after"]]
    assert [(x[2],x[3]) for x in ms if x[0]=="flow-terminal"]==[(v["before"],v["kind"]) for v in flow if not v["after"]]
    assert [(x[2],x[3]) for x in ms if x[0]=="proof-input"]==[(v["before"],fid) for v in flow for fid in v["used"]]
    assert len([x for x in ms if x[0]=="empty-transition"])==(not flow)
print("PASS: 155 SVG operation diagrams carry exactly the observed assignment routes")

assert len(names)==len(pages)==175,(len(names),len(pages))
for i,(name,page) in enumerate(zip(names,pages)):
    ET.fromstring(page)
    (output/f'{i:03}.svg').write_bytes(page)
print(f'Exported {len(pages)} native Typst SVGs; {sum(map(len,pages)):,} bytes')
temp.unlink()

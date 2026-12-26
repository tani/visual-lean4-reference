// The middle illustration is hand-authored by operation family. Its operands
// are the actual geometrical keys of the observed goal and used assumptions.
// The outer arrows come exclusively from the metavariable assignment graph.
#let draw-state(t,r,side,y) = {
  let d=r.diagram
  let st=d.at(side)
  let changes=d.flow.context
  for g in st.groups {
    metadata(("group",t,side,g.goal,g.gid))
    at(g.x,y - 16,rect(width:g.w*1pt,height:40pt,radius:6pt,stroke:0.8pt+pale,fill:white))
    if st.groups.len()>1 {txt(g.x+g.w/2,y + (if side=="before" {-25}else{33}),"枝 "+str(g.goal + 1),n:9,w:g.w,c:ink)}
  }
  for (i,n) in st.nodes.enumerate() {
    metadata(("node",t,side,i,n))
    let same-goal = st.nodes.filter(v=>v.goal==n.goal and v.role=="hyp")
    let hi = same-goal.position(v=>v.fid==n.fid)
    let events = if n.role=="goal" {()} else if side=="before" {
      changes.filter(c=>c.before==(n.goal,hi)).map(c=>c.kind)
    } else {changes.filter(c=>c.after==(n.goal,hi)).map(c=>c.kind)}
    let used = side=="before" and n.role=="hyp" and d.flow.roots.at(n.goal).used.contains(n.fid)
    let marked = if side=="before" and events.contains("remove") and not events.contains("same") {red}
      else if side=="after" and events.contains("add") and not events.contains("same") {teal}
      else if events.contains("rename") or events.contains("change") {rgb("#95701f")} else {none}
    if n.role=="goal" {
      at(n.x - n.w/2 + 3,y - 13,rect(width:(n.w - 6)*1pt,height:26pt,radius:5pt,stroke:1.7pt+ink,fill:white))
    } else if marked!=none or used or n.parts.len()>1 {
      at(n.x - n.w/2 + 3,y - 13,rect(width:(n.w - 6)*1pt,height:26pt,radius:5pt,
        stroke:0.9pt+(if marked!=none {marked}else if used {teal}else{pale}),
        fill:if marked==red {rgb("#fff2ed")}else if marked==teal or used {rgb("#eaf6f2")}else{white}))
    }
    for (pi,p) in n.parts.enumerate() {
      metadata(("part",t,side,i,pi,p))
      if p.kind=="leaf" {glyph(p.x,y,p.key)}
      else {txt(p.x,y,p.label,n:8.6,w:36)}
    }
    let s=if n.role=="goal" {"目標"} else {if n.w < 50 and n.name.len()>4 {n.name.slice(0,3)+"…"}else if n.name.len()>7 {n.name.slice(0,6)+"…"}else{n.name}}
    txt(n.x,y + 18.5,s,n:9,w:n.w,c:if marked!=none {marked}else{muted})
    if marked!=none {
      metadata(("context-mark",t,side,i,events))
      if side=="after" and events.contains("add") {txt(n.x+n.w/2 - 4,y - 12,"+",c:teal,n:9,w:12)}
      if side=="before" and events.contains("remove") and not events.contains("same") {txt(n.x+n.w/2 - 4,y - 12,"×",c:red,n:9,w:12)}
    }
  }
}
#let horizontal-arrow(x,y,z,c:teal) = {
  at(x,y,line(end:((z - x - 5)*1pt,0pt),stroke:1.3pt+c))
  at(z - 5,y - 3,polygon((0pt,0pt),(6pt,3pt),(0pt,6pt),fill:c))
}
#let pict-cell(x,y,k,fill:white,stroke:ink) = {
  at(x - 13,y - 13,rect(width:26pt,height:26pt,radius:3pt,fill:fill,stroke:1.1pt+stroke))
  glyph(x,y,k)
}
#let tiny-hole(x,y,c:ink) = at(x - 12,y - 12,rect(width:24pt,height:24pt,radius:3pt,stroke:(paint:c,thickness:1.2pt,dash:"dashed"),fill:white))
#let tiny-label(x,y,t,c:muted) = txt(x,y,t,n:9,w:85,c:c)
#let draw-motif(mode,ka,kb,kc,variant,bk,ak,uk,removed,added,bheads,aheads,closed,empty) = {
  let y=104
  let green=rgb("#eaf6f2")
  let gray=rgb("#f1f5f7")
  let k2=kb
  let dot(x,c:teal) = at(x - 3,y - 3,circle(radius:3pt,fill:c))
  let tick(x,yy:y) = txt(x,yy,"✓",c:teal,n:15,w:24)
  let cross(x,yy:y) = txt(x,yy,"×",c:red,n:15,w:24)
  let double(x, k, l) = {pict-cell(x - 14,y,k);pict-cell(x + 14,y,l)}
  if empty {
    tiny-hole(181,y);cross(181);horizontal-arrow(198,y,281);tick(305)
  } else if mode=="plug" {
    glyph(190,y,uk.at(0,default:ka));horizontal-arrow(203,y,236);tiny-hole(251,y);horizontal-arrow(267,y,292);pict-cell(309,y,ka,fill:green);tick(329)
  } else if mode=="reflect" {
    glyph(189,y - 12,ka);glyph(189,y + 12,ka);horizontal-arrow(204,y,237);pict-cell(253,y,ka,fill:green);horizontal-arrow(270,y,303);tick(319)
  } else if mode=="apply" {
    pict-cell(180,y,ka);horizontal-arrow(197,y,225)
    at(228,y - 15,rect(width:56pt,height:30pt,radius:4pt,fill:white,stroke:1pt+ink))
    glyph(241,y,ka);glyph(270,y,kb);horizontal-arrow(285,y,308);tiny-hole(323,y)
  } else if mode=="branch" or mode=="induct" or mode=="split" {
    let outs=if aheads.len()>0 {aheads}else{(bk.at(0,default:ka),bk.at(1,default:kb))}
    let count=calc.min(3,outs.len())
    if mode=="split" and bk.len()>1 {
      at(158,y - 16,rect(width:53pt,height:32pt,stroke:1.2pt+ink,radius:3pt))
      glyph(172,y,bk.at(0));glyph(198,y,bk.at(1))
    } else {pict-cell(180,y,ka)}
    if count==3 {
      horizontal-arrow(215,y,241)
      for j in range(3) {
        let xx=258+j*32
        tiny-hole(xx,y);glyph(xx,y,outs.at(j))
      }
    } else {for j in range(count) {
      let yy=y + (j - (count - 1)/2)*26
      at(if mode=="split" and bk.len()>1 {211}else{193},y,line(end:((if mode=="split" and bk.len()>1 {49}else{67})*1pt,(yy - y)*1pt),stroke:1pt+teal))
      if closed {pict-cell(277,yy,outs.at(j),fill:green);tick(302,yy:yy)}
      else {tiny-hole(277,yy);glyph(277,yy,outs.at(j))}
    }
    }
    if mode=="induct" {tiny-label(330,y+12,"帰納仮定",c:teal)}
    if variant.contains("順序") {tiny-label(325,y - 10,"順序")}
  } else if mode=="unpack" or mode=="expand" {
    at(167,y - 17,rect(width:48pt,height:34pt,radius:3pt,stroke:1.3pt+ink,fill:gray));glyph(191,y,removed.at(0,default:uk.at(0,default:ka)))
    horizontal-arrow(220,y,252)
    at(258,y - 18,rect(width:68pt,height:36pt,radius:3pt,stroke:(paint:teal,thickness:1.1pt,dash:"dashed")))
    glyph(276,y,added.at(0,default:ka));glyph(305,y,added.at(1,default:kb))
    if variant.contains("反復") or variant.contains("再帰") {at(267,y - 23,line(length:46pt,stroke:1pt+teal))}
  } else if mode=="normalize" or mode=="reorder" {
    let lhs=bk.slice(0,calc.min(3,bk.len()))
    let rhs=if ak.len()>0 {ak.slice(0,calc.min(3,ak.len()))} else {if mode=="reorder" {lhs.sorted()}else{(ka,)}}
    for (i,k) in lhs.enumerate() {glyph(191 + (i - (lhs.len() - 1)/2)*25,y,k)}
    horizontal-arrow(232,y,262)
    for (i,k) in rhs.enumerate() {glyph(298+(i - (rhs.len() - 1)/2)*25,y,k)}
    if closed {tick(337)}
    if mode=="normalize" and lhs.len()>rhs.len() {txt(225,y - 12,"−",c:red,n:12,w:20)}
  } else if mode=="rewrite" or mode=="replace" or mode=="flip" {
    at(165,y - 16,rect(width:58pt,height:32pt,radius:4pt,stroke:1pt+ink))
    glyph(180,y,ka);glyph(207,y,kb);horizontal-arrow(229,y,262)
    at(268,y - 16,rect(width:58pt,height:32pt,radius:4pt,stroke:1pt+teal,fill:green))
    glyph(283,y,if mode=="flip" {kb}else{kc});glyph(310,y,if mode=="flip" {ka}else{kb})
  } else if mode=="extend" or mode=="remove" or mode=="rename" {
    pict-cell(182,y,ka)
    if mode=="remove" {pict-cell(211,y,removed.at(0,default:kb),fill:rgb("#fff2ed"),stroke:red);cross(217,yy:y - 16)}
    else if mode=="rename" {tiny-label(182,y + 18,"旧名")}
    horizontal-arrow(if mode=="remove" {228}else{200},y,262)
    pict-cell(278,y,ka)
    if mode=="extend" {pict-cell(309,y,added.at(0,default:kb),fill:green,stroke:teal);txt(322,y - 14,"+",c:teal,n:12,w:16)}
    else if mode=="remove" {tiny-hole(309,y,c:red)}
    else {tiny-label(278,y + 18,"新名")}
  } else if mode=="cancel" {
    if closed {
      pict-cell(181,y,uk.at(0,default:ka));pict-cell(216,y,uk.at(1,default:kb))
      at(220,y - 21,circle(radius:6pt,fill:red));txt(226,y - 15,"−",c:white,n:10,w:14)
      horizontal-arrow(231,y,264,c:red)
      at(269,y - 15,circle(radius:15pt,fill:rgb("#fff0eb"),stroke:1pt+red));cross(284)
      horizontal-arrow(300,y,324);tick(339)
    } else {
      pict-cell(184,y,ka);horizontal-arrow(201,y,252,c:red)
      tiny-hole(274,y,c:red);glyph(274,y,kb);cross(301)
    }
  } else if mode=="witness" {
    glyph(182,y,ka);horizontal-arrow(197,y,224)
    tiny-hole(240,y);glyph(240,y,ka);horizontal-arrow(256,y,286)
    tiny-hole(304,y);glyph(304,y,kb)
  } else if mode=="point" {
    at(150,y - 19,rect(width:78pt,height:38pt,radius:4pt,stroke:1pt+ink))
    for j in range(3) {glyph(164+j*25,y,ka)}
    horizontal-arrow(233,y,267)
    pict-cell(285,y,ka);pict-cell(316,y,kb)
  } else if mode=="select" {
    let count=calc.min(4,bheads.len())
    for j in range(count) {
      pict-cell(166+j*30,y,bheads.at(j),fill:if j==0 {green}else{white},stroke:if j==0 {teal}else{pale})
    }
    horizontal-arrow(185+(count - 1)*30,y,312)
    if closed {tick(334)} else {pict-cell(334,y,aheads.at(0,default:ka),fill:green)}
  } else if mode=="scope" or mode=="package" {
    let c=if mode=="package" {teal}else{muted}
    at(168,y - 18,rect(width:157pt,height:36pt,radius:5pt,fill:gray,stroke:(paint:c,thickness:1pt,dash:"dashed")))
    pict-cell(190,y,ka);horizontal-arrow(207,y,271);pict-cell(293,y,kb,fill:green)
    if variant=="括弧" or variant=="波括弧" {
      txt(166,y,if variant=="括弧" {"("}else{"{"},n:24,w:17,c:teal)
      txt(325,y,if variant=="括弧" {")"}else{"}"},n:24,w:17,c:teal)
    } else if variant=="設定" {
      at(233,y - 7,rect(width:28pt,height:14pt,radius:7pt,fill:teal));at(247,y - 5,circle(radius:5pt,fill:white,stroke:none))
    } else if variant=="名前空間" {
      at(232,y - 10,rect(width:28pt,height:19pt,radius:2pt,fill:green,stroke:1pt+teal));at(232,y - 13,rect(width:13pt,height:6pt,fill:green,stroke:0.7pt+teal))
    } else if variant=="古典論理" {at(237,y - 10,circle(radius:10pt,stroke:1pt+teal));at(247,y - 10,rect(width:10pt,height:20pt,fill:teal))}
    else {tiny-label(249,y - 9,if mode=="scope" {variant}else{"補題"})}
  } else if mode=="loop" or mode=="rollback" {
    pict-cell(184,y,ka);horizontal-arrow(200,y,237);pict-cell(254,y,kb)
    at(254,y - 13,curve(curve.move((0pt,0pt)),curve.cubic((0pt,-16pt),(-70pt,-16pt),(-70pt,0pt)),stroke:1.2pt+(if mode=="rollback"{red}else{teal})))
    at(181,y - 18,polygon((0pt,0pt),(6pt,0pt),(3pt,6pt),fill:if mode=="rollback"{red}else{teal}))
    horizontal-arrow(271,y,308)
    if mode=="rollback" {pict-cell(325,y,ka);cross(254,yy:y + 16)}else{pict-cell(325,y,kc)}
  } else if mode=="search" {
    for (j,k) in (ka,kb,kc).enumerate() {pict-cell(175+j*29,y,k,stroke:if j==1 {teal}else{pale})}
    at(187,y - 17,circle(radius:17pt,stroke:1.5pt+teal))
    at(214,y + 12,line(end:(10pt,10pt),stroke:2pt+teal))
    horizontal-arrow(253,y,286);tiny-hole(305,y);glyph(305,y,kb);if closed {tick(327)}
  } else if mode=="inspect" or mode=="pass" or mode=="wait" or mode=="output" {
    pict-cell(180,y,ka);horizontal-arrow(197,y,285,c:muted);pict-cell(304,y,ka)
    if mode=="inspect" {at(230,y - 12,circle(radius:12pt,fill:white,stroke:1.5pt+teal));at(252,y + 8,line(end:(11pt,10pt),stroke:2pt+teal));tick(244)}
    if mode=="output" {at(243,y - 2,line(end:(0pt,-17pt),stroke:1.2pt+teal));at(219,y - 23,rect(width:48pt,height:15pt,fill:green,stroke:0.7pt+teal,radius:2pt));tiny-label(243,y - 16,"出力")}
    if mode=="wait" {at(233,y - 12,circle(radius:12pt,fill:white,stroke:1.1pt+ink));at(245,y,line(end:(0pt,-7pt),stroke:1pt+ink));at(245,y,line(end:(6pt,3pt),stroke:1pt+ink))}
  } else if mode=="chain" {
    glyph(177,y,ka);horizontal-arrow(191,y,228);glyph(243,y,kb);horizontal-arrow(257,y,294);glyph(309,y,kc)
    at(177,y + 12,curve(curve.move((0pt,0pt)),curve.cubic((35pt,12pt),(96pt,12pt),(132pt,0pt)),stroke:1.1pt+teal))
  } else if mode=="cast" {
    let ring(x,k) = {at(x - 14,y - 14,rect(width:28pt,height:28pt,radius:3pt,stroke:1.5pt+rgb("#9263c1"),fill:gray));glyph(x,y,k)}
    if variant=="内側へ" {
      at(162,y - 17,rect(width:61pt,height:34pt,radius:4pt,stroke:1.6pt+rgb("#9263c1"),fill:gray));glyph(178,y,ka);glyph(208,y,kb)
      horizontal-arrow(229,y,260);ring(280,ka);ring(315,kb)
    } else if variant in ("正規化","補助形式") {
      ring(184,ka);ring(215,kb);horizontal-arrow(234,y,260);glyph(280,y,ka);glyph(308,y,kb)
    } else if variant=="書換え" {
      ring(190,ka);horizontal-arrow(207,y,264);ring(285,kb)
    } else {
      ring(182,ka);glyph(220, y,uk.at(0,default:ka));horizontal-arrow(234,y,267)
      tiny-hole(285,y);glyph(285,y,kb);if closed {tick(322)}
    }
  } else if mode=="lens" {
    double(195,ka,kb);at(170,y - 18,circle(radius:18pt,stroke:1.4pt+teal))
    at(198,y + 10,line(end:(12pt,12pt),stroke:2pt+teal));horizontal-arrow(231,y,262);double(295,kc,kb)
  } else if mode=="bound" or mode=="decrease" {
    if mode=="bound" {
      for j in range(5) {at(166+j*25,y - 13,rect(width:24pt,height:26pt,fill:if j==2{green}else{white},stroke:0.8pt+ink))}
      glyph(228,y,ka);horizontal-arrow(296,y,323);tick(338)
    } else {
      for j in range(4) {pict-cell(166+j*27,y,ka)}
      horizontal-arrow(261,y,288);for j in range(2) {pict-cell(303+j*27,y,ka,fill:green)}
    }
  } else if mode=="solver" or mode=="decision" or mode=="bits" {
    if mode=="bits" {
      for j in range(5) {at(161+j*15,y - 9,rect(width:14pt,height:18pt,fill:if calc.rem(j,2)==0{teal}else{white},stroke:0.5pt+ink))}
    } else {glyph(168,y - 12,ka);glyph(168,y + 12,kb);glyph(195,y,kc)}
    horizontal-arrow(237,y,262)
    at(268,y - 18,rect(width:42pt,height:36pt,radius:5pt,fill:green,stroke:1pt+teal))
    if mode=="bits" and variant=="キャッシュ" {
      at(243,y - 27,rect(width:15pt,height:21pt,fill:white,stroke:0.7pt+teal,radius:1pt))
      for j in range(3) {at(247,y - 23+j*5,line(length:7pt,stroke:0.7pt+teal))}
    }
    if mode=="decision" {tick(289)}else if mode=="bits" and variant=="正規化" {for j in range(2) {at(279+j*11,y - 8,rect(width:10pt,height:16pt,fill:teal,stroke:none))}}else{
      for j in range(3) {at(277,y - 9+j*9,rect(width:24pt,height:5pt,fill:teal,stroke:none))}
    }
    horizontal-arrow(312,y,329);if closed {tick(341)} else {tiny-hole(341,y)}
  } else if mode=="hole" {
    tiny-hole(185,y,c:red);horizontal-arrow(201,y,245,c:red)
    at(250,y - 13,rect(width:26pt,height:26pt,radius:3pt,fill:rgb("#fff0e9"),stroke:(paint:red,thickness:1.3pt,dash:"dashed")));txt(263,y,"?",c:red,n:18,w:26)
    horizontal-arrow(280,y,312,c:red);tiny-hole(329,y,c:red)
  } else {panic("unknown operation: "+mode)}
  if variant.contains("提案") {
    at(353,y - 13,rect(width:25pt,height:27pt,fill:white,radius:2pt,stroke:0.8pt+teal))
    for j in range(3) {at(359,y - 7 + 7*j,line(length:13pt,stroke:0.9pt+teal))}
  }
  if variant.contains("追加の信頼") {txt(368,y,"!",c:rgb("#965315"),n:16,w:18)}
}
// Route the incoming branches first, then draw one shared stem and tip.
#let incoming(xs,p,a,c) = {
  if xs.len()==1 {wire(xs.first(),p,a:a,b:76,c:c)} else {
    let join=58
    for x in xs {metadata(("w",x,p,a,76))}
    for halo in (true,false) {
      for (i,x) in xs.enumerate() {
        let dx=(p - x)*1pt
        let dy=(join - a)*1pt
        let pen=if halo {4pt+white}else{1.55pt+(if i==0 {c}else{teal})}
        at(x,a,curve(curve.move((0pt,0pt)),curve.cubic((0pt,dy*0.45),(dx*0.75,dy*0.45),(dx,dy)),stroke:pen))
      }
    }
    metadata(("junction",xs,p,join,70,76))
    at(p,join,line(end:(0pt,13pt),stroke:1.55pt+c))
    at(p - 1.8,join - 1.8,circle(radius:1.8pt,fill:c))
    at(p - 4,70,polygon((0pt,0pt),(8pt,0pt),(4pt,6pt),fill:c))
  }
}
#let auto-fig(t) = {
  let r=records.at(t)
  let d=r.diagram
  let op=r.operation
  let roots=d.flow.roots
  let n=roots.len()
  let lift=if roots.any(r=>r.used.len()>0) {15}else{0}
  let at-target(side,i) = d.at(side).nodes.find(x=>x.goal==i and x.role=="goal")
  let colors=(teal,rgb("#3478bf"),rgb("#9263c1"),rgb("#b76e25"))
  let color(i,kind) = if kind=="hole" {red} else if kind in ("retain","update") {muted} else {colors.at(calc.rem(i,colors.len()))}
  let port(i) = if n==1 {243} else {126 + 234*i/(n - 1)}
  // One distinct ingress port per original goal; source arrows can be followed
  // through the operation to the assigned descendants or its closing witness.
  for root in roots {
    let i=root.before
    let c=color(i,root.kind)
    let x=at-target("before",i).x
    let p=port(i)
    metadata(("flow-in",t,i,root.kind,x,p))
    let xs=(x,)
    for fid in root.used {
      let node=d.before.nodes.find(v=>v.goal==i and v.fid==fid)
      if node!=none {
        metadata(("proof-input",t,i,fid,node.x,p))
        xs.push(node.x)
      }
    }
    incoming(xs,p,58 - lift,c)
    if root.after.len()>0 {
      for j in root.after {
        let z=at-target("after",j).x
        metadata(("flow-out",t,i,j,root.kind,p,z))
        wire(p,z,a:145,b:159,c:c)
      }
    } else {
      metadata(("flow-terminal",t,i,root.kind,p))
      if d.after.groups.len()==0 {
        wire(p,p,a:145,b:169,c:c)
        at(p - 32,170,rect(width:64pt,height:29pt,radius:4pt,fill:if root.kind=="hole"{rgb("#fff0e9")}else{rgb("#eaf6f2")},stroke:0.9pt+c))
        txt(p,184,if root.kind=="hole" {"未証明 ?"}else if root.kind=="pending" {"保留"}else{"✓ 解消"},c:c,n:11,w:64)
      } else {
        wire(p,p,a:145,b:153,c:c)
        at(p - 8,150,circle(radius:8pt,fill:c))
        txt(p,158,if root.kind=="hole" {"?"}else{"✓"},c:white,n:10,w:20)
      }
    }
  }
  if n==0 {
    metadata(("empty-transition",t))
    txt(243,30,"ゴールなし",c:teal,n:11,w:120)
    wire(243,243,a:48,b:76,c:teal)
    wire(243,243,a:145,b:167,c:teal)
    txt(243,183,"✓ ゴールなし",c:teal,n:11,w:120)
  }
  // Stable local-identity changes are distinguished from new/removed locals.
  for c in d.flow.context {
    if c.kind in ("rename","change") {
      let b=d.before.nodes.filter(v=>v.goal==c.before.at(0) and v.role=="hyp").at(c.before.at(1))
      let a=d.after.nodes.filter(v=>v.goal==c.after.at(0) and v.role=="hyp").at(c.after.at(1))
      metadata(("local-change",t,c,b.x,a.x))
      wire(b.x,a.x,a:58 - lift,b:159,c:rgb("#95701f"))
    }
  }
  // An illustrated operation, not an arbitrary edge between equal labels.
  at(112,76,rect(width:262pt,height:69pt,radius:10pt,fill:rgb("#eff9f6"),stroke:1pt+rgb("#a8d8ce")))
  let bk=d.before.atoms.filter(a=>a.role=="goal").map(a=>a.key)
  let ak=d.after.atoms.filter(a=>a.role=="goal").map(a=>a.key)
  let used-fids=roots.map(r=>r.used).flatten()
  let uk=d.before.nodes.filter(v=>used-fids.contains(v.fid)).map(v=>v.parts.filter(p=>p.kind=="leaf").map(p=>p.key)).flatten()
  let removed=d.flow.context.filter(c=>c.kind=="remove").map(c=>d.before.nodes.filter(v=>v.goal==c.before.at(0) and v.role=="hyp").at(c.before.at(1)).parts.filter(p=>p.kind=="leaf").map(p=>p.key)).flatten()
  let added=d.flow.context.filter(c=>c.kind=="add").map(c=>d.after.nodes.filter(v=>v.goal==c.after.at(0) and v.role=="hyp").at(c.after.at(1)).parts.filter(p=>p.kind=="leaf").map(p=>p.key)).flatten()
  let ka=bk.at(0,default:0)
  let kb=if op.mode=="split" {bk.at(1,default:ak.at(0,default:ka))}else{ak.at(0,default:bk.at(1,default:ka))}
  let kc=bk.at(2,default:ak.at(1,default:kb))
  let bheads=d.before.groups.map(g=>d.before.atoms.find(a=>a.role=="goal" and a.gid==g.gid).key)
  let aheads=d.after.groups.map(g=>d.after.atoms.find(a=>a.role=="goal" and a.gid==g.gid).key)
  metadata(("operation",t,op,bk,ak,uk,removed,added,bheads,aheads))
  draw-motif(op.mode,ka,kb,kc,op.variant,bk,ak,uk,removed,added,bheads,aheads,d.after.groups.len()==0,n==0)
  txt(243,136,op.label,n:10.5,w:260,c:ink)
  // Short qualifier explicitly denotes the behavior of this syntax variant.
  at(12,93,rect(width:91pt,height:23pt,radius:6pt,fill:rgb("#e2f5ef")))
  txt(57,104,op.variant,n:10,w:90,c:teal)
  if roots.any(r=>r.openOutside>0) {txt(427,106,"内部の保留",n:8,w:105,c:rgb("#965315"))}
  draw-state(t,r,"before",30 - lift)
  draw-state(t,r,"after",184)
}

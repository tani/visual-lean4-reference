// Visual Lean 4 Reference — typst compile Visual-Lean4-Focused.typ
// Coordinates are in points, measured from the top left of each diagram.
#let ink = rgb("#172e4b")
#let muted = rgb("#425b73")
#let teal = rgb("#007665")
#let red = rgb("#bf422e")
#let pale = rgb("#cedce6")
#let mono = ("DejaVu Sans Mono", "Noto Sans Mono CJK JP", "Noto Sans CJK JP")
#set document(title: "Visual Lean 4 Reference", description: "図で読む Lean 4 のタクティック")
#set text(font: ("DejaVu Sans", "Noto Sans CJK JP", "Hiragino Sans", "Yu Gothic"), size: 10pt, lang: "ja", fill: ink)
#set page(width: 880pt, height: 600pt, margin: (x: 36pt, y: 32pt),
  footer: context {set text(size: 8pt, fill: muted); [Visual Lean 4 Reference #h(1fr) #counter(page).display()]})
#let at(x,y,body) = place(top+left, dx:x*1pt,dy:y*1pt,body)
#let txt(x,y,t,c:muted,n:10,w:140) = {metadata(("t",x,y,t));at(x - w/2,y - 8,box(width:w*1pt,height:16pt,align(center+horizon,text(size:n*1pt,weight:if c==white or c==ink or c==teal {"bold"}else{"medium"},fill:c,t))))}
#let token(x,y,k) = {
  let c=(rgb("#235fc0"),rgb("#c34c12"),rgb("#007d68"),rgb("#7843ad"),rgb("#b33560"),rgb("#176780")).at(calc.rem(k,6))
  let j=calc.rem(k,4)
  at(x - 10,y - 10,(
    circle(radius:10pt,fill:c),
    polygon((10pt,-1pt),(21pt,19pt),(-1pt,19pt),fill:c),
    rect(width:20pt,height:20pt,fill:c,radius:4pt),
    polygon((10pt,-1pt),(21pt,10pt),(10pt,21pt),(-1pt,10pt),fill:c)
  ).at(j))
  at(x - 9,y - 8 + (if j==1 {2.4}else{0}),box(width:18pt,height:16pt,align(center+horizon,text(size:9pt,weight:"bold",fill:white,str.from-unicode(65+k)))))
}
#let shape(x,y,k) = {metadata(("p",x,y,k));token(x,y,k)}
#let canvas(fig) = block(width:486pt,height:268pt,clip:true,radius:9pt,fill:rgb("#f5f8fc"))[
  #at(0,92,rect(width:486pt,height:92pt,fill:white))
  #for (y,t,c) in ((7,"実行前",ink),(242,"実行後",teal)) {
    at(11,y,rect(width:49pt,height:19pt,radius:5pt,fill:c))
    at(11,y,box(width:49pt,height:19pt,align(center+horizon,text(fill:white,size:10pt,weight:"bold",t))))
  }
  #at(0,30,block(width:486pt,height:213pt,fig))
]
#let frame(x,y,w) = at(x - w/2,y - 17,rect(width:w*1pt,height:34pt,radius:5pt,stroke:1.4pt+ink,fill:white))
#let cell(x,y,k) = {frame(x,y,34);shape(x,y,k)}
#let row(x,y,ks) = {for (i,k) in ks.enumerate(){cell(x+i*34,y,k)}}
#let pair(x,y,a,t,b) = {frame(x,y,110);shape(x - 37,y,a);txt(x,y,t);shape(x+37,y,b)}
#let wire(x,z,a:48,b:156,c:teal) = {
  metadata(("w",x,z,a,b));let m = (b - a)*0.5pt
  for pen in (4pt+white,1.55pt+c) {
    at(x,a,curve(curve.move((0pt,0pt)),curve.cubic((0pt,m),((z - x)*1pt,m),((z - x)*1pt,2*m)),stroke:pen))
  }
  at(z - 4,b - 6,polygon((0pt,0pt),(8pt,0pt),(4pt,7pt),fill:c))
}
#let links(..arr) = {for p in arr.pos(){wire(..p)}}
#let op(x,y,t,c:ink,w:78) = {
  let r = w*0.5pt
  at(x,y,curve(curve.move((-r,-12pt)),..((-5pt,-12pt),(0pt,-8pt),(5pt,-12pt),(r,-12pt),(r,12pt),(5pt,12pt),(0pt,16pt),(-5pt,12pt),(-r,12pt)).map(p=>curve.line(p)),curve.close(),stroke:1pt+c,fill:white))
  txt(x,y,t,c:c)
}
// BEGIN RECORDS (generated from the matching TacticInfo nodes)
#let records = (:)
// END RECORDS

#let inline-code(t, size:10pt, c:ink) = text(font:mono,size:size,fill:c,t)
#let label-small(t) = text(size:9pt,weight:"bold",fill:muted,t)
#let infopanel(title,st) = block(width:100%,fill:rgb("#f4f7fa"),radius:5pt,inset:10pt)[
  #metadata(("panel",title,st))
  #label-small(title)
  #h(1fr)
  #text(size:9pt,fill:muted)[#st.goals.len() goal#if st.goals.len()!=1 [s]]
  #v(5pt)
  #if st.pretty.len()==0 { text(fill:teal,size:10pt)[no goals] } else {
    for (i,g) in st.pretty.enumerate() {
      if i>0 {v(5pt);line(length:100%,stroke:0.5pt+pale);v(4pt)}
      block(width:100%,{
        set text(font:mono,size:10pt)
        show raw: set text(font:mono,size:10pt)
        raw(g,block:true)
      })
    }
  }
]
#let titlebar(name,info,desc) = {
  metadata(("shown-tactic",info.line,info.column,info.endColumn,info.tactic))
  block(width:100%)[
    #label-small("対象タクティック")
    #h(1fr)
    #link(label("example-"+name))[#text(size:10pt,fill:teal)[実行可能な証明例  #sym.arrow.tr]]
    #v(3pt)
    #block(width:100%,inset:(x:13pt,y:10pt),fill:rgb("#eaf6f2"),radius:5pt)[
      #inline-code(info.tactic,size:21pt,c:teal)
      #h(1fr)
      #text(size:9pt,fill:muted)[Examples.lean #info.line:#(info.column+1)–#info.endColumn]
    ]#label(name)
    #v(3pt)
    #desc
  ]
}
#let entry(t,desc,code,fig) = {
  pagebreak(weak:true)
  let r=records.at(t)
  assert(code == r.info.tactic, message: "Diagram tactic differs from the selected TacticInfo")
  metadata(("entry",t))
  metadata(("record",r))
  titlebar(t,r.info,desc)
  v(8pt)
  grid(columns:(486pt,1fr),gutter:22pt,align:top,
    block(width:100%)[
      #label-small("図解")
      #v(5pt)
      #block(width:100%,height:268pt,stroke:0.7pt+pale,radius:5pt)[
        #at(11,8,label-small("実行前"))
        #at(0,30,block(width:486pt,height:213pt,fig))
        #at(11,247,label-small("実行後"))
      ]
    ],
    block(width:100%)[
      #infopanel("InfoView / 実行直前",r.info.states.before)
      #v(4pt)
      #align(center,text(fill:teal,size:12pt)[↓])
      #v(3pt)
      #infopanel("InfoView / 実行直後",r.info.states.after)
    ]
  )
}
#let seq(t,d,code,order)=entry(t,d,code,{
  row(209,30,(0,1,2))
  let start = 243 - 17*(order.len() - 1)
  row(start,174,order)
  for (i,k) in order.enumerate(){wire(209+k*34,start+i*34)}
  if order.len()==2 {wire(209,151,b:94);txt(151,107,"証明完了",c:teal);txt(151,9,"仮定 h",w:62);shape(151,30,0)}
})
#text(32pt,weight:"bold")[Visual Lean 4 Reference]
#v(3pt)
#text(15pt,fill:teal)[一手と、その前後の証明状態]
#v(17pt)
#grid(columns:(1fr,1fr),gutter:22pt,
block[
  #text(15pt,weight:"bold")[図の読み方]
  
  同じ色と形は同じ命題。横並びのマスはゴール列で、左端が先頭です。矢印を上から下へたどると、各要素の移動や生成がわかります。
  #block(height:75pt,width:100%,{
    row(37,25,(0,1,2,3));txt(89,55,"P・Q・R・S")
    pair(257,25,0,"かつ",1);txt(257,55,"連言")
  })
  #line(length:100%,stroke:0.7pt+pale)
  #text(15pt,weight:"bold")[一手だけを見る]
  
  各ページの緑のコード行が、図とInfoViewの両方に対応します。完全な証明は後ろの付録から参照できます。Lean 4.19.0のInfoTreeから選択したソース範囲に一致するTacticInfoを取得しています。
  #v(9pt)
  #text(9pt,fill:muted)[swap は本書の自作拡張です。原子命題 P・Q・R・S は証明例用の帰納型です。図では未変更の仮定を一部省略します。InfoViewはエディタ画面の画像ではなく、TacticInfoに保存された状態の整形出力です。]
],
block[
  #text(15pt,weight:"bold")[タクティック索引]
  #grid(columns:(1fr,1fr),column-gutter:14pt,row-gutter:0pt,..records.keys().sorted().map(t=>block(width:100%,height:30pt,stroke:(top:0.6pt+pale),inset:(top:7pt),context {
    let dest = label(t)
    link(dest)[#inline-code(t,c:teal)#h(1fr)#counter(page).at(dest).first()]
  })))
])
#seq("swap","先頭の二つのゴールを交換する。","swap",(1,0,2))
#seq("exact h","青い丸と同じ命題を示す証明 h を渡す。先頭のゴールが閉じ、次のゴールが先頭になる。","exact h",(1,2))
#seq("rotate_left","先頭のゴールを末尾に送り、残りを一つずつ左に詰める。","rotate_left",(1,2,0))
#seq("rotate_right","末尾のゴールを先頭に運ぶ。各ゴールの仮定はそのまま付いてくる。","rotate_right",(2,0,1))
#let labels(a,b,c,d) = {
  for (x,y,t) in ((a,7,"仮定"),(b,7,"ゴール"),(c,199,"仮定"),(d,199,"ゴール")) {txt(x,y,t)}
}
#entry("intro h","「なら」の前を h として仮定に加える。後ろの命題が新しいゴールになる。","intro h",{
  labels(132,330,149,330);cell(132,30,2);pair(330,30,0,"なら",1)
  row(132,174,(2,0));cell(330,174,1);links((132,132),(293,166),(367,330));txt(219,136,"h")
})
#entry("revert h","仮定 h をゴールの前提に戻す。ここでは h に依存する他の仮定はない。","revert h",{
  labels(149,330,132,330);row(132,30,(2,0));cell(330,30,1)
  cell(132,174,2);pair(330,174,0,"なら",1);links((132,132),(166,293),(330,367));txt(212,67,"h")
})
#entry("apply f","仮定 f の結論とゴールが一致する。そこで f の前提を新たに証明すればよい。","apply f",{
  labels(139,345,139,345);for y in (30,174){pair(139,y,0,"なら",1)}
  cell(345,30,1);cell(345,174,0)
  links((102,102),(176,176),(102,345));at(176,48,curve(curve.move((0pt,0pt)),curve.cubic((40pt,40pt),(129pt,40pt),(169pt,0pt)),stroke:(paint:red,thickness:1pt,dash:"dashed")))
  txt(260,89,"結論が一致",c:red)
})
#entry("have h","補題を未証明のまま宣言する。継続ゴールに h が加わり、補題を証明するためのゴールが後ろに増える。","have h : P := ?_",{
  txt(140,7,"仮定 f");txt(345,7,"ゴール")
  pair(140,30,0,"なら",1);cell(345,30,1)
  let hsource=447
  txt(hsource,55,"指定した補題",w:75);cell(hsource,80,0)
  pair(63,174,0,"なら",1);cell(141,174,0);cell(206,174,1)
  pair(331,174,0,"なら",1);cell(442,174,0)
  links((140,63),(140,331),(345,206))
  wire(hsource,141,a:98);wire(hsource,442,a:98)
  txt(63,199,"仮定 f");txt(141,199,"h");txt(206,199,"ゴール")
  txt(331,199,"仮定 f");txt(442,199,"ゴール")
  at(247,144,line(end:(0pt,60pt),stroke:1pt+pale))
})
#for (i,t) in ("left","right").enumerate(){
  entry(t,if i==0 {"左側を選ぶ。青い丸を証明すれば、元の選言を証明できる。"} else {"右側を選ぶ。オレンジの三角だけが証明すべき命題として残る。"},t,{
    labels(132,330,132,330);cell(132,30,2);cell(132,174,2);pair(330,30,0,"または",1)
    cell(330,174,i);wire(132,132);wire(293+74*i,330)
  })
}
#for (i,t) in ("constructor","cases h").enumerate(){
  entry(t,if i==0 {"連言の両側を別々に証明する。どちらのゴールでも同じ仮定を使える。"} else {"選言の仮定 h を場合分けする。異なる仮定のもとで同じ結論を示す。"},t,{
    txt(148,7,"仮定");txt(338,7,"ゴール")
    if i==0 {cell(148,30,2);pair(338,30,0,"かつ",1);links((148,78),(148,329),(301,157),(375,408))}
    else {pair(148,30,0,"または",1);cell(338,30,2);links((338,157),(338,408),(111,78),(185,329))}
    for j in (0,1){
      let x=78+251*j
      cell(x,174,if i==0 {2}else{j});cell(x+79,174,if i==0 {j}else{2})
      txt(x,199,"仮定");txt(x+79,199,"ゴール")
    }
    at(243,143,line(end:(0pt,62pt),stroke:1pt+pale))
  })
}
#for (i,t) in ("rw [h]","simp [h]").enumerate(){
  entry(t,if i==0 {"同値性 h を左から右へ使う。ここでは連言の左側だけが変わる。"}else{"同じ h に加えて標準の簡約規則も使う。「かつ 常に真」が消える。"},t,{
    labels(112,342,112,342)
    for y in (30,174){pair(112,y,0,"同値",1)}
    let goal(y,k)={frame(342,y,152);shape(287,y,k);txt(325,y,"かつ");txt(380,y,"常に真")}
    goal(30,0);links((75,75),(149,149));
    at(75,48,curve(curve.move((0pt,0pt)),curve.cubic((53pt,35pt),(159pt,35pt),(212pt,0pt)),stroke:(paint:red,thickness:0.8pt,dash:"dashed")));wire(149,287,b:84);cell(287,102,1)
    if i==0 {goal(174,1);wire(287,287,a:120);wire(380,380)}
    else {cell(342,174,1);wire(287,342,a:120);wire(380,380,b:91);txt(380,105,"省略",c:teal)}
  })
}
#entry("induction n","自然数の例。ゼロの場合と、一つ前の結果を使って次を示す場合に分かれる。","induction n",{
  let prop(x,y,t)={frame(x,y,98);shape(x - 32,y,0);txt(x+11,y,t)}
  prop(243,30,"n のとき");txt(243,7,"ゴール")
  links((211,78),(243,259),(275,398))
  prop(78,174,"ゼロ");prop(259,174,"n✝");prop(398,174,"n✝ の次")
  txt(78,199,"基底のゴール");txt(259,199,"帰納法の仮定 a✝");txt(398,199,"次のゴール")
  at(167,141,line(end:(0pt,66pt),stroke:1pt+pale))
})
#entry("repeat left","左を選べる限り繰り返す。三度目の失敗で反復が止まり、青い丸が残る。","repeat left",{
  frame(243,30,224);pair(195,30,0,"または",1);txt(283,30,"または");shape(329,30,2)
  wire(195,195,b:84);txt(224,65,"left",c:teal);pair(195,102,0,"または",1)
  wire(158,158,a:120);txt(188,137,"left",c:teal);cell(158,174,0);txt(270,174,"left が失敗して停止",c:red)
})
#for (i,t) in ("all_goals","any_goals").enumerate(){
  entry(t,if i==0 {"すべてのゴールで left を実行する。どちらも選言なので成功する。一つでも失敗すれば全体が失敗する。"}else{"各ゴールで left を試す。中央のゴールだけ失敗するので、そのまま残る。少なくとも一つの成功が必要。"},t+" left",{
    let l=if i==0 {131}else{96}
    let r=if i==0 {355}else{390}
    pair(l,30,0,"または",1);pair(r,30,2,"または",3)
    if i==1 {cell(243,30,1)}
    for (x,k) in ((l,0),(r,2)){
      wire(x - 37,x,b:87);op(x,100,"left",c:teal)
      txt(x,124,"成功",c:teal)
      wire(x,x,a:133);cell(x,174,k)
    }
    if i==1 {
      wire(243,243,b:87);op(243,100,"left",c:red)
      txt(243,124,"失敗",c:red);wire(243,243,a:133);cell(243,174,1)
    }
  })
}
#entry("first","先頭から順に試す。成功した時点で候補の探索を打ち切る。未解決のゴールは残ってよい。","first | exact h | constructor | skip",{
  txt(67,30,"仮定 h");shape(98,30,2);pair(243,30,0,"かつ",1)
  wire(243,90,b:87);op(90,100,"exact h",c:red);op(243,100,"constructor",w:98,c:teal);op(396,100,"skip",c:muted)
  at(134,100,line(length:53pt,stroke:1pt+ink));at(184,97,polygon((0pt,0pt),(6pt,3pt),(0pt,6pt),fill:ink))
  txt(90,134,"失敗",c:red);txt(396,134,"未実行");wire(243,226,a:117);wire(243,260,a:117);row(226,174,(0,1))
})
#entry("<;>","左のタクティックが作った各ゴールに右を適用する。元からあった末尾のゴールは対象外。","constructor <;> left",{
  frame(212,30,260);pair(137,30,0,"または",1);txt(212,30,"かつ");pair(287,30,2,"または",0);cell(359,30,3)
  wire(137,122,b:77);wire(287,302,b:77);txt(212,62,"constructor")
  pair(122,95,0,"または",1);pair(302,95,2,"または",0)
  for x in (85,265){wire(x,x,a:113);txt(x+29,134,"left",c:teal)}
  cell(85,174,0);cell(265,174,2);wire(359,403);cell(403,174,3);txt(436,95,"対象外")
})

#let common-source = "import Lean\nset_option linter.unusedVariables false\n\n-- Distinct atomic propositions; each has a canonical proof for closing\n-- the illustrative goals after the highlighted tactic.\ninductive P : Prop where | mk\ninductive Q : Prop where | mk\ninductive R : Prop where | mk\ninductive S : Prop where | mk\n\n-- swap is defined here (not a core tactic in Lean 4.19.0).\nopen Lean Elab Tactic\nelab \"swap\" : tactic => do\n  match ← getGoals with\n  | a :: b :: rest => setGoals (b :: a :: rest)\n  | _ => throwError \"two goals required\""

#pagebreak()
#text(22pt,weight:"bold")[付録 / 実行用の共通定義]
#v(6pt)
次の定義と各証明例をつなげると、Lean 4.19.0で実行できます。同梱の Examples.lean にすべて収録しています。付録の緑の行だけが、そのページの図解・InfoViewの対象です。
#v(10pt)
#block(fill:rgb("#f4f7fa"),radius:5pt,width:100%,inset:12pt)[
  #show raw: set text(font:mono,size:10pt)
  #raw(common-source,block:true)
]
#v(6pt)
#text(size:9pt,fill:muted)[同梱の Extract.lean は強調した一行と同じソース範囲の TacticInfo を探します。内側のタクティックや別位置からの状態を採用しません。]
#let proof-card(t) = {
  let r=records.at(t)
  metadata(("proofcard",t,r.proof,r.focus))
  block(width:100%,breakable:false,stroke:0.7pt+pale,radius:5pt,inset:9pt)[
    
    #link(label(t))[#inline-code(t,c:teal, size:11pt) #sym.arrow.tr]#label("example-"+t)
    #v(4pt)
    #set block(spacing:0pt)
    #for (i,l) in r.proof.enumerate(){
      block(width:100%,height:15pt,fill:if i==r.focus {rgb("#dcefe7")}else{none},inset:(x:4pt,y:1pt), {
        show raw: set text(font:mono,size:9.3pt)
        raw(l)
      })
    }
  ]
}
#for chunk in records.keys().chunks(4) {
  pagebreak()
  text(21pt,weight:"bold")[実行可能な証明例]
  v(7pt)
  grid(columns:(1fr,1fr),gutter:12pt,..chunk.map(proof-card))
}

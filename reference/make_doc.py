import json,pathlib
P=pathlib.Path
prev=P('previous.typ').read_text()
base=prev[:prev.index('// BEGIN RECORDS')].replace('Visual-Lean4-Focused.typ','Visual-Lean4-Reference.typ').replace('width: 880pt, height: 600pt','width: 940pt, height: 720pt')
r=json.loads(P('records.json').read_text()); mapping=json.loads(P('coverage.json').read_text())
q=lambda s:json.dumps(s,ensure_ascii=False)
base+='#let records = json(bytes('+q(json.dumps(r,ensure_ascii=False,separators=(',',':')))+'))\n'
base+='#let coverage = json(bytes('+q(json.dumps(mapping,ensure_ascii=False,separators=(',',':')))+'))\n'
base+=prev[prev.index('#let inline-code'):prev.index('#let titlebar')]
base+=r'''
#let status-name(s) = (checked:"実行成功",trusted:"実行成功・追加の信頼基盤",hole:"未証明・sorryAx",negative:"エラー再現",internal:"内部構文・未実行",same-syntax:"同じ表面構文").at(s)
#let status-color(s) = if s == "checked" {teal} else if s == "trusted" {rgb("#965315")} else {red}
#let code-proof(t,r) = block(width:100%,fill:rgb("#f4f7fa"),radius:5pt,inset:10pt)[
  #metadata(("proof",t,r.proof,r.focus))
  #label-small("証明例 / 緑の一行だけが観測対象")
  #v(5pt)
  #set block(spacing:0pt)
  #for (i,l) in r.proof.enumerate(){
    block(width:100%,height:17pt,fill:if i==r.focus {if r.status=="hole" {rgb("#f8e0d9")} else {rgb("#dcefe7")}}else{none},inset:(x:5pt,y:1pt),{
      show raw: set text(font:mono,size:10pt)
      raw(l)
    })
  }
]
#let header(t,r,desc) = {
  metadata(("entry",t,r.status))
  metadata(("shown-tactic",t,r.info.tactic,r.source,r.info.line,r.info.column,r.info.endColumn))
  block(width:100%)[
    #text(size:11pt,weight:"bold",fill:muted)[#t] #h(1fr)
    #text(size:9pt,fill:status-color(r.status),weight:"bold")[#status-name(r.status)]
    #v(4pt)
    #block(width:100%,inset:(x:13pt,y:10pt),fill:if r.status=="hole" {rgb("#fff0e9")} else {rgb("#eaf6f2")},radius:5pt)[
      #inline-code(r.info.tactic,size:if r.info.tactic.len()>45 {16pt} else {20pt},c:status-color(r.status))
    ]
    #label(t)
    #text(size:8.5pt,fill:muted)[#r.source · #r.info.line:#(r.info.column+1)–#r.info.endColumn · #r.info.kind]
    #v(4pt)
    #desc
  ]
}
#let entry(t,desc,code,fig) = {
  pagebreak(weak:true)
  let r=records.at(t)
  assert(code==r.info.tactic)
  metadata(("record",t,r.info,r.diagram))
  header(t,r,desc)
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
      #v(10pt)
      #code-proof(t,r)
    ],
    block(width:100%)[
      #infopanel("InfoView / 実行直前",r.info.states.before)
      #v(4pt)
      #align(center,text(fill:status-color(r.status),size:12pt)[↓])
      #v(3pt)
      #infopanel("InfoView / 実行直後",r.info.states.after)
      #v(7pt)
      #if r.status=="hole" {text(fill:red,size:9pt)[ゴール数は 0 だが、Lean は sorryAx を含む宣言を許容している。これは証明ではない。]}
      #if r.status=="trusted" {text(fill:rgb("#965315"),size:9pt)[実行は成功するが、ネイティブ計算・コード生成器を信頼する。カーネルのみの検証と区別する。]}
      #if t=="swap" {text(fill:muted,size:9pt)[本書の自作タクティック。標準の登録一覧には含まれない。]}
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
#let glyph(x,y,k) = {
  let colors=(rgb("#3478bf"),rgb("#ed7637"),rgb("#199779"),rgb("#9263c1"),rgb("#bd5869"),rgb("#307f91"))
  let c=colors.at(calc.rem(k,colors.len()))
  at(x - 9,y - 9,(
    circle(radius:9pt,fill:c),
    polygon((9pt,0pt),(18pt,18pt),(0pt,18pt),fill:c),
    rect(width:18pt,height:18pt,fill:c,radius:1pt),
    polygon((9pt,0pt),(18pt,9pt),(9pt,18pt),(0pt,9pt),fill:c)
  ).at(calc.rem(k,4)))
  txt(x,y+1,str.from-unicode(65+k),c:white,n:7,w:18)
}
#let auto-fig(t) = {
  let r=records.at(t)
  let d=r.diagram
  for (i,j) in d.edges {
    let a=d.before.atoms.at(i)
    let b=d.after.atoms.at(j)
    metadata(("edge",t,i,j))
    wire(a.x,b.x,a:60,b:154,c:rgb("#8495a2"))
  }
  for (side,y) in (("before",35),("after",179)) {
    let st=d.at(side)
    if st.nodes.len()==0 {
      at(142,y - 18,block(width:202pt,height:36pt,fill:if r.status=="hole" {rgb("#f8e0d9")}else{rgb("#eaf6f2")},radius:5pt,align(center+horizon,text(fill:status-color(r.status),weight:"bold",size:12pt,if r.status=="hole" {"未証明の穴"} else {"ゴールなし"}))))
    }
    for g in st.groups {
      metadata(("group",t,side,g.goal,g.gid))
      at(g.x,y - 25,rect(width:g.w*1pt,height:50pt,radius:4pt,stroke:0.7pt+pale,fill:white))
      txt(g.x+g.w/2,y - 33,"ゴール "+str(g.goal+1),n:8,w:g.w)
    }
    for (i,n) in st.nodes.enumerate() {
      metadata(("node",t,side,i,n))
      if n.role=="goal" {at(n.x - n.w/2 + 3,y - 13,rect(width:(n.w - 6)*1pt,height:26pt,radius:3pt,stroke:1.7pt+ink))}
      else if n.parts.len()>1 {at(n.x - n.w/2 + 3,y - 13,rect(width:(n.w - 6)*1pt,height:26pt,radius:3pt,stroke:0.6pt+pale))}
      for (pi,p) in n.parts.enumerate() {
        metadata(("part",t,side,i,pi,p))
        if p.kind=="leaf" {glyph(p.x,y,p.key)}
        else {txt(p.x,y,p.label,n:7.5,w:36)}
      }
      let s=if n.role=="goal" {"目標"} else {if n.name.len()>7 {n.name.slice(0,6)+"…"}else{n.name}}
      txt(n.x,y+17,s,n:7.2,w:n.w)
    }
  }
  if d.edges.len()==0 {txt(243,104,if r.status=="hole" {"穴で置換"} else if d.after.nodes.len()==0 {"ゴールを閉じる"} else {"一致する表示式の対応なし"},n:9,w:240)}
}
#let negative-page(t,r) = {
  pagebreak(weak:true)
  metadata(("entry",t,r.status))
  text(size:11pt,fill:muted,weight:"bold")[#t];h(1fr)
  text(size:9pt,fill:red,weight:"bold")[#status-name(r.status)]
  v(10pt)
  [#text(size:27pt,font:mono,fill:red)[#t]#label(t)]
  v(7pt)
  r.desc
  v(24pt)
  if r.status=="negative" {
    metadata(("diagnostic",t,r.negative))
    grid(columns:(1fr,1fr),gutter:22pt,
      block(width:100%,fill:rgb("#f4f7fa"),radius:5pt,inset:14pt)[
        #label-small("エラーを再現する独立した Lean ファイル")
        #v(10pt)
        #show raw: set text(font:mono,size:10pt)
        #raw(r.negative.code,block:true)
      ],
      block(width:100%,fill:rgb("#fff0e9"),radius:5pt,inset:14pt)[
        #text(size:10pt,weight:"bold",fill:red)[Lean の診断 · exit #r.negative.exit]
        #v(10pt)
        #set text(font:mono,size:9.5pt)
        #for l in r.negative.message.split("\n") {block(width:100%,text(l))}
      ]
    )
    v(12pt)
    text(fill:muted)[成功した証明状態のペアは存在しないため、架空の InfoView・図解は掲載しない。]
  } else {
    block(width:100%,fill:rgb("#f4f7fa"),radius:5pt,inset:15pt)[この登録構文は通常の独立した証明操作ではないため、実行例・図解・InfoView は対象外。]
  }
}
#text(size:36pt,weight:"bold")[Visual Lean 4 Reference]
#v(5pt)
#text(size:17pt,fill:teal)[Lean 4.19.0 · 一手と、その前後の証明状態]
#v(22pt)
#grid(columns:(1fr,1fr),gutter:28pt,
  block[
    #text(size:17pt,weight:"bold")[登録された構文の全体像]
    #v(9pt)
    #text(size:30pt,weight:"bold",fill:teal)[188] #text(size:12pt)[登録構文]
    #v(4pt)
    Lean と Std を読み込んだ状態のタクティック文書登録 API から、正規パーサー187件と別構文1件を抽出。表面構文が同じパーサーはまとめ、独自の swap も加えた。
    #v(14pt)
    #table(columns:(1fr,auto),stroke:0.6pt+pale,inset:8pt,
      [通常の実行成功（swap を含む）],[168],
      [実行成功・ネイティブ計算の信頼],[4],
      [未証明の穴],[3],
      [エラー再現],[9],
      [内部構文・未実行],[2],
      [参考項目合計],[186])
    #v(10pt)
    Mathlib、および conv 内部の独立した言語カテゴリは対象外。将来版の構文も含まない。
  ],
  block[
    #text(size:17pt,weight:"bold")[図の読み方]
    #v(6pt)
    各ページで強調した一行だけが、図と実際の InfoTree から抽出した InfoView の対応範囲。下の証明例はその一行を実行可能にする文脈である。
    #v(10pt)
    最初の20項目は命題の内部構造も描く手作業の図解。以降は実際の仮定とゴールの式構造から自動生成する図解。大きい式は一つの図形にまとめる。
    #block(width:100%,height:112pt,stroke:0.7pt+pale,radius:5pt,{
      glyph(34,30,0);txt(34,50,"仮定 h",w:80)
      at(100,17,rect(width:26pt,height:26pt,stroke:1.7pt+ink,radius:3pt))
      glyph(113,30,1);txt(113,50,"目標",w:80)
      glyph(200,30,0);glyph(200,84,0);wire(200,200,a:39,b:75,c:muted)
      txt(274,53,"対応する要素",w:110)
    })
    #v(9pt)
    同じ図形・文字は同じ表示上の式を示す（各ページ内のみ）。濃い枠はゴール、他は局所仮定。ゴールの順序は左から右。線は表示式が一致し、対応を一意に選べる部分を結ぶ。証明項の内部の依存関係ではない。
    #v(5pt)
    #text(size:9pt,fill:muted)[局所定義の値、インスタンス探索設定、提案・診断メッセージは図形の型ラベルに含まれない。InfoView のテキストは Lean の pretty-printer 出力。]
  ])
#for chunk in records.keys().sorted().chunks(64) {
  pagebreak()
  text(size:24pt,weight:"bold")[タクティック索引]
  v(8pt)
  grid(columns:(1fr,1fr,1fr),column-gutter:14pt,row-gutter:0pt,..chunk.map(t=>block(width:100%,height:21pt,stroke:(bottom:0.5pt+pale),inset:(top:3pt),context {
    let dest=label(t)
    link(dest)[#inline-code(t,c:status-color(records.at(t).status),size:9.5pt)#h(1fr)#counter(page).at(dest).first()]
  })))
}
'''
base+=prev[prev.index('#seq("swap"'):prev.index('#let common-source')]
base+=r'''
#for (t,r) in records.pairs() {
  if "info" in r and not r.manual {
    entry(t,r.desc,r.info.tactic,auto-fig(t))
  } else if r.status in ("negative","internal") {
    negative-page(t,r)
  }
}
#pagebreak()
#text(size:24pt,weight:"bold")[共通定義 / 実行方法]
#v(8pt)
同梱の Examples.lean を Lean 4.19.0 で実行する。以下の共通定義が各証明例の前に必要である。ビットベクトルのキャッシュ証明は同じディレクトリの cached-proof.lrat を使用する。
#v(8pt)
'''
common=P('Examples.lean').read_text().split('-- @entry swap')[0].strip()
base+='#block(width:100%,fill:rgb("#f4f7fa"),radius:5pt,inset:9pt, {show raw:set text(font:mono,size:10pt);raw('+q(common)+',block:true)})\n'
base+=r'''
#v(10pt)
#text(size:10pt)[Diagnostics.lean は意図的に sorryAx を導入する例だけを収録し、通常の証明とは分離。check_failures.py は失敗例を独立ファイルで実行する。]
#for chunk in coverage.chunks(29) {
  pagebreak()
  text(size:24pt,weight:"bold")[パーサー網羅性監査]
  v(6pt)
  text(size:9pt,fill:muted)[Lean の登録名とページの対応。表面構文が同じ三つの BV マクロは同じ例に対応し、独立した InfoTree ノードとしては実行していない。波括弧の構文は tacticSeqBracketed ノードに対応する。]
  v(8pt)
  table(columns:(1.9fr,4fr,1.6fr),stroke:0.5pt+pale,inset:(x:5pt,y:4pt),
    [項目],[Lean 内部パーサー名],[検証区分],
    ..chunk.map(x=>(link(label(x.entry))[#inline-code(x.name,size:9pt,c:teal)],inline-code(x.kind,size:8.1pt),text(size:8.5pt,fill:status-color(x.status),status-name(x.status)))).flatten()
  )
}
'''
P('Visual-Lean4-Reference.typ').write_text(base)

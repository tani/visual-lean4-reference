"""Create a static, accessible Japanese HTML reference from the verified Lean/Typst records."""
from pathlib import Path
import json, html, re, sys, shutil, zipfile
import ogp

src=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
out.mkdir(parents=True,exist_ok=True)
records=json.loads((src/'records.json').read_text())
coverage=json.loads((src/'coverage.json').read_text())
e=lambda x:html.escape(str(x),quote=True)
status_labels={'checked':'実行成功','trusted':'追加の信頼基盤','hole':'未証明','negative':'エラー再現','internal':'内部・未実行'}
groups=[
 ('base','基本の証明','exact h|apply f|assumption|apply_assumption|apply_rules|apply?|exact?|apply_rfl|eq_refl|rfl|rfl\'|as_aux_lemma|congr|contradiction|exfalso|false_or_by_contra|funext|ext|ext1|apply_ext_theorem|infer_instance|nofun|nomatch|refine|refine\'|show|show_term|suffices|symm|symm_saturate|trivial|calc'),
 ('context','仮定・コンテキスト','intro h|revert h|have h|intros|rintro|introMatch|clear|expose_names|generalize|have\'|haveI|let|let rec|let\'|letI|obtain|rename|rename_i|replace|specialize|subst|subst_eqs|subst_vars|have\' :='),
 ('cases','場合分け・帰納法','left|right|constructor|cases h|induction n|match|if then else|if h then else|and_intros|by_cases|exists|fun_cases|fun_induction|injection|injections|rcases|split'),
 ('rewrite','書き換え・簡約','rw [h]|simp [h]|change|delta|unfold|dsimp|dsimp!|dsimp?|dsimp?!|rewrite|erw|rw?|rwa|simp!|simp?|simp?!|simp_all|simp_all!|simp_all?|simp_all?!|simpa|simpa!|simpa?|simpa?!|ac_nf|ac_nf0|ac_rfl|norm_cast|norm_cast0|push_cast|apply_mod_cast|exact_mod_cast|assumption_mod_cast|rw_mod_cast|conv|conv\''),
 ('automation','自動証明・計算','solve|solve_by_elim|try?|omega|grind|grind?|decide|native_decide|bv_decide|bv_decide?|bv_normalize|bv_omega|bv_check'),
 ('flow','ゴール制御・合成','swap|rotate_left|rotate_right|repeat left|all_goals|any_goals|first|<;>|parentheses|bullet|case|case\'|next|focus|iterate|repeat\'|repeat1\'|try|fail_if_success|done|skip|nestedTactic'),
 ('debug','調査・環境設定','open|set_option|classical|guard_expr|guard_hyp|guard_target|run_tac|sleep|trace|dbg_trace|trace_state|unhygienic|with_reducible|with_reducible_and_instances|with_unfolding_all'),
 ('aux','終了性・補助操作','get_elem_tactic|get_elem_tactic_trivial|decreasing_trivial|decreasing_trivial_pre_omega|decreasing_tactic|decreasing_with|simp_wf|clean_wf|sizeOf_list_dec|array_mem_dec|array_get_dec|refine_lift|refine_lift\''),
 ('special','未証明・エラー・内部構文','sorry|admit|stop|fail|change with|simp_all_arith|simp_all_arith!|simp_arith|simp_arith!|suggest_premises|attempt_all|try_suggestions|wait_for_unblock_async|unknown'),
]
cats={}
for key,label,items in groups:
    for n in items.split('|'):
        assert n in records,n
        assert n not in cats,n
        cats[n]=(key,label)
assert set(cats)==set(records),set(records)-set(cats)
def slug(n):
    if n=='<;>':return 'then-all'
    return re.sub('[^a-zA-Z0-9_-]+','-',n.replace("'","-prime").replace('?','-question').replace('!','-bang').replace(':=','-assign')).strip('-')
ids={n:slug(n) for n in records}
assert len(set(ids.values()))==len(records)
names=list(records)
assert all(r['desc'] for r in records.values())
diag_names=[n for n,r in records.items() if 'info' in r]
diagram={n:f'diagrams/{i:03}.svg' for i,n in enumerate(diag_names)}
assert all((out/p).is_file() for p in diagram.values())
parser={n:[x['kind'] for x in coverage if x['entry']==n] for n in records}
preamble=(src/'Examples.lean').read_text().split('-- @entry swap')[0].strip()
diag_preamble=(src/'Diagnostics.lean').read_text().split('-- @entry sorry')[0].strip()

def title(n):
    # Preserve the name in the source reference rather than silently merging variants.
    return n

def status(r):
    return f'<span class="status {e(r["status"])}"><span class="status-mark" aria-hidden="true"></span>{status_labels[r["status"]]}</span>'

def proof_block(n,r):
    lines=r['proof']; focus=r['focus']; pre=diag_preamble if r['status']=='hole' else preamble
    full=pre+'\n\n'+'\n'.join(lines)+'\n'
    source=r['source']; first=r['info']['line']-focus
    rows=''.join(f'<span class="code-line{" focus-line" if i==focus else ""}"><span class="ln" aria-hidden="true">{first+i}</span><span class="code-text">{e(l) if l else " "}</span></span>' for i,l in enumerate(lines))
    note='この例では cached-proof.lrat も同じディレクトリに必要です。<a href="downloads/cached-proof.lrat" download>LRATファイル</a>' if n=='bv_check' else ''
    return f'''<section class="panel proof-panel" aria-labelledby="proof-{ids[n]}"><div class="panel-head"><h2 id="proof-{ids[n]}">証明例</h2><div class="button-group"><button class="copy-btn" type="button" data-copy="snippet-{ids[n]}">コードをコピー</button><button class="copy-btn secondary" type="button" data-copy="full-{ids[n]}">共通定義込み</button></div></div><div class="code-wrap"><pre class="proof-code" aria-label="Lean 4 証明例"><code>{rows}</code></pre></div><div class="proof-note"><span class="focus-key"></span>ハイライト行が観測対象<span class="separator">·</span>{e(source)}<span class="separator">·</span>Lean 4.19.0</div>{f'<p class="inline-note">{note}</p>' if note else ''}<textarea id="snippet-{ids[n]}" hidden>{e(chr(10).join(lines))}</textarea><textarea id="full-{ids[n]}" hidden>{e(full)}</textarea></section>'''

def info_state(label,side,data):
    g=data['goals']; count=len(g)
    if not g: body='<div class="no-goals"><span class="check-symbol">✓</span> no goals</div>'
    else:
        body=''.join(f'<pre class="goal"><code>{e(t)}</code></pre>' for t in data['pretty'])
    return f'<section class="state {side}"><div class="state-head"><span>{e(label)}</span><span class="goal-count">{count} {"goal" if count==1 else "goals"}</span></div>{body}</section>'

def assignment_panel(n,r):
    """Present the actual original-goal compositions, plus the raw graph audit."""
    st=r['info']['states']; graph=st['assignments']; flow=r['diagram']['flow']
    nodes={v['id']:v for v in graph['nodes']}
    entries=[]
    for i,(root,c) in enumerate(zip(flow['roots'],graph['rootChecks'])):
        raw=nodes[c['id']]
        route=', '.join(f'ゴール {j+1}' for j in root['after']) or (
            '未証明の穴' if root['kind']=='hole' else '内部に保留' if root['kind']=='pending' else 'ゴール解消')
        if root['kind'] in ('retain','update'): route='同一のゴール → '+route
        raw_term=raw.get('pretty', '代入なし（同一メタ変数）' if raw['kind']=='open' else '遅延抽象化')
        if root['openOutside']: route+=f' · 表示外の未解決メタ変数 {root["openOutside"]}件'
        check='型検査成功' if c['typeChecked'] else '型検査失敗'
        entries.append(f'<section class="assignment-root" data-before="{i}" data-kind="{root["kind"]}" data-after="{",".join(map(str,root["after"]))}"><div class="assignment-heading"><strong>ゴール {i+1}</strong><span>{e(route)}</span><span class="assignment-check">{check}</span></div><p>代入項（Leanの整形表示）</p><pre class="assignment-term direct"><code>{e(raw_term)}</code></pre><p>代入を展開した証明項</p><pre class="assignment-term composed"><code>{e(c["composed"])}</code></pre></section>')
    if not entries:entries.append('<p class="inline-note">実行前からゴールがないため、代入対象はありません。</p>')
    transient=[x for x in graph['nodes'] if x['kind']=='expr' and not x['typeChecked']]
    internal=sum(x['kind']=='expr' for x in graph['nodes'])
    delayed=sum(x['kind']=='delayed' for x in graph['nodes'])
    detail=''.join(f'<li><code>{e(x["id"])}</code> — {e(x["checkError"])}</li>' for x in transient)
    note=f'<p class="inline-note">内部の一時的な局所コンテキストにおける個別型検査が成立しなかった代入: {len(transient)}件。元のゴールへの合成証明項の型検査は別に成功しています。</p><ul>{detail}</ul>' if transient else ''
    return f'<section class="panel assignment-panel" aria-labelledby="assignment-{ids[n]}"><div class="panel-head"><h2 id="assignment-{ids[n]}">証明項の代入</h2><a class="subtle-link" href="downloads/proof-assignments.json" download>検証データ</a></div><p class="assignment-intro">Lean の実際のメタ変数コンテキストから取得。元のゴールの局所コンテキストで合成した証明項を型検査し、その未解決ゴールを独立に照合。</p>{"".join(entries)}<p class="assignment-summary">直接の式代入 {internal}件 · 遅延抽象化 {delayed}件</p>{note}</section>'

def detail(n,r):
    slug=ids[n]; key,category=cats[n]; idx=names.index(n)
    regular='info' in r
    tactic=r['info']['tactic'] if regular else n
    warning={'hole':'ゴール数が 0 でも sorryAx による穴が残るため、証明の成功ではありません。','trusted':'この例は実行成功ですが、ネイティブ計算・コード生成器等の追加の信頼基盤を利用します。','negative':'実際に Lean が出力したエラーを掲載しています。成功状態・図解はありません。','internal':'内部用の登録構文です。独立した証明例の実行は対象外です。'}.get(r['status'])
    if n=='swap':warning='本書の自作拡張です。Lean の標準登録構文ではありません。'
    parser_text=''.join(f'<code>{e(k)}</code>' for k in parser[n]) or '<span>自作拡張（標準の登録一覧外）</span>'
    info_meta=''
    if regular:
        info=r['info']; info_meta=f'{e(r["source"])} · {info["line"]}:{info["column"]+1}–{info["endColumn"]}'
    header=f'''<div class="detail-header"><nav class="crumbs" aria-label="パンくずリスト"><a href="#overview">タクティック一覧</a><span>/</span><a href="#group-{key}" data-group-link="{key}">{e(category)}</a></nav><div class="detail-title"><h1><code>{e(title(n))}</code></h1>{status(r)}</div><p class="description">{e(r["desc"])}</p>{f'<p class="warning {r["status"]}">{e(warning)}</p>' if warning else ''}</div>'''
    if regular:
        flow=f'''<div class="detail-grid"><section class="panel figure-panel"><div class="panel-head"><h2>図解</h2><a class="subtle-link" href="{diagram[n]}" target="_blank" rel="noopener">SVG を開く</a></div><div class="diagram-frame"><img loading="lazy" src="{diagram[n]}" alt="{e(n)} の実行前と実行後の証明状態の対応図" width="486" height="268"></div><div class="figure-caption"><span>{'手作業の図解' if r['manual'] else '操作の模式図・検証済みのゴール遷移'}</span><span>{e(info_meta)}</span></div></section><section class="panel info-panel"><div class="panel-head"><h2>InfoView</h2><button class="copy-btn secondary" type="button" data-copy="info-{slug}">状態をコピー</button></div>{info_state('実行直前','before',r["info"]["states"]["before"])}<div class="observed"><span>実行した一手</span><code>{e(tactic)}</code></div>{info_state('実行直後','after',r["info"]["states"]["after"])}<textarea id="info-{slug}" hidden>{e("実行直前"+chr(10)+chr(10).join(r['info']['states']['before']['pretty'])+chr(10)+chr(10)+tactic+chr(10)+chr(10)+"実行直後"+chr(10)+(chr(10).join(r['info']['states']['after']['pretty']) or "no goals"))}</textarea></section>{proof_block(n,r)}{assignment_panel(n,r)}</div>'''
    elif 'negative' in r:
        neg=r['negative']
        flow=f'''<div class="detail-grid diagnostic-grid"><section class="panel"><div class="panel-head"><h2>エラー再現コード</h2><button class="copy-btn" data-copy="neg-{slug}">コピー</button></div><pre class="plain-code"><code>{e(neg['code'])}</code></pre><textarea id="neg-{slug}" hidden>{e(neg['code'])}</textarea></section><section class="panel"><div class="panel-head"><h2>Lean の診断</h2><span class="exit-code">exit {e(neg['exit'])}</span></div><pre class="error-code"><code>{e(neg['message'])}</code></pre></section></div>'''
    else:
        flow='<section class="panel empty-panel"><h2>内部構文</h2><p>独立したタクティックとして実行する構文ではないため、InfoView・図解・証明例はありません。</p></section>'
    prev=f'<a class="page-neighbor" href="#tactic-{ids[names[idx-1]]}"><span>前の項目</span><code>{e(names[idx-1])}</code></a>' if idx else ''
    nxt=f'<a class="page-neighbor next" href="#tactic-{ids[names[idx+1]]}"><span>次の項目</span><code>{e(names[idx+1])}</code></a>' if idx+1<len(names) else ''
    return f'''<article class="detail-page" id="tactic-{slug}" data-view="detail" data-name="{e(n)}" data-category="{key}">{header}{flow}<details class="source-details"><summary>登録パーサー・検証範囲</summary><div class="parser-list">{parser_text}</div><p>{'強調されたソース範囲の前後を Lean の実際の InfoTree から抽出しています。' if regular else '登録一覧と実行結果を区別して記録しています。'}</p></details><nav class="pager" aria-label="前後の項目">{prev}{nxt}</nav></article>'''

def card(n):
    r=records[n]
    img=f'<div class="card-image"><img src="{diagram[n]}" loading="lazy" alt="" width="486" height="268"></div>' if n in diagram else ''
    return f'<a class="feature-card" href="#tactic-{ids[n]}">{img}<div class="card-copy"><code>{e(n)}</code><p>{e(r["desc"])}</p></div></a>'

def index_row(n):
    r=records[n]
    return f'<a class="index-row" href="#tactic-{ids[n]}" data-entry="{ids[n]}" data-group="{cats[n][0]}" data-status="{r["status"]}"><div><code>{e(n)}</code><span class="row-desc">{e(r["desc"])}</span></div>{status(r)}</a>'

def sidenav_group(key,label,items):
    ns=sorted(items.split('|'),key=str.casefold)
    return f'<section class="nav-group" data-nav-group="{key}"><button class="nav-group-toggle" type="button" aria-expanded="true"><span>{label}</span><span class="nav-count">{len(ns)}</span><span class="chevron" aria-hidden="true"></span></button><div class="nav-items">' + ''.join(f'<a href="#tactic-{ids[n]}" class="nav-item" data-nav="{ids[n]}" title="{e(n)}"><code>{e(n)}</code>{f"<span class='small-dot {records[n]['status']}'></span>" if records[n]["status"]!="checked" else ""}</a>' for n in ns)+'</div></section>'

nav=''.join(sidenav_group(*g) for g in groups)
index_groups=''.join(f'<section class="index-group" id="group-{key}" data-index-group="{key}"><h3>{label}<span>{len(items.split("|"))}</span></h3><div class="index-rows">{"".join(index_row(n) for n in sorted(items.split("|"),key=str.casefold))}</div></section>' for key,label,items in groups)
features=''.join(card(n) for n in ['intro h','apply f','constructor','cases h','rw [h]','induction n'])
filters='<option value="all">すべての分類</option>'+''.join(f'<option value="{k}">{l}</option>' for k,l,_ in groups)
status_options='<option value="all">すべての検証状態</option>'+''.join(f'<option value="{k}">{l}</option>' for k,l in status_labels.items())
audit=''.join(f'<tr><td><a href="#tactic-{ids[x["entry"]]}"><code>{e(x["name"])}</code></a></td><td><code>{e(x["kind"])}</code></td><td>{e(status_labels.get(x["status"],"同じ表面構文"))}</td></tr>' for x in coverage)
details=''.join(detail(n,r) for n,r in records.items())

# Data only for client-side search. All content is pre-rendered HTML.
entries=[{'id':ids[n],'name':n,'group':cats[n][0],'status':r['status'],'search':' '.join([n,r['desc'],r.get('info',{}).get('tactic',''),*parser[n]]).lower()} for n,r in records.items()]
data=json.dumps(entries,ensure_ascii=False).replace('<','\\u003c')
ogp.render(out, diagram['intro h'], len(records), len(diagram))
header='''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light">
'''+ogp.metadata(len(records),len(diagram))+'''
<title>Visual Lean 4 Reference</title><script>document.documentElement.classList.add("js")</script><link rel="stylesheet" href="styles.css"></head><body>'''
shell=f'''<a class="skip-link" href="#main">本文へ移動</a><header class="topbar"><button id="menu" class="mobile-menu" type="button" aria-label="索引を開く" aria-expanded="false"><span></span><span></span><span></span></button><a href="#overview" class="brand"><span class="brand-icon" aria-hidden="true"><i></i><i></i><i></i></span><span>Visual Lean 4 <b>Reference</b></span></a><span class="version">v4.19.0</span><div class="top-search"><label for="search" class="sr-only">タクティックを検索</label><span class="search-icon" aria-hidden="true"></span><input id="search" type="search" placeholder="タクティックを検索…" autocomplete="off"><kbd>/</kbd></div><a href="#about" class="top-about">検証について</a></header><div class="layout"><aside class="sidebar" id="sidebar"><div class="sidebar-top"><a href="#overview" class="home-link" aria-current="page"><span class="home-icon">▦</span>タクティック一覧</a><div class="sidebar-label"><span>タクティック索引</span><span id="nav-total">186</span></div></div><nav id="tactic-nav" aria-label="タクティック索引">{nav}</nav><div class="sidebar-bottom"><a href="#about">網羅性と検証方法</a><a href="downloads/Visual-Lean4-Reference.pdf" download>PDF版</a></div></aside><button class="overlay" id="overlay" type="button" aria-label="索引を閉じる"></button><main id="main" tabindex="-1"><div class="main-inner">'''
overview=f'''<article id="overview" class="overview" data-view="overview"><div class="intro"><div class="intro-text"><h1>Visual Lean 4<br><span>Reference</span></h1><p>タクティックの一手で、証明状態がどう変わるか。<br class="desktop-break">図・Leanコード・実際のInfoViewを並べて理解する。</p><div class="intro-meta"><span><strong>186</strong> 項目</span><span><strong>175</strong> 図解</span><span><strong>350</strong> 証明状態</span></div></div><div class="intro-visual"><img src="{diagram['intro h']}" alt="intro の図解：含意から仮定と新しい目標へ" width="486" height="268"><span class="intro-img-label"><code>intro h</code><span>仮定を導入する</span></span></div></div><section class="featured" id="featured"><div class="section-title"><h2>よく使うタクティック</h2><span>図解から始める</span></div><div class="feature-grid">{features}</div></section><section class="catalog" id="catalog"><div class="section-title"><h2>すべてのタクティック</h2><span id="result-count">186 件</span></div><div class="filter-row"><label><span class="sr-only">分類</span><select id="category-filter">{filters}</select></label><label><span class="sr-only">検証状態</span><select id="status-filter">{status_options}</select></label><button id="reset-filter" class="plain-btn" type="button">リセット</button></div><p id="no-results" hidden>該当するタクティックがありません。別のキーワードで検索してください。</p>{index_groups}</section></article>'''
about=f'''<article id="about" data-view="about" class="about-page"><nav class="crumbs"><a href="#overview">タクティック一覧</a><span>/</span><span>検証について</span></nav><h1>網羅性と機械検証</h1><p>Lean 4.19.0 と Std のタクティック文書登録 API から正規パーサー187件と登録別形式1件を抽出しています。表面構文が同じ3件のBVマクロは同じ項目に統合し、自作の <code>swap</code> を追加しました。</p><div class="stats-grid"><div><strong>188</strong><span>登録構文</span></div><div><strong>172</strong><span>実行成功例</span></div><div><strong>175</strong><span>図解・観測範囲</span></div><div><strong>350</strong><span>実行前後の状態</span></div></div><h2>検証区分</h2><div class="status-table">{''.join(f'<div>{status({"status":k})}<strong>{v}</strong></div>' for k,v in [("checked",168),("trusted",4),("hole",3),("negative",9),("internal",2)])}</div><h2>図の読み方</h2><p>同じ図形は同じ表示上の式を示します（各項目内のみ）。濃い枠はゴール、その他は仮定です。左右のゴール順序と、上から下への変化を表します。外側の矢印は元ゴールへの代入が参照する実際の部分ゴール、または検証済みの解消を示します。灰色は同一ゴールの保持、赤は未証明。緑・赤の仮定枠は追加・削除、入力矢印は証明項の自由変数の利用です。</p><p>最初の20項目は手作業の図解、残り155項目は各タクティックの操作を説明する模式図と、実際のメタ変数代入に基づくゴールの遷移図を組み合わせています。式は深さ2の投影で、大きな式は一記号にまとめます。中央の模式図は操作の説明であり、タクティック実装の全内部ステップを再現するものではありません。</p><h2>観測と再現</h2><p>強調行のソース範囲と Lean の実際の TacticInfo を照合し、実行前後の状態を取得しました。元のゴールに対する合成証明項を元の局所コンテキストで型検査し、Lean の instantiateMVars/getMVars から得た未解決ゴールと図の矢印を独立に照合しました。内部代入の式構造・参照も保存しています。これは掲載した具体例の対応の検証であり、任意の入力におけるタクティックの一般的意味論の証明ではありません。未証明・エラー例は通常の成功例と区別しています。</p><p>Mathlib 固有の構文・conv 内部の別言語カテゴリ・後続版の Lean は対象外です。</p><h2>資料をダウンロード</h2><div class="download-list"><a href="downloads/Visual-Lean4-Reference.pdf" download><strong>PDF版</strong><span>印刷用PDF</span></a><a href="downloads/Visual-Lean4-Reference.typ" download><strong>Typstソース</strong><span>自己完結した文書</span></a><a href="downloads/Visual-Lean4-Reference.zip" download><strong>Lean・検証ソース</strong><span>証明例と検証プログラム</span></a><a href="downloads/Visual-Lean4-HTML.zip" download><strong>HTML版</strong><span>オフライン閲覧用</span></a><a href="downloads/proof-assignments.json" download><strong>証明項の検証データ</strong><span>構造化したメタ変数代入と型検査</span></a></div><h2>登録構文の監査表</h2><div class="audit-scroll"><table class="audit"><thead><tr><th>登録名</th><th>パーサー</th><th>検証状態</th></tr></thead><tbody>{audit}</tbody></table></div></article>'''
footer='''<footer class="footer"><span>Visual Lean 4 Reference · Lean 4.19.0</span><a href="#about">検証・ダウンロード</a></footer></div></main></div><div id="toast" role="status" aria-live="polite"></div>'''
(out/'index.html').write_text(header+shell+overview+details+about+footer+f'<script type="application/json" id="search-data">{data}</script><script src="app.js"></script></body></html>',encoding='utf-8')
d=out/'downloads';d.mkdir(exist_ok=True)
(d/'proof-assignments.json').write_text(json.dumps({n:{'tactic':r['info']['tactic'],'assignments':r['info']['states']['assignments'],'flow':r['diagram']['flow']} for n,r in records.items() if 'info' in r},ensure_ascii=False,indent=2))
for name in ['Visual-Lean4-Reference.pdf','Visual-Lean4-Reference.typ','cached-proof.lrat','verification.txt']:
    shutil.copyfile(src/name,d/name)
shutil.copyfile(src/'deliver/Visual-Lean4-Reference.zip',d/'Visual-Lean4-Reference.zip')
print(f'Exported {len(records)} HTML entries, {len(diagram)} original Typst SVGs, {len(coverage)} parser rows')

(() => {
  "use strict";
  const $ = s => document.querySelector(s);
  const $$ = s => [...document.querySelectorAll(s)];
  const data = JSON.parse($("#search-data").textContent);
  const byId = new Map(data.map(x => [x.id, x]));
  const views = $$("[data-view]");
  const nav = new Map($$("[data-nav]").map(x => [x.dataset.nav, x]));
  const rows = new Map($$("[data-entry]").map(x => [x.dataset.entry, x]));
  const search = $("#search"), category = $("#category-filter"), status = $("#status-filter");
  let current = "", toastTimer;
  function setMobile(open) {
    document.body.classList.toggle("nav-open", open);
    $("#menu").setAttribute("aria-expanded", String(open));
    $("#menu").setAttribute("aria-label", open ? "索引を閉じる" : "索引を開く");
  }
  function expand(group, open) {
    const toggle = group.querySelector(".nav-group-toggle");
    toggle.setAttribute("aria-expanded", String(open));
  }
  function notify(message) {
    const el = $("#toast");
    el.textContent = message; el.classList.add("visible");
    clearTimeout(toastTimer); toastTimer = setTimeout(() => el.classList.remove("visible"), 2500);
  }
  function normalize(s) { return s.normalize("NFKC").toLowerCase().trim(); }
  function filter() {
    const q = normalize(search.value);
    const terms = q.split(/\s+/).filter(Boolean);
    const group = category.value, state = status.value;
    let count = 0;
    for (const x of data) {
      const match = terms.every(t => normalize(x.search).includes(t)) &&
        (group === "all" || x.group === group) &&
        (state === "all" || x.status === state);
      rows.get(x.id).hidden = !match;
      nav.get(x.id).hidden = !match;
      if (match) count++;
    }
    for (const node of $$("[data-index-group]")) {
      const count = node.querySelectorAll("[data-entry]:not([hidden])").length;
      node.hidden = count === 0;
      node.querySelector("h3 span").textContent = count;
    }
    for (const node of $$("[data-nav-group]")) {
      const count = node.querySelectorAll("[data-nav]:not([hidden])").length;
      node.hidden = count === 0;
      node.querySelector(".nav-count").textContent = count;
      if (q || group !== "all" || state !== "all") expand(node, true);
    }
    $("#result-count").textContent = count + " 件";
    $("#nav-total").textContent = count;
    $("#no-results").hidden = count !== 0;
    $("#featured").hidden = Boolean(q || group !== "all" || state !== "all");
    $(".intro").hidden = Boolean(q || group !== "all" || state !== "all");
  }
  function reset() { search.value=""; category.value="all"; status.value="all"; filter(); }
  function view(id, scroll, group) {
    if (id !== "overview" && id !== "about" && !byId.has(id)) id="overview";
    const target = id === "overview" || id === "about" ? id : "tactic-"+id;
    for (const el of views) el.classList.toggle("active-view",el.id===target);
    for (const [key, node] of nav) key===id?node.setAttribute("aria-current","page"):node.removeAttribute("aria-current");
    $(".home-link").toggleAttribute("aria-current",id==="overview"); 
    if(id==="overview") $(".home-link").setAttribute("aria-current","page");
    if (id!=="overview"&&id!=="about") {
      const x=byId.get(id); document.title=x.name+" · Visual Lean 4 Reference";
      const selected=nav.get(id);
      if(selected){
        const node=selected.closest(".nav-group");
        expand(node,true);
        // Do not disturb the main viewport when scrolling the sidebar.
        if(!selected.hidden && window.innerWidth>710) {
          const a=selected.getBoundingClientRect(), b=$("#sidebar").getBoundingClientRect();
          if(a.top<b.top+78 || a.bottom>b.bottom) $("#sidebar").scrollTop += a.top-b.top-110;
        }
      }
    } else document.title=(id==="about"?"網羅性と機械検証 · ":"")+"Visual Lean 4 Reference";
    current=id;
    setMobile(false);
    if(scroll) window.scrollTo({top:0,behavior:"instant"});
    if(group) requestAnimationFrame(()=>document.getElementById("group-"+group)?.scrollIntoView({block:"start"}));
  }
  function route(scroll=true) {
    let h; try { h=decodeURIComponent(location.hash.slice(1)); } catch { h="overview"; }
    if(h.startsWith("tactic-")) view(h.slice(7),scroll);
    else if(h.startsWith("group-")) {
      const g=h.slice(6); reset(); category.value=g; filter(); view("overview",scroll,g);
    } else view(h==="about"?"about":"overview",scroll);
  }
  function goOverview() {
    if(current!=="overview") { history.replaceState(null,"","#overview"); view("overview",true); }
  }
  search.addEventListener("input",()=>{goOverview();filter();window.scrollTo({top:0,behavior:"instant"});});
  search.addEventListener("keydown",e=>{
    if(e.key==="Enter"){const found=data.filter(x=>!rows.get(x.id).hidden);if(found.length===1){location.hash="tactic-"+found[0].id;search.blur();}}
  });
  category.addEventListener("change",filter);
  status.addEventListener("change",filter);
  $("#reset-filter").addEventListener("click",()=>{reset();if(location.hash.startsWith("#group-")) history.replaceState(null,"","#overview");});
  $(".home-link").addEventListener("click",reset);
  $(".brand").addEventListener("click",reset);
  $$(".nav-group-toggle").forEach(b=>b.addEventListener("click",()=>expand(b.closest(".nav-group"),b.getAttribute("aria-expanded")!=="true")));
  $("#menu").addEventListener("click",()=>setMobile(!document.body.classList.contains("nav-open")));
  $("#overlay").addEventListener("click",()=>setMobile(false));
  document.addEventListener("keydown",e=>{
    const typing=/INPUT|TEXTAREA|SELECT/.test(document.activeElement?.tagName || "");
    if((e.key==="/"&&!typing)||((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="k")){
      e.preventDefault();search.focus();search.select();
    }
    if(e.key==="Escape"){if(document.body.classList.contains("nav-open"))setMobile(false);else if(document.activeElement===search)search.blur();}
  });
  document.addEventListener("click",async e=>{
    const btn=e.target.closest("[data-copy]"); if(!btn)return;
    const text=document.getElementById(btn.dataset.copy)?.value;
    if(text===undefined)return;
    try {
      if(navigator.clipboard&&window.isSecureContext)await navigator.clipboard.writeText(text);
      else { const ta=document.createElement("textarea");ta.value=text;ta.style.position="fixed";ta.style.opacity="0";document.body.append(ta);ta.select();const ok=document.execCommand("copy");ta.remove();if(!ok)throw Error("copy");}
      notify("クリップボードにコピーしました");
    } catch {notify("コピーできませんでした。コードを選択してコピーしてください。");}
  });
  window.addEventListener("hashchange",()=>route());
  // Initial category list is compact, with the common proof group open.
  for(const group of $$("[data-nav-group]"))expand(group,group.dataset.navGroup==="base");
  if(location.protocol==="file:") document.querySelector("a[href='downloads/Visual-Lean4-HTML.zip']").hidden=true;
  filter();route(false);
})();

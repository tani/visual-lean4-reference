from pathlib import Path
import json, sys
from lxml import html
from xml.etree import ElementTree as ET
import ogp
src=Path(sys.argv[1]); out=Path(sys.argv[2]); r=json.loads((src/'records.json').read_text()); doc=html.fromstring((out/'index.html').read_text())
def cls(c):return "contains(concat(' ', normalize-space(@class), ' '), ' "+c+" ')"
articles=doc.xpath("//article["+cls("detail-page")+"]")
assert len(articles)==len(r)==186
assert len(doc.xpath("//*["+cls("index-row")+"]"))==len(r)
assert len(doc.xpath("//*[@data-nav]"))==len(r)
assert len(doc.xpath("//table["+cls("audit")+"]/tbody/tr"))==188
ids=doc.xpath("//*[@id]/@id"); assert len(ids)==len(set(ids))
for a in doc.xpath("//a[starts-with(@href,'#')]"):
    assert a.get('href')[1:] in ids,a.get('href')
for resource in doc.xpath("//img[@src] | //script[@src] | //link[@href] | //a[@download] | //a[contains(@href,'.svg')]"):
    p=resource.get('src') or resource.get('href')
    if resource.tag == 'link' and resource.get('rel') == 'canonical':
        assert p == ogp.SITE_URL, p
        continue
    if p.endswith('Visual-Lean4-HTML.zip'):continue
    assert (out/p).is_file(),p
nfig=0
assignment_data=json.loads((out/"downloads/proof-assignments.json").read_text())
assert set(assignment_data)=={n for n,x in r.items() if "info" in x}
for item in articles:
    name=item.get('data-name'); record=r[name]
    if 'info' in record:
        nfig+=1
        fig=item.xpath(".//*["+cls("diagram-frame")+"]/img")[0]
        root=ET.parse(out/fig.get('src')).getroot()
        assert root.tag.endswith('svg'),name
        assert len(item.xpath(".//*["+cls("state")+"]"))==2
        for side in ['before','after']:
            st=record['info']['states'][side]
            goals=item.xpath(".//*["+cls("state")+" and "+cls(side)+"]//*["+cls("goal")+"]/code")
            assert [x.text_content() for x in goals]==st['pretty'],(name,side)
        assert item.xpath(".//*["+cls("observed")+"]/code")[0].text_content()==record['info']['tactic']
        assert [x.text_content() for x in item.xpath(".//*["+cls("proof-code")+"]//*["+cls("code-text")+"]")]==[l if l else ' ' for l in record['proof']],name
        assert item.xpath(".//*["+cls("focus-line")+"]//*["+cls("code-text")+"]")[0].text_content()==record['proof'][record['focus']]
        evidence=assignment_data[name]
        assert evidence=={'tactic':record['info']['tactic'],'assignments':record['info']['states']['assignments'],'flow':record['diagram']['flow']}
        checks=evidence['assignments']['rootChecks']; roots=evidence['flow']['roots']
        shown=item.xpath(".//*["+cls("assignment-root")+"]")
        assert len(shown)==len(checks)==len(roots),name
        for el,c,root in zip(shown,checks,roots):
            assert el.get('data-before')==str(root['before']) and el.get('data-kind')==root['kind']
            assert el.get('data-after')==','.join(map(str,root['after']))
            assert el.xpath(".//*["+cls("composed")+"]/code")[0].text_content()==c['composed']
            assert c['typeChecked']

    elif 'negative' in record:
        assert item.xpath(".//*["+cls("error-code")+"]/code")[0].text_content()==record['negative']['message'],name
        assert item.xpath(".//*["+cls("plain-code")+"]/code")[0].text_content()==record['negative']['code'],name
    else: assert not item.xpath(".//*["+cls("diagram-frame")+" or "+cls("state")+"]"),name
assert nfig==175
print("PASS: 186 HTML entries; 175 SVGs; 350 exact InfoView states; 175 original proof excerpts; 9 actual diagnostics; 188 parser rows; all IDs and local links; 175 proof-assignment evidence records")

# Social crawlers must find the complete preview in the HTML head, without JS.
head = doc.xpath("/html/head")[0]
assert head.xpath("link[@rel='canonical']/@href") == [ogp.SITE_URL]
description = ogp.description(len(r), nfig)
assert head.xpath("title/text()") == [ogp.TITLE]
for attr, values in {
    "property": {
        "og:type": "website", "og:site_name": ogp.TITLE,
        "og:title": ogp.TITLE, "og:description": description,
        "og:locale": "ja_JP", "og:url": ogp.SITE_URL,
        "og:image": ogp.SITE_URL + ogp.IMAGE,
        "og:image:secure_url": ogp.SITE_URL + ogp.IMAGE,
        "og:image:type": "image/png", "og:image:width": str(ogp.WIDTH),
        "og:image:height": str(ogp.HEIGHT), "og:image:alt": ogp.ALT,
    },
    "name": {
        "description": description, "twitter:card": "summary_large_image",
        "twitter:title": ogp.TITLE, "twitter:description": description,
        "twitter:image": ogp.SITE_URL + ogp.IMAGE, "twitter:image:alt": ogp.ALT,
    },
}.items():
    for key, value in values.items():
        assert head.xpath(f"meta[@{attr}='{key}']/@content") == [value], key
ogp.assert_image(out / ogp.IMAGE)
print("PASS: static canonical URL, Open Graph, Twitter Card, 1200 × 630 PNG")

from pathlib import Path
import json, sys
from lxml import html
from xml.etree import ElementTree as ET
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
    if p.endswith('Visual-Lean4-HTML.zip'):continue
    assert (out/p).is_file(),p
nfig=0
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
    elif 'negative' in record:
        assert item.xpath(".//*["+cls("error-code")+"]/code")[0].text_content()==record['negative']['message'],name
        assert item.xpath(".//*["+cls("plain-code")+"]/code")[0].text_content()==record['negative']['code'],name
    else: assert not item.xpath(".//*["+cls("diagram-frame")+" or "+cls("state")+"]"),name
assert nfig==175
print("PASS: 186 HTML entries; 175 SVGs; 350 exact InfoView states; 175 original proof excerpts; 9 actual diagnostics; 188 parser rows; all IDs and local links")

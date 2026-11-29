"""Import Caṅkam anthologies from the Tamil Virtual Academy library (tamilvu.org).

    python pipeline/import_tvu.py CACHE_DIR

Downloads each anthology's pages once into CACHE_DIR, then writes
data/build/<text>.json in the same shape as import_pm.py. Tamil Virtual Academy
prints the words separated, with each poem's colophon:

  ainkurunuru  Aiṅkuṟunūṟu (l1230), 500 poems; 129 and 130 are lost. Tiṇai and poet go
               by the hundred; each decad has its title; a kūṟṟu of "இதுவும் அது"
               means the same as the poem before.
  akananuru    Akanāṉūṟu (l1270), 400 poems, each with tiṇai, kūṟṟu and poet.
"""
from __future__ import annotations

import glob
import html
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_pm import AKAVAL_END, NARR_KUTRU, TINAI, bare  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://www.tamilvu.org/slet"
PAGES = {
    "ainkurunuru": [f"{BASE}/l1230/l1230sgb.jsp?from={a}&to={a + 9}" for a in range(1, 501, 10)],
    "akananuru": [f"{BASE}/l1270/l1270son.jsp?subid={i}" for i in range(3464, 3504)],
}


def txt(x: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", x))).strip()


HUNDREDS=[("marutam","மருதம்","ஓரம்போகியார்"),("neytal","நெய்தல்","அம்மூவனார்"),("kuṟiñci","குறிஞ்சி","கபிலர்"),
          ("pālai","பாலை","ஓதலாந்தையார்"),("mullai","முல்லை","பேயனார்")]

def ainkurunuru(files):
    poems={}
    for f in files:
      s=open(f,encoding='utf-8',errors='replace').read()
      s=re.sub(r'<(script|style)\b.*?</\1>','',s,flags=re.S|re.I)
      dm=re.search(r'class="mainpara">\s*(\d+)\s*-\s*(\d+)\s*([^<]+?)\s*</div>',s)
      decad=dm.group(3).strip() if dm else None
      parts=re.split(r"class='pn'>\s*(\d+)\s*<",s)
      for k in range(1,len(parts),2):
        n=int(parts[k]); body=parts[k+1]
        body=body[:body.find('l1230sge.jsp')] if 'l1230sge.jsp' in body else body
        lines=[];kutru=[]
        for m in re.finditer(r'<div class=["\']poem["\']>(.*?)</div>',body,re.S):
          inner=m.group(1)
          if '<i>' in inner:
            k_=txt(inner); k_=re.sub(r'\s*\d+\s*$','',k_)
            b=bare(k_)
            if b and len(b.split())<=8 and AKAVAL_END.search(b) and not NARR_KUTRU.search(k_) and not re.match(r'இதுவும்',k_):
              lines.append(b)          # refrain decads print the last line in the kūṟṟu's italics
            elif k_: kutru.append(k_)
            continue
          t=txt(inner)
          if not t or re.fullmatch(r'\d+',t) or 'கிடைக்கப்பெறவில்லை' in t: continue
          if len(t.split())>10: kutru.append(t); continue      # prose: the kūṟṟu set in roman type
          lines.append(bare(re.sub(r'\s+\d{1,2}\s*$','',t)))
        lines=[l for l in lines if l and 'கிடைக்கப்பெறவில்லை' not in l]
        poems[n]={'n':n,'lines':lines,'kutru':' '.join(kutru),'decad':decad}
    out=[]; prev=None
    for n in sorted(poems):
      p=poems[n]; k=p.pop('kutru')
      if re.fullmatch(r'இதுவும்\s*அது\.?',k) or not k or re.match(r'இனி வருகின்ற',k): k=prev
      else: prev=re.sub(r'\s*இனி வருகின்ற.*$','',k)
      if k: k=re.sub(r'\s*இனி வருகின்ற.*$','',k)
      if k: p['speaker_ta']=k
      t_,ta,poet=HUNDREDS[(n-1)//100]; p.update(tinai=t_,tinai_ta=ta,poet_ta=poet)
      if p['lines']: out.append(p)
    return out


def akananuru(files):
    poems={}
    for f in files:
      s=open(f,encoding='utf-8',errors='replace').read()
      parts=re.split(r'class="subhead">\s*(?:<a name="\d+"></a>)?\s*(\d+)\s*\.\s*([^<]*)<',s)
      for k in range(1,len(parts),3):
        n=int(parts[k]); tin=parts[k+1].strip(); body=parts[k+2]
        verse,_,after=body.partition('class="footer"')
        lines=[]
        for m in re.finditer(r'<div class="poem">(.*?)</div>',verse,re.S):
          t=txt(m.group(1))
          if t and not re.fullmatch(r'\d+',t): lines.append(bare(t))
        km=re.search(r'<div class="poem">(.*?)</div>',after,re.S)
        kt=txt(km.group(1)) if km else ''
        kutru,poet=kt,None
        mm=re.match(r'^(.*?)\s*-\s*([^-]+)$',kt) or re.match(r'^(.*\.)\s+([^.]+)$',kt)
        if mm: kutru,poet=mm.group(1).strip(),mm.group(2).strip()
        tid=next((v for kk,v in TINAI.items() if tin.startswith(kk)),None)
        rec={'n':n,'lines':[l for l in lines if l],'tinai_ta':tin}
        if tid: rec['tinai']=tid
        if kutru: rec['speaker_ta']=kutru
        if poet: rec['poet_ta']=poet.rstrip('.')
        poems[n]=rec
    # three poems where the etext sets the kūṟṟu and poet as the poem's last line
    FIX={137:("தலைமகன் பிரியும் எனக் கருதி வேறுபட்ட தலைமகட்குத் தோழி சொல்லியது","உறையூர் முதுகூத்தனார்"),
         204:("வினை முற்றிய தலைமகன் தேர்ப்பாகற்குச் சொல்லியது","மதுரைக் காமக்கணி நப்பாலத்தனார்"),
         238:("இரவுக்குறி வந்த தலைமகற்குத் தோழி சொல்லியது","கபிலர்")}
    for n,(k,po) in FIX.items():
      if n in poems and 'சொல்லியது' in poems[n]['lines'][-1]:
        poems[n]['lines'].pop(); poems[n]['speaker_ta']=k; poems[n]['poet_ta']=po
    for p in poems.values():
      if p.get('speaker_ta'): p['speaker_ta']=p['speaker_ta'].rstrip('.').strip()
    return [poems[n] for n in sorted(poems)]


def fetch(text: str, cache: Path) -> list[str]:
    d = cache / text
    d.mkdir(parents=True, exist_ok=True)
    files = []
    for i, url in enumerate(PAGES[text]):
        f = d / f"{i:03d}.html"
        if not f.exists() or f.stat().st_size < 3000:
            req = urllib.request.Request(url, headers={"User-Agent": "thamizh.ai import"})
            f.write_bytes(urllib.request.urlopen(req, timeout=60).read())
            time.sleep(0.5)
        files.append(str(f))
    return files


def main() -> None:
    cache = Path(sys.argv[1])
    for text, fn in (("ainkurunuru", ainkurunuru), ("akananuru", akananuru)):
        poems = fn(fetch(text, cache))
        (ROOT / f"data/build/{text}.json").write_text(json.dumps(poems, ensure_ascii=False, indent=1), encoding="utf-8")
        nums = [p["n"] for p in poems]
        print(f"{text}: {len(poems)} poems, {sum(len(p['lines']) for p in poems)} lines, "
              f"missing {sorted(set(range(1, max(nums) + 1)) - set(nums))}")


if __name__ == "__main__":
    main()

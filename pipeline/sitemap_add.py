"""Add a text's pages to web/sitemap.xml: its list page and every poem (or, for the long works,
every section). URLs already in the sitemap are left as they are.

    python pipeline/sitemap_add.py pattuppattu cilappatikaram
"""
from __future__ import annotations

import datetime
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://thamizh.ai"


def main() -> None:
    f = ROOT / "web/sitemap.xml"
    xml = f.read_text()
    today = datetime.date.today().isoformat()
    add = []
    for text in sys.argv[1:]:
        idx = json.loads((ROOT / f"web/data/{text}/index.json").read_text())
        urls = [f"{SITE}/anthology?t={text}"]
        for p in idx["poems"]:
            if p.get("sections"):
                urls += [f"{SITE}/poem?t={text}&amp;n={p['n']}&amp;s={s['s']}" for s in p["sections"]]
            else:
                urls.append(f"{SITE}/poem?t={text}&amp;n={p['n']}")
        add += [u for u in urls if f"<loc>{u}</loc>" not in xml]
    rows = "".join(f"<url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in add)
    f.write_text(xml.replace("</urlset>", rows + "</urlset>"))
    print(f"added {len(add)} urls")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Sincroniza Statcounter y sitemap.xml para todas las páginas indexables."""
from datetime import date
from html import unescape
from pathlib import Path
import re
from xml.sax.saxutils import escape

ROOT=Path(__file__).resolve().parents[1]
BASE_URL="https://imagenesypostales.com"
STATCOUNTER="""  <!-- Statcounter: IMAGENES Y POSTALES -->
  <script>var sc_project=13359488;var sc_invisible=1;var sc_security="c65a5a39";</script>
  <script src="https://www.statcounter.com/counter/counter.js" async></script>
  <noscript><div class="statcounter"><a title="Web Analytics Made Easy - Statcounter" href="https://statcounter.com/" target="_blank" rel="noopener noreferrer"><img class="statcounter" src="https://c.statcounter.com/13359488/0/c65a5a39/1/" alt="Web Analytics Made Easy - Statcounter"></a></div></noscript>
  <!-- End Statcounter -->"""
def page_files():
    excluded={".git","reports"}
    return sorted(p for p in ROOT.rglob("*.html") if not excluded.intersection(p.parts))
def canonical_url(html,path):
    m=re.search(r'<link\s+rel=["\\']canonical["\\']\s+href=["\\']([^"\\']+)["\\']',html,re.I)
    if not m: m=re.search(r'<link\s+href=["\\']([^"\\']+)["\\']\s+rel=["\\']canonical["\\']',html,re.I)
    if not m: raise RuntimeError(f"Falta canonical: {path.relative_to(ROOT)}")
    url=unescape(m.group(1)).strip()
    if not url.startswith(BASE_URL+"/"): raise RuntimeError(f"Canonical fuera del dominio: {url}")
    return url
def old_dates():
    p=ROOT/"sitemap.xml"
    if not p.exists(): return {}
    return {unescape(u).strip():d for u,d in re.findall(r"<loc>(.*?)</loc>\\s*<lastmod>(\\d{4}-\\d{2}-\\d{2})</lastmod>",p.read_text(encoding="utf-8"),re.S)}
def main():
    previous=old_dates(); today=date.today().isoformat(); urls={}
    for p in page_files():
        html=p.read_text(encoding="utf-8")
        if re.search(r'<meta[^>]+name=["\\']robots["\\'][^>]+content=["\\'][^"\\']*noindex',html,re.I): continue
        html=re.sub(r'\\s*<!-- Statcounter: IMAGENES Y POSTALES -->.*?<!-- End Statcounter -->\\s*',"\\n",html,flags=re.S)
        if not re.search(r"</head>",html,re.I): raise RuntimeError(f"Falta </head>: {p}")
        html=re.sub(r"</head>",STATCOUNTER+"\\n</head>",html,count=1,flags=re.I)
        p.write_text(html,encoding="utf-8")
        url=canonical_url(html,p)
        m=re.search(r'"dateModified"\\s*:\\s*"(\\d{4}-\\d{2}-\\d{2})"',html)
        urls[url]=m.group(1) if m else previous.get(url,today)
    entries="\\n".join(f"  <url><loc>{escape(u)}</loc><lastmod>{urls[u]}</lastmod></url>" for u in sorted(urls))
    (ROOT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\\n'+entries+"\\n</urlset>\\n",encoding="utf-8")
    print(f"StatCounter sincronizado en {len(urls)} páginas indexables; sitemap: {len(urls)} URLs.")
if __name__=="__main__": main()

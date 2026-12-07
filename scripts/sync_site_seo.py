#!/usr/bin/env python3
"""Sincroniza Statcounter y sitemap.xml para todas las páginas públicas.

Ejecutar desde cualquier directorio:
    python scripts/sync_site_seo.py

Antes de publicar contenido nuevo, este script:
- instala una sola vez el código Statcounter del sitio en cada página HTML indexable;
- descubre portada, biblioteca, categorías y publicaciones desde el árbol del proyecto;
- toma la URL canonical de cada página y regenera sitemap.xml sin duplicados;
- conserva robots.txt como punto de descubrimiento del sitemap.
"""
from datetime import date
from html import unescape
from pathlib import Path
import re
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
BASE_URL = "https://imagenesypostales.com"
STATCOUNTER = """  <!-- Statcounter: IMAGENES Y POSTALES -->
  <script type="text/javascript">
    var sc_project=13359488;
    var sc_invisible=1;
    var sc_security="c65a5a39";
  </script>
  <script type="text/javascript" src="https://www.statcounter.com/counter/counter.js" async></script>
  <noscript><div class="statcounter"><a title="Web Analytics Made Easy - Statcounter" href="https://statcounter.com/" target="_blank" rel="noopener noreferrer"><img class="statcounter" src="https://c.statcounter.com/13359488/0/c65a5a39/1/" alt="Web Analytics Made Easy - Statcounter" referrerPolicy="no-referrer-when-downgrade"></a></div></noscript>
  <!-- End Statcounter -->
"""

def page_files():
    files = [ROOT / "index.html", ROOT / "biblioteca" / "index.html"]
    for section in ("categorias", "publicaciones"):
        files.extend(sorted((ROOT / section).glob("*/index.html")))
    return [p for p in files if p.is_file()]

def canonical_url(html, path):
    match = re.search(
        r'<link\\s+rel=["\\']canonical["\\']\\s+href=["\\']([^"\\']+)["\\']',
        html,
        re.IGNORECASE,
    )
    if not match:
        match = re.search(
            r'<link\\s+href=["\\']([^"\\']+)["\\']\\s+rel=["\\']canonical["\\']',
            html,
            re.IGNORECASE,
        )
    if not match:
        raise RuntimeError(f"Falta canonical: {path.relative_to(ROOT)}")
    url = unescape(match.group(1)).strip()
    if not url.startswith(BASE_URL + "/") and url != BASE_URL + "/":
        raise RuntimeError(f"Canonical fuera del dominio esperado: {url}")
    return url

def main():
    urls = set()
    files = page_files()
    for path in files:
        html = path.read_text(encoding="utf-8")
        if re.search(r'<meta[^>]+name=["\\']robots["\\'][^>]+content=["\\'][^"\\']*noindex', html, re.I):
            continue
        # Retira el bloque administrado para evitar duplicados y reinstálalo una vez.
        html = re.sub(
            r'\\s*<!-- Statcounter: IMAGENES Y POSTALES -->.*?<!-- End Statcounter -->\\s*',
            "\\n",
            html,
            flags=re.S,
        )
        if not re.search(r'</head>', html, re.I):
            raise RuntimeError(f"Falta </head>: {path.relative_to(ROOT)}")
        html = re.sub(r'</head>', STATCOUNTER + "\\n</head>", html, count=1, flags=re.I)
        path.write_text(html, encoding="utf-8")
        urls.add(canonical_url(html, path))

    today = date.today().isoformat()
    entries = "\\n".join(
        f"  <url><loc>{escape(url)}</loc><lastmod>{today}</lastmod></url>"
        for url in sorted(urls)
    )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\\n'
        f'{entries}\\n'
        '</urlset>\\n'
    )
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    print(f"Statcounter sincronizado en {len(files)} páginas; sitemap: {len(urls)} URLs.")

if __name__ == "__main__":
    main()

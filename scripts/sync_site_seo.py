#!/usr/bin/env python3
"""Sincroniza Statcounter y sitemap.xml sin falsear fechas de actualización.

Ejecutar desde la raíz del repositorio:
    python scripts/sync_site_seo.py

Incluye portada, biblioteca, páginas informativas, categorías y publicaciones.
Conserva lastmod cuando el contenido no declara una fecha de modificación nueva.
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
    files = [
        ROOT / "index.html",
        ROOT / "biblioteca" / "index.html",
        ROOT / "sobre-el-proyecto" / "index.html",
        ROOT / "criterios-editoriales" / "index.html",
    ]
    for section in ("categorias", "publicaciones"):
        files.extend(sorted((ROOT / section).glob("*/index.html")))
    return [p for p in files if p.is_file()]

def canonical_url(html, path):
    patterns = (
        r'<link\s+rel=["\']canonical["\']\s+href=["\']([^"\']+)["\']',
        r'<link\s+href=["\']([^"\']+)["\']\s+rel=["\']canonical["\']',
    )
    for pattern in patterns:
        match = re.search(pattern, html, re.IGNORECASE)
        if match:
            url = unescape(match.group(1)).strip()
            if not url.startswith(BASE_URL + "/"):
                raise RuntimeError(f"Canonical fuera del dominio esperado: {url}")
            return url
    raise RuntimeError(f"Falta canonical: {path.relative_to(ROOT)}")

def previous_lastmods():
    path = ROOT / "sitemap.xml"
    if not path.is_file():
        return {}
    content = path.read_text(encoding="utf-8")
    return {
        unescape(url).strip(): value.strip()
        for url, value in re.findall(
            r"<loc>(.*?)</loc>\s*<lastmod>(\d{4}-\d{2}-\d{2})</lastmod>",
            content,
            flags=re.S,
        )
    }

def declared_modified_date(html):
    dates = re.findall(r'"dateModified"\s*:\s*"(\d{4}-\d{2}-\d{2})"', html)
    return dates[0] if dates else None

def main():
    urls = set()
    old_lastmods = previous_lastmods()
    lastmods = {}
    files = page_files()
    today = date.today().isoformat()

    for path in files:
        html = path.read_text(encoding="utf-8")
        if re.search(r'<meta[^>]+name=["\']robots["\'][^>]+content=["\'][^"\']*noindex', html, re.I):
            continue
        html = re.sub(
            r'\s*<!-- Statcounter: IMAGENES Y POSTALES -->.*?<!-- End Statcounter -->\s*',
            "\n",
            html,
            flags=re.S,
        )
        if not re.search(r'</head>', html, re.I):
            raise RuntimeError(f"Falta </head>: {path.relative_to(ROOT)}")
        html = re.sub(r'</head>', STATCOUNTER + "\n</head>", html, count=1, flags=re.I)
        path.write_text(html, encoding="utf-8")

        url = canonical_url(html, path)
        urls.add(url)
        lastmods[url] = declared_modified_date(html) or old_lastmods.get(url) or today

    entries = "\n".join(
        f"  <url><loc>{escape(url)}</loc><lastmod>{lastmods[url]}</lastmod></url>"
        for url in sorted(urls)
    )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f'{entries}\n'
        '</urlset>\n'
    )
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    print(f"Statcounter sincronizado en {len(files)} páginas; sitemap: {len(urls)} URLs.")

if __name__ == "__main__":
    main()

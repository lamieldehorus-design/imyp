#!/usr/bin/env python3
"""Quality gate for taxonomy coverage, static archives, links and tracking."""
from pathlib import Path
from html import unescape
import json,re,sys,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]; BASE="https://imagenesypostales.com"
def fail(msg): print("ERROR:",msg); return False
def main():
    ok=True; data=json.loads((ROOT/"data/taxonomy.json").read_text(encoding="utf-8"))
    arts=data["articles"]; tags={t["slug"]:t for t in data["tags"]}
    paths=[ROOT/"publicaciones"/a["slug"]/"index.html" for a in arts]
    for a,p in zip(arts,paths):
        if not p.exists(): ok=fail(f"publicación inexistente {p}") and ok; continue
        h=p.read_text(encoding="utf-8")
        if not a["tags"]: ok=fail(f"sin etiquetas {p}") and ok
        if "sc_project=13359488" not in h: ok=fail(f"StatCounter ausente {p}") and ok
        for s in a["tags"]:
            if s not in tags or not (ROOT/"etiquetas"/s/"index.html").exists(): ok=fail(f"archivo de etiqueta ausente {s}") and ok
            if f'href="/etiquetas/{s}/"' not in h: ok=fail(f"chip ausente {s} en {p}") and ok
    for p in (ROOT/"categorias").glob("*/index.html"):
        h=p.read_text(encoding="utf-8")
        if "GENERATED_CATEGORY_CATALOG" not in h: ok=fail(f"catálogo completo no generado {p}") and ok
    for p in (ROOT/"etiquetas").glob("*/index.html"):
        h=p.read_text(encoding="utf-8")
        if not re.search(r'<link rel="canonical" href="'+re.escape(BASE)+r'/etiquetas/',h): ok=fail(f"canonical de etiqueta incorrecto {p}") and ok
        if "sc_project=13359488" not in h: ok=fail(f"StatCounter ausente {p}") and ok
    try:
        root=ET.parse(ROOT/"sitemap.xml").getroot()
        urls=[x.text for x in root.findall("{*}url/{*}loc")]
        for p in paths+[ROOT/"etiquetas"/"index.html"]+list((ROOT/"etiquetas").glob("*/index.html")):
            url=BASE+"/"+p.relative_to(ROOT).as_posix().replace("index.html","")
            if url not in urls: ok=fail(f"URL no incluida en sitemap {url}") and ok
    except Exception as e: ok=fail(f"sitemap inválido: {e}") and ok
    print(f"Taxonomy QA: {len(arts)} publicaciones, {len(tags)} etiquetas, resultado={'OK' if ok else 'FALLO'}")
    return 0 if ok else 1
if __name__=="__main__": sys.exit(main())

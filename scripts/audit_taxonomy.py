#!/usr/bin/env python3
"""Comprueba que los archivos estáticos de taxonomía están completos y enlazados."""
from pathlib import Path
import json,re,sys,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]; BASE="https://imagenesypostales.com"
def main():
    errors=[]
    data=json.loads((ROOT/"data/taxonomy.json").read_text(encoding="utf-8"))
    tags={t["slug"]:t for t in data["tags"]}
    articles=data["articles"]
    expected_categories={a["category"] for a in articles}
    for a in articles:
        p=ROOT/"publicaciones"/a["slug"]/"index.html"
        if not p.exists(): errors.append(f"Publicación inexistente: {p}"); continue
        h=p.read_text(encoding="utf-8")
        if not a["tags"]: errors.append(f"Sin etiquetas: {p}")
        if "sc_project=13359488" not in h: errors.append(f"StatCounter ausente: {p}")
        if "TAXONOMY_TICKER" not in h or "tag-ticker" not in h: errors.append(f"Ticker ausente: {p}")
        for slug in a["tags"]:
            if slug not in tags: errors.append(f"Etiqueta no declarada: {slug}")
            if not (ROOT/"etiquetas"/slug/"index.html").exists(): errors.append(f"Archivo de etiqueta ausente: {slug}")
            if f'href="/etiquetas/{slug}/"' not in h: errors.append(f"Chip ausente {slug}: {p}")
    for cat in expected_categories:
        p=ROOT/"categorias"/cat/"index.html"
        if not p.exists(): errors.append(f"Categoría inexistente: {cat}"); continue
        h=p.read_text(encoding="utf-8")
        if "GENERATED_CATEGORY_CATALOG" not in h: errors.append(f"Catálogo de categoría ausente: {cat}")
        if "tag-ticker" not in h: errors.append(f"Ticker de categoría ausente: {cat}")
    for p in [ROOT/"etiquetas"/"index.html"]+list((ROOT/"etiquetas").glob("*/index.html")):
        h=p.read_text(encoding="utf-8")
        if "sc_project=13359488" not in h: errors.append(f"StatCounter ausente: {p}")
        if not re.search(r'<link rel="canonical" href="'+re.escape(BASE)+r'/etiquetas/',h): errors.append(f"Canonical incorrecto: {p}")
    try:
        root=ET.parse(ROOT/"sitemap.xml").getroot()
        urls={n.text for n in root.findall("{*}url/{*}loc")}
        expected={BASE+"/publicaciones/"+a["slug"]+"/" for a in articles}
        expected|={BASE+"/etiquetas/"}
        expected|={BASE+"/etiquetas/"+s+"/" for s in tags}
        expected|={BASE+"/categorias/"+c+"/" for c in expected_categories}
        for url in sorted(expected-urls): errors.append(f"URL ausente del sitemap: {url}")
    except Exception as exc: errors.append(f"Sitemap inválido: {exc}")
    print(f"Taxonomy QA: {len(articles)} publicaciones, {len(expected_categories)} categorías, {len(tags)} etiquetas.")
    if errors:
        print("\n".join("ERROR: "+e for e in errors))
        return 1
    print("Taxonomy QA: OK")
    return 0
if __name__=="__main__": sys.exit(main())

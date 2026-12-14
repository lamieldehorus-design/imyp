#!/usr/bin/env python3
"""Build static, content-derived tag archives and complete category listings.

The vocabulary is deliberately specific: a tag is assigned only when its
canonical phrase or a documented alias occurs in the visible article text.
This avoids title-only tagging and generic keyword stuffing.
"""
from collections import Counter, defaultdict
from datetime import date
from html import escape, unescape
from pathlib import Path
import json, re, unicodedata

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://imagenesypostales.com"
TAG_ROOT = ROOT / "etiquetas"
MARK_TICKER = '<!-- TAXONOMY_TICKER -->'
MARK_CHIPS = '<!-- TAXONOMY_CHIPS -->'
MARK_CATEGORY = '<!-- GENERATED_CATEGORY_CATALOG -->'

# Canonical label, slug, aliases. Aliases are grounded in the site's subject matter.
VOCAB = [
 ("Anunnaki","anunnaki",["Anunnaki","Anunna"]),
 ("Enki","enki",["Enki"]),
 ("Enlil","enlil",["Enlil"]),
 ("Credo Mutwa","credo-mutwa",["Credo Mutwa"]),
 ("Pueblos zulúes","pueblos-zulues",["zulú","zulúes","zulu","zulus"]),
 ("Sumeria","sumeria",["Sumeria","sumerio","sumerios"]),
 ("Mesopotamia","mesopotamia",["Mesopotamia","acadio","acadios","cuneiforme"]),
 ("Mitología egipcia","mitologia-egipcia",["mitología egipcia","dioses egipcios","Osiris","Thot","Maat"]),
 ("Mitología griega","mitologia-griega",["mitología griega","Hesíodo","Teogonía","Gea","Gaia"]),
 ("Mitología hitita","mitologia-hitita",["hitita","Kumarbi","Teššub"]),
 ("Inanna","inanna",["Inanna","Ereshkigal","Dumuzi"]),
 ("Marduk y Tiamat","marduk-tiamat",["Marduk","Tiamat","Enūma Eliš","Enuma Elish"]),
 ("Diluvio mesopotámico","diluvio-mesopotamico",["Atrahasis","Ziusudra","Utnapishtim","Diluvio"]),
 ("Civilizaciones antiguas","civilizaciones-antiguas",["civilizaciones antiguas","antiguas civilizaciones"]),
 ("Göbekli Tepe","gobekli-tepe",["Göbekli Tepe","Gobekli Tepe"]),
 ("Pakal y Palenque","pakal-palenque",["Pakal","Palenque","K’inich Janaab’"]),
 ("Sacsayhuamán","sacsayhuaman",["Sacsayhuamán","Sacsayhuaman"]),
 ("Luna","luna",["Luna","lunar","fases lunares"]),
 ("Simulación y Matrix","simulacion-matrix",["simulación","simulacion","Matrix","universo holográfico","holografía"]),
 ("Conciencia","conciencia",["conciencia","consciencia"]),
 ("Pensamiento crítico","pensamiento-critico",["pensamiento crítico","pensamiento critico","sesgo cognitivo","manipulación"]),
 ("Chakras","chakras",["chakras","chakra"]),
 ("Astrología","astrologia",["astrología","astrologia","zodiaco","horóscopo"]),
 ("Geometría sagrada","geometria-sagrada",["geometría sagrada","geometria sagrada","flor de la vida","proporción áurea"]),
 ("Conspiraciones","conspiraciones",["conspiración","conspiracion","falsa bandera","Operación Northwoods"]),
 ("Extraterrestres","extraterrestres",["extraterrestre","extraterrestres","SETI","Chitauri"]),
 ("Dimensiones","dimensiones",["dimensiones extra","dimensión","dimensiones","espacio-tiempo"]),
 ("Hermetismo","hermetismo",["hermetismo","Corpus Hermeticum","Hermes Trismegisto"]),
 ("Espiritualidad","espiritualidad",["espiritualidad","karma","reencarnación","meditación"]),
 ("Filosofía","filosofia",["filosofía","filosofia","libre albedrío","determinismo"]),
 ("Psicología y percepción","psicologia-percepcion",["psicología","psicologia","percepción","percepcion","memoria","disonancia cognitiva"]),
]
def norm(s):
    s = unicodedata.normalize("NFD", s.casefold())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")
def text_only(s):
    s = re.sub(r"(?is)<script\b.*?</script>|<style\b.*?</style>", " ", s)
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", s))).strip()
def article_files():
    return sorted((ROOT/"publicaciones").glob("*/index.html"))
def category_for(html):
    # The article breadcrumb/meta category link is the authoritative existing assignment.
    m = re.search(r'href=["\'](/categorias/[^"\']+/)["\'][^>]*>([^<]+)</a>', html, re.I)
    if not m:
        m = re.search(r'href=["\'](/categorias/[^"\']+/)["\']', html, re.I)
    return (m.group(1), text_only(m.group(2)) if m.lastindex and m.lastindex >= 2 else "") if m else ("","")
def article_title(html):
    m = re.search(r"(?is)<article\b.*?<h1\b[^>]*>(.*?)</h1>", html)
    if not m: m = re.search(r"(?is)<h1\b[^>]*>(.*?)</h1>", html)
    return text_only(m.group(1)) if m else "Investigación"
def article_description(html):
    m = re.search(r'<meta\s+name=["\']description["\']\s+content=["\']([^"\']+)', html, re.I)
    return unescape(m.group(1)).strip() if m else ""
def make_tag_map():
    return [{"name":n,"slug":s,"aliases":a,
             "description":f"Investigaciones y lecturas de La Tienda de Antigüedades relacionadas con {n.lower()}, sus fuentes, contexto histórico y distintas interpretaciones."}
            for n,s,a in VOCAB]
def tag_matches(html):
    body = norm(text_only(re.search(r"(?is)<main\b.*?</main>",html).group(0) if re.search(r"(?is)<main\b.*?</main>",html) else html))
    found=[]
    for name,slug,aliases in VOCAB:
        if any(re.search(r"(?<!\\w)" + re.escape(norm(alias)) + r"(?!\\w)", body) for alias in aliases):
            found.append(slug)
    return found
def page_shell(title, desc, canonical, main, extra_head=""):
    return f'''<!doctype html>
<html lang="es-AR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(desc, quote=True)}">
<meta name="robots" content="index,follow"><link rel="canonical" href="{BASE}{canonical}">
<meta property="og:type" content="website"><meta property="og:site_name" content="La Tienda de Antigüedades">
<meta property="og:title" content="{escape(title, quote=True)}"><meta property="og:description" content="{escape(desc, quote=True)}">
<meta property="og:url" content="{BASE}{canonical}"><meta name="twitter:card" content="summary">
<link rel="stylesheet" href="/assets/css/styles.css">{extra_head}
</head><body><a class="skip-link" href="#contenido">Saltar al contenido</a>
<header class="site-header"><div class="container header-inner"><a class="brand" href="/" aria-label="La Tienda de Antigüedades, inicio"><span class="brand-mark" aria-hidden="true">I·P</span><span>LA TIENDA DE ANTIGÜEDADES</span></a><nav aria-label="Navegación principal"><a href="/">Inicio</a><a href="/etiquetas/">Etiquetas</a><a href="/biblioteca/">Autores y libros</a></nav></div></header>
<!-- TAXONOMY_TICKER_SLOT -->
<main id="contenido" class="container taxonomy-page">{main}</main>
<footer class="site-footer"><div class="container footer-inner"><a class="brand brand-footer" href="/">LA TIENDA DE ANTIGÜEDADES</a><p>Investigación, contexto y preguntas abiertas.</p><small>VERITAS-SENSACION22@@-THOT</small></div></footer>
</body></html>'''
def ticker_html(tags):
    if not tags: return ""
    links = " ".join(f'<a href="/etiquetas/{t["slug"]}/">{escape(t["name"])}</a>' for t in tags)
    return f'<nav class="tag-ticker" aria-label="Explorar etiquetas"><div class="tag-ticker-track">{links} {links}</div></nav>'
def add_statcounter(html):
    if "sc_project=13359488" in html: return html
    block = '''  <!-- Statcounter: IMAGENES Y POSTALES -->
  <script>var sc_project=13359488;var sc_invisible=1;var sc_security="c65a5a39";</script>
  <script src="https://www.statcounter.com/counter/counter.js" async></script>
  <!-- End Statcounter -->'''
    return re.sub(r"</head>", block+"\n</head>", html, count=1, flags=re.I)
def main():
    articles=[]; category_map=defaultdict(list); counts=Counter()
    tag_defs=make_tag_map(); tag_by_slug={t["slug"]:t for t in tag_defs}
    for path in article_files():
        html=path.read_text(encoding="utf-8")
        cat,cat_name=category_for(html)
        if not cat: raise SystemExit(f"Falta categoría reconocible en {path}")
        tags=tag_matches(html)
        # Do not publish an article with zero meaningful tags; flag it for editorial curation.
        if not tags: raise SystemExit(f"Sin etiquetas semánticas: {path}")
        item={"path":path,"slug":path.parent.name,"title":article_title(html),
              "description":article_description(html),"category":cat,"category_name":cat_name,"tags":tags}
        articles.append(item); category_map[cat].append(item); counts.update(tags)
    # Keep all tags that are actually used; order by coverage then editorial vocabulary.
    used=[tag_by_slug[s] for s,n in counts.most_common() if n >= 1]
    (ROOT/"data").mkdir(exist_ok=True)
    (ROOT/"data"/"taxonomy.json").write_text(json.dumps({
        "generated":"content-derived","tags":used,
        "articles":[{"slug":a["slug"],"category":a["category"].strip("/").split("/")[-1],"tags":a["tags"]} for a in articles]
    },ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    ticker=ticker_html(used[:18])
    # Article chips and ticker are idempotent markers, updated on every build.
    for a in articles:
        html=a["path"].read_text(encoding="utf-8")
        chips=' <span class="article-taxonomy-label">Etiquetas:</span> '+" ".join(
            f'<a class="tag-chip" href="/etiquetas/{s}/">{escape(tag_by_slug[s]["name"])}</a>' for s in a["tags"])
        block=f'{MARK_CHIPS}<div class="article-tags" aria-label="Etiquetas de esta investigación">{chips}</div>'
        if MARK_CHIPS in html: html=re.sub(re.escape(MARK_CHIPS)+r".*?</div>",block,html,count=1,flags=re.S)
        elif re.search(r'(<p class="article-meta".*?</p>)',html,re.S):
            html=re.sub(r'(<p class="article-meta".*?</p>)',r'\1\n'+block,html,count=1,flags=re.S)
        # Add ticker directly below site header on article pages.
        if MARK_TICKER not in html:
            html=re.sub(r'(</header>)',r'\1\n'+MARK_TICKER+"\n"+ticker,html,count=1,flags=re.I)
        a["path"].write_text(add_statcounter(html),encoding="utf-8")
    # Category pages retain their bespoke hero and receive a complete generated catalogue.
    for cat,items in category_map.items():
        p=ROOT/cat.strip("/")/"index.html"
        if not p.exists(): raise SystemExit(f"Página de categoría inexistente: {p}")
        html=p.read_text(encoding="utf-8")
        cards="".join(f'<article class="taxonomy-card"><p class="eyebrow">Investigación</p><h3><a href="/publicaciones/{a["slug"]}/">{escape(a["title"])}</a></h3><p>{escape(a["description"])}</p><a href="/publicaciones/{a["slug"]}/">Leer investigación →</a></article>' for a in sorted(items,key=lambda x:x["title"].casefold()))
        block=f'{MARK_CATEGORY}<section class="container taxonomy-category-list" aria-label="Todas las investigaciones de esta categoría"><div class="taxonomy-grid">{cards}</div></section>'
        if MARK_CATEGORY in html: html=re.sub(re.escape(MARK_CATEGORY)+r".*?</section>",block,html,count=1,flags=re.S)
        else:
            # Insert before main closes, preserving the category's original editorial presentation.
            html=re.sub(r"</main>",block+"\n</main>",html,count=1,flags=re.I)
        html=add_statcounter(html)
        p.write_text(html,encoding="utf-8")
    # Static tag archives and discoverable tag index.
    TAG_ROOT.mkdir(exist_ok=True)
    tag_index=[]
    for tag in used:
        members=[a for a in articles if tag["slug"] in a["tags"]]
        cards="".join(f'<article class="taxonomy-card"><h2><a href="/publicaciones/{a["slug"]}/">{escape(a["title"])}</a></h2><p>{escape(a["description"])}</p><p class="taxonomy-meta"><a href="{a["category"]}">{escape(a["category_name"] or "Categoría")}</a></p></article>' for a in members)
        body=f'<p class="eyebrow">Archivo temático</p><h1>{escape(tag["name"])}</h1><p class="hero-lead">{escape(tag["description"])}</p><p>{len(members)} investigaciones vinculadas a esta etiqueta.</p><div class="taxonomy-grid">{cards}</div><p><a href="/etiquetas/">Ver todas las etiquetas</a></p>'
        folder=TAG_ROOT/tag["slug"];folder.mkdir(parents=True,exist_ok=True)
        page=page_shell(f'{tag["name"]}: investigaciones y lecturas | La Tienda de Antigüedades',tag["description"],f'/etiquetas/{tag["slug"]}/',body)
        page = page.replace("<!-- TAXONOMY_TICKER_SLOT -->", ticker)\n        (folder/"index.html").write_text(add_statcounter(page),encoding="utf-8")
        tag_index.append(f'<li><a href="/etiquetas/{tag["slug"]}/">{escape(tag["name"])}</a> <span>({len(members)})</span><p>{escape(tag["description"])}</p></li>')
    index_body='<p class="eyebrow">Índice de navegación</p><h1>Explorar por etiquetas</h1><p class="hero-lead">Un vocabulario temático para recorrer las investigaciones por nombres, culturas, ideas y preguntas compartidas.</p><ul class="taxonomy-tag-index">'+"".join(tag_index)+"</ul>"
    index_page=page_shell("Índice de etiquetas | La Tienda de Antigüedades","Explorá todas las etiquetas temáticas y encontrá investigaciones relacionadas por nombres, culturas, ideas y preguntas.", "/etiquetas/",index_body)
    index_page = index_page.replace("<!-- TAXONOMY_TICKER_SLOT -->", ticker)\n    (TAG_ROOT/"index.html").write_text(add_statcounter(index_page),encoding="utf-8")
    # Global ticker on every existing HTML page. Homepage ticker follows the hero, all others follow header.
    for p in sorted(ROOT.rglob("*.html")):
        if ".git" in p.parts or "reports" in p.parts or p.is_relative_to(TAG_ROOT): continue
        html=p.read_text(encoding="utf-8")
        if MARK_TICKER in html: continue
        if p == ROOT/"index.html":
            html=re.sub(r'(</section>\s*)(?=<main|<section)',r'\1'+MARK_TICKER+"\n"+ticker+"\n",html,count=1,flags=re.I)
            if MARK_TICKER not in html: html=re.sub(r'(</header>)',r'\1\n',html,count=1,flags=re.I)
        else:
            html=re.sub(r'(</header>)',r'\1\n'+MARK_TICKER+"\n"+ticker,html,count=1,flags=re.I)
        p.write_text(add_statcounter(html),encoding="utf-8")
    print(f"Taxonomía generada: {len(articles)} publicaciones, {len(category_map)} categorías, {len(used)} etiquetas.")
if __name__=="__main__": main()

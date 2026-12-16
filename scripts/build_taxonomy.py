#!/usr/bin/env python3
"""Genera archivos estáticos de etiquetas, catálogos de categoría y navegación."""
from collections import Counter, defaultdict
from html import escape, unescape
from pathlib import Path
from datetime import date
import json, re, unicodedata

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://imagenesypostales.com"
TAG_ROOT = ROOT / "etiquetas"
TICKER = "<!-- TAXONOMY_TICKER -->"
CHIPS = "<!-- TAXONOMY_CHIPS -->"
CATALOG = "<!-- GENERATED_CATEGORY_CATALOG -->"

VOCAB = [
("Anunnaki","anunnaki",["Anunnaki","Anunna"]),
("Enki","enki",["Enki"]),("Enlil","enlil",["Enlil"]),
("Credo Mutwa","credo-mutwa",["Credo Mutwa"]),
("Pueblos zulúes","pueblos-zulues",["zulú","zulúes","zulu","zulus"]),
("Sumeria","sumeria",["Sumeria","sumerio","sumerios"]),
("Mesopotamia","mesopotamia",["Mesopotamia","acadio","acadios","cuneiforme"]),
("Mitología egipcia","mitologia-egipcia",["mitología egipcia","dioses egipcios","Osiris","Thot","Maat","Ma'at"]),
("Mitología griega","mitologia-griega",["mitología griega","Hesíodo","Teogonía","Gea","Gaia"]),
("Mitología hitita","mitologia-hitita",["hitita","Kumarbi","Teššub"]),
("Inanna","inanna",["Inanna","Ereshkigal","Dumuzi"]),
("Marduk y Tiamat","marduk-tiamat",["Marduk","Tiamat","Enūma Eliš","Enuma Elish"]),
("Diluvio mesopotámico","diluvio-mesopotamico",["Atrahasis","Ziusudra","Utnapishtim","diluvio"]),
("Civilizaciones antiguas","civilizaciones-antiguas",["civilizaciones antiguas","antiguas civilizaciones","Göbekli Tepe","Gobekli Tepe","Sacsayhuamán","Sacsayhuaman","Palenque","Pakal","ciudades antiguas"]),
("Luna","luna",["la Luna","lunar","fases lunares","Apollo"]),
("Simulación y Matrix","simulacion-matrix",["simulación","simulacion","Matrix","universo holográfico","holografía"]),
("Conciencia","conciencia",["conciencia humana","estado de conciencia","estados de conciencia","conciencia colectiva","consciencia"]),
("Pensamiento crítico","pensamiento-critico",["pensamiento crítico","pensamiento critico","sesgo cognitivo","evaluación de fuentes","contrastar fuentes"]),
("Chakras","chakras",["chakras","chakra"]),
("Astrología","astrologia",["astrología","astrologia","zodiaco","horóscopo"]),
("Geometría sagrada","geometria-sagrada",["geometría sagrada","geometria sagrada","flor de la vida","proporción áurea"]),
("Conspiraciones","conspiraciones",["teoría de la conspiración","teorías de conspiración","falsa bandera","Operación Northwoods"]),
("Extraterrestres","extraterrestres",["inteligencia extraterrestre","vida extraterrestre","civilización extraterrestre","SETI","Chitauri"]),
("Dimensiones","dimensiones",["dimensiones extra","dimensión superior","dimensiones superiores","otras dimensiones","realidad multidimensional"]),
("Hermetismo","hermetismo",["hermetismo","Corpus Hermeticum","Hermes Trismegisto"]),
("Espiritualidad","espiritualidad",["espiritualidad","karma","reencarnación","meditación"]),
("Filosofía","filosofia",["libre albedrío","determinismo","Platón","alegoría de la caverna","teoría del conocimiento"]),
("Psicología y percepción","psicologia-percepcion",["sesgo cognitivo","disonancia cognitiva","ceguera por falta de atención","percepción selectiva","memoria de trabajo","procesamiento perceptivo"]),
("Dinero y economía","dinero-economia",["dinero","economía","economia","moneda","monedas","billete","billetes"]),
("Deuda y crédito","deuda-credito",["deuda","deudas","crédito","credito","acreedor","deudor","obligación de pago"]),
("Psicología social","psicologia-social",["psicología social","psicologia social","comportamiento social","conducta prosocial"]),
("Relaciones humanas","relaciones-humanas",["relaciones humanas","vínculos","vinculos","generosidad","compartir"]),
("Liquidez y circulación","liquidez-circulacion",["liquidez","circulación del dinero","circulacion del dinero","cadena de pagos","medio de pago"]),
("Pirámides de Bosnia","piramides-bosnia",["Pirámides de Bosnia","pirámides bosnias","Visoko","Visočica","Bosnian Pyramid"]),\n("Túneles de Ravne","tuneles-ravne",["túneles de Ravne","Ravne","Ravne 3","Ravne 4","Ravne 5","Ravne 6"]),\n("Espiral de Fibonacci","espiral-fibonacci",["espiral de Fibonacci","espiral Fibonacci","secuencia de Fibonacci","phi","1.618"]),\n("Göbekli Tepe","gobekli-tepe",["Göbekli Tepe","Gobekli Tepe"]),
("Pakal y Palenque","pakal-palenque",["Pakal","Palenque","K’inich Janaab’"]),
("Sacsayhuamán","sacsayhuaman",["Sacsayhuamán","Sacsayhuaman"]),
]
CATEGORY_TAGS = {
"africa-ancestral-pueblos-originarios":("África ancestral","africa-ancestral",["zulú","zulúes","Credo Mutwa","África"]),
"astrologia-alquimia-cosmos":("Astrología","astrologia",["astrología","alquimia","cosmos"]),
"chakras-energia-cuerpo-sutil":("Chakras","chakras",["chakras","energía","cuerpo sutil"]),
"civilizaciones-antiguas-origenes":("Civilizaciones antiguas","civilizaciones-antiguas",["civilizaciones antiguas","Sumeria","Egipto","Palenque"]),
"conciencia-despertar":("Conciencia","conciencia",["conciencia","consciencia","despertar"]),
"conocimiento-oculto-esoterismo":("Conocimiento oculto","conocimiento-oculto",["esoterismo","hermetismo","conocimiento oculto"]),
"conspiraciones-falsa-bandera":("Conspiraciones","conspiraciones",["conspiraciones","falsa bandera","operaciones"]),
"dimensiones-universo":("Dimensiones","dimensiones",["dimensiones","universo","espacio-tiempo"]),
"dioses-mitologias-seres-antiguos":("Dioses y mitologías","dioses-mitologias",["dioses","mitología","Anunnaki","Enki","Enlil"]),
"espiritualidad-evolucion-interior":("Espiritualidad","espiritualidad",["espiritualidad","meditación","evolución interior"]),
"filosofia-existencia":("Filosofía y existencia","filosofia-existencia",["filosofía","Platón","existencia"]),
"geometria-sagrada-simbolos":("Geometría sagrada","geometria-sagrada",["geometría sagrada","símbolos","proporción"]),
"matrix-realidad-simulacion":("Simulación y Matrix","simulacion-matrix",["Matrix","simulación","realidad"]),
"mente-pensamiento-percepcion":("Psicología y percepción","psicologia-percepcion",["mente","pensamiento","percepción"]),
"poder-elites-sociedades-secretas":("Poder y sociedades secretas","poder-sociedades",["poder","élites","sociedades secretas"]),
"universo-extraterrestres-enigmas":("Extraterrestres","extraterrestres",["extraterrestres","enigmas","universo"]),
}
def norm(value):
    value = unicodedata.normalize("NFD", value.casefold())
    return "".join(c for c in value if unicodedata.category(c) != "Mn")
def plain(value):
    value = re.sub(r"(?is)<script\b.*?</script>|<style\b.*?</style>", " ", value)
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", value))).strip()
def article_files():
    return sorted((ROOT/"publicaciones").glob("*/index.html"))
def category_for(html):
    match = re.search(r"""href=["'](/categorias/[^"']+/)["'][^>]*>(.*?)</a>""", html, re.I|re.S)
    if not match:
        match = re.search(r"""href=["'](/categorias/[^"']+/)["']""", html, re.I)
    return (match.group(1), plain(match.group(2)) if match.lastindex and match.lastindex >= 2 else "") if match else ("","")
def article_title(html):
    match = re.search(r"(?is)<article\b.*?<h1\b[^>]*>(.*?)</h1>",html) or re.search(r"(?is)<h1\b[^>]*>(.*?)</h1>",html)
    return plain(match.group(1)) if match else "Investigación"
def description(html):
    match = re.search(r"""<meta\s+name=["']description["']\s+content=["']([^"']*)""",html,re.I)
    return unescape(match.group(1)).strip() if match else "Investigación de La Tienda de Antigüedades."
def vocabulary():
    result=[]
    seen=set()
    for name,slug,aliases in VOCAB:
        if slug not in seen:
            result.append({"name":name,"slug":slug,"aliases":aliases,"description":f"Investigaciones de La Tienda de Antigüedades sobre {name.lower()}, sus fuentes, contexto y distintas interpretaciones."})
            seen.add(slug)
    for name,slug,aliases in CATEGORY_TAGS.values():
        if slug not in seen:
            result.append({"name":name,"slug":slug,"aliases":[],"description":f"Archivo temático sobre {name.lower()}: investigaciones, fuentes, contexto y preguntas abiertas."})
            seen.add(slug)
    return result
def matches(html, tag):
    article = re.search(r"(?is)<article\b.*?</article>", html)
    source = article.group(0) if article else html
    source = re.sub(r"(?is)<!-- TAXONOMY_CHIPS -->.*?</div>", " ", source)
    source = re.sub(r"(?is)<section[^>]*related-reading[^>]*>.*?</section>", " ", source)
    source = re.sub(r"(?is)<ol[^>]*source-list[^>]*>.*?</ol>", " ", source)
    source = re.sub(r"(?is)<nav\b.*?</nav>", " ", source)
    body = norm(plain(source))
    return any(re.search(r"(?<!\w)"+re.escape(norm(alias))+r"(?!\w)", body) for alias in tag["aliases"])
def ticker_html(tags):
    links=" ".join(f'<a href="/etiquetas/{t["slug"]}/">{escape(t["name"])}</a>' for t in tags)
    return f'<nav class="tag-ticker" aria-label="Explorar etiquetas"><div class="tag-ticker-track">{links} {links}</div></nav>' if links else ""
def add_ticker(html,ticker,homepage=False):
    if TICKER in html:
        return re.sub(re.escape(TICKER)+r".*?(?=<main\b|<section\b)",TICKER+ticker,html,count=1,flags=re.S)
    if homepage:
        cover=html.find('class="human-cover"')
        if cover >= 0:
            end=html.find("</section>",cover)
            if end >= 0:
                end += len("</section>")
                return html[:end]+"\n"+TICKER+ticker+html[end:]
    header_end=html.lower().find("</header>")
    if header_end >= 0:
        header_end += len("</header>")
        return html[:header_end]+"\n"+TICKER+ticker+html[header_end:]
    return html
def add_chips(html,slugs,tag_by_slug):
    chips=' <span class="article-taxonomy-label">Etiquetas:</span> '+" ".join(
        f'<a class="tag-chip" href="/etiquetas/{s}/">{escape(tag_by_slug[s]["name"])}</a>' for s in slugs)
    block=f'{CHIPS}<div class="article-tags" aria-label="Etiquetas de esta investigación">{chips}</div>'
    # Una sola zona de etiquetas por artículo, incluso si el HTML ya fue generado antes.
    html = re.sub(r'<!-- TAXONOMY_CHIPS -->\s*<div\b[^>]*class="[^"]*article-tags[^"]*"[^>]*>.*?</div>', "", html, flags=re.S)
    html = re.sub(r'<div\b[^>]*class="[^"]*article-tags[^"]*"[^>]*>.*?</div>', "", html, flags=re.S)
    meta=re.search(r"""(?is)<p\b[^>]*class=["'][^"']*article-meta[^"']*["'][^>]*>.*?</p>""",html)
    if meta:
        return html[:meta.end()]+"\n"+block+html[meta.end():]
    article_end=html.lower().rfind("</article>")
    return html[:article_end]+"\n"+block+"\n"+html[article_end:] if article_end>=0 else html
SHARE_MARKER = "<!-- ARTICLE_SHARE_BUTTONS -->"
SHARE_SCRIPT_MARKER = "<!-- ARTICLE_SHARE_SCRIPT -->"
SHARE_SCRIPT = """<!-- ARTICLE_SHARE_SCRIPT -->
<script>
document.addEventListener("click", async function(event) {
  const button = event.target.closest("[data-share-action]");
  if (!button) return;
  const canonical = document.querySelector('link[rel="canonical"]');
  const url = canonical ? canonical.href : window.location.href;
  const title = document.querySelector("h1")?.textContent?.trim() || document.title;
  const description = document.querySelector('meta[name="description"]')?.content?.trim() || "";
  const shareText = [title, description].filter(Boolean).join("\\n\\n");
  const action = button.dataset.shareAction;
  const copyUrl = async () => {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(url);
    } else {
      const field = document.createElement("textarea");
      field.value = url;
      field.style.position = "fixed";
      field.style.opacity = "0";
      document.body.appendChild(field);
      field.select();
      const copied = document.execCommand("copy");
      field.remove();
      if (!copied) throw new Error("No se pudo copiar");
    }
  };
  try {
    if (action === "whatsapp") {
      window.open("https://api.whatsapp.com/send?text=" + encodeURIComponent(shareText + "\\n\\n" + url), "_blank", "noopener,noreferrer");
    } else if (action === "facebook") {
      window.open("https://www.facebook.com/sharer/sharer.php?u=" + encodeURIComponent(url) + "&quote=" + encodeURIComponent(shareText), "_blank", "noopener,noreferrer");
    } else if (action === "instagram") {
      if (navigator.share) {
        await navigator.share({title: title, text: shareText, url: url});
      } else {
        await copyUrl();
        window.open("https://www.instagram.com/", "_blank", "noopener,noreferrer");
        button.textContent = "URL copiada";
      }
    } else if (action === "copy") {
      await copyUrl();
      button.textContent = "¡URL copiada!";
      window.setTimeout(() => { button.textContent = "Copiar URL"; }, 2200);
    }
  } catch (error) {
    if (error.name !== "AbortError") {
      button.textContent = "No se pudo compartir";
      window.setTimeout(() => { button.textContent = button.dataset.originalLabel; }, 2200);
    }
  }
});
document.querySelectorAll("[data-share-action]").forEach(button => {
  button.dataset.originalLabel = button.textContent.trim();
});
</script>"""
def add_share_buttons(html):
    # Limpia cualquier versión anterior, marcada o no, antes de crear los dos controles.
    html = re.sub(r'<!-- ARTICLE_SHARE_[^>]*-->\s*', "", html)
    html = re.sub(r'<section\b[^>]*class="[^"]*article-share[^"]*"[^>]*>.*?</section>', "", html, flags=re.S)

    def share_block(position, heading, note):
        marker = f"<!-- ARTICLE_SHARE_{position} -->"
        return marker + f'''<section class="article-share article-share-{position.lower()}" aria-label="Compartir esta investigación">
  <div class="article-share-copy">
    <p class="article-share-kicker">{note}</p>
    <p class="article-share-title">{heading}</p>
  </div>
  <div class="article-share-actions">
    <button type="button" class="share-button share-whatsapp" data-share-action="whatsapp"><span aria-hidden="true">◉</span> WhatsApp</button>
    <button type="button" class="share-button share-instagram" data-share-action="instagram"><span aria-hidden="true">◎</span> Instagram</button>
    <button type="button" class="share-button share-facebook" data-share-action="facebook"><span aria-hidden="true">f</span> Facebook</button>
    <button type="button" class="share-button share-copy" data-share-action="copy"><span aria-hidden="true">↗</span> Copiar enlace</button>
  </div>
</section>'''

    article_start = html.lower().find("<article")
    article_end = html.lower().rfind("</article>")
    if article_start >= 0 and article_end > article_start:
        top = share_block("TOP", "Compartí esta investigación", "UNA IDEA INTERESANTE MERECE CIRCULAR")
        # La primera barra queda junto a la presentación, antes de comenzar la lectura.
        chips = re.search(r"(?is)<div\b[^>]*class=[\"'][^\"']*article-tags[^\"']*[\"'][^>]*>.*?</div>", html[article_start:article_end])
        if chips:
            pos = article_start + chips.end()
        else:
            meta = re.search(r"(?is)<p\b[^>]*class=[\"'][^\"']*article-meta[^\"']*[\"'][^>]*>.*?</p>", html[article_start:article_end])
            pos = article_start + meta.end() if meta else article_start + len("<article>")
        html = html[:pos] + "\n" + top + html[pos:]

        # La segunda barra aparece aproximadamente a mitad del recorrido, antes de una sección central.
        article_end = html.lower().rfind("</article>")
        headings = list(re.finditer(r"(?i)<h2\b", html[article_start:article_end]))
        if headings:
            middle_heading = headings[len(headings)//2]
            pos = article_start + middle_heading.start()
        else:
            paragraphs = list(re.finditer(r"(?i)<p\b", html[article_start:article_end]))
            pos = article_start + paragraphs[len(paragraphs)//2].start() if paragraphs else article_end
        middle = share_block("MIDDLE", "¿A quién le puede interesar esta lectura?", "SI TE DEJÓ PENSANDO, COMPARTILA")
        html = html[:pos] + middle + "\n" + html[pos:]

    if SHARE_SCRIPT_MARKER not in html:
        pos = html.lower().rfind("</body>")
        if pos >= 0:
            html = html[:pos] + SHARE_SCRIPT + "\n" + html[pos:]
    return html

def page_shell(title,desc,canonical,main,extra=""):
    return f'''<!doctype html>
<html lang="es-AR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(desc,quote=True)}">
<meta name="robots" content="index,follow"><link rel="canonical" href="{BASE}{canonical}">
<meta property="og:type" content="website"><meta property="og:site_name" content="La Tienda de Antigüedades">
<meta property="og:title" content="{escape(title,quote=True)}"><meta property="og:description" content="{escape(desc,quote=True)}">
<meta property="og:url" content="{BASE}{canonical}"><meta name="twitter:card" content="summary">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"CollectionPage","name":{json.dumps(title,ensure_ascii=False)},"description":{json.dumps(desc,ensure_ascii=False)},"url":{json.dumps(BASE+canonical)},"isPartOf":{{"@type":"WebSite","name":"La Tienda de Antigüedades","url":"{BASE}/"}}}}</script>
<link rel="stylesheet" href="/assets/css/styles.css">{extra}
</head><body><a class="skip-link" href="#contenido">Saltar al contenido</a>
<header class="site-header"><div class="container header-inner"><a class="brand" href="/" aria-label="La Tienda de Antigüedades, inicio"><span class="brand-mark" aria-hidden="true">I·P</span><span>LA TIENDA DE ANTIGÜEDADES</span></a><nav aria-label="Navegación principal"><a href="/">Inicio</a><a href="/#categorias">Categorías</a><a href="/etiquetas/">Etiquetas</a><a href="/biblioteca/">Autores y libros</a></nav></div></header>
<!-- TAXONOMY_TICKER_SLOT -->
<main id="contenido" class="container taxonomy-page">{main}</main>
<footer class="site-footer"><div class="container footer-inner"><a class="brand brand-footer" href="/">LA TIENDA DE ANTIGÜEDADES</a><p>Investigación, contexto y preguntas abiertas.</p><small>VERITAS-SENSACION22@@-THOT</small></div></footer>
</body></html>'''
def main():
    tag_defs=vocabulary()
    tag_by_slug={t["slug"]:t for t in tag_defs}
    articles=[]; category_map=defaultdict(list); used_counts=Counter()
    for path in article_files():
        html=path.read_text(encoding="utf-8")
        category,cat_name=category_for(html)
        if not category:
            raise SystemExit(f"Falta categoría reconocible en {path.relative_to(ROOT)}")
        slugs=[t["slug"] for t in tag_defs if matches(html,t)]
        if not slugs:
            cat_slug=category.strip("/").split("/")[-1]
            fallback=CATEGORY_TAGS.get(cat_slug)
            if fallback:
                slugs=[fallback[1]]
        if not slugs:
            raise SystemExit(f"Sin etiquetas semánticas ni etiqueta de categoría: {path.relative_to(ROOT)}")
        item={"path":path,"slug":path.parent.name,"title":article_title(html),"description":description(html),"category":category,"category_name":cat_name,"tags":slugs}
        articles.append(item);category_map[category].append(item);used_counts.update(slugs)
    used=[tag_by_slug[s] for s,n in used_counts.most_common() if n>0]
    (ROOT/"data").mkdir(exist_ok=True)
    (ROOT/"data"/"taxonomy.json").write_text(json.dumps({
        "generated":date.today().isoformat(),"tags":used,
        "articles":[{"slug":a["slug"],"category":a["category"].strip("/").split("/")[-1],"tags":a["tags"]} for a in articles]
    },ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    ticker=ticker_html(used[:20])
    for item in articles:
        html=item["path"].read_text(encoding="utf-8")
        html=add_chips(html,item["tags"],tag_by_slug)
        html=add_share_buttons(html)
        html=add_ticker(html,ticker)
        item["path"].write_text(html,encoding="utf-8")
    for category,items in category_map.items():
        page=ROOT/category.strip("/")/"index.html"
        if not page.exists():
            raise SystemExit(f"Página de categoría inexistente: {page.relative_to(ROOT)}")
        html=page.read_text(encoding="utf-8")
        cards="".join(
            f'<article class="taxonomy-card"><p class="eyebrow">Investigación</p><h3><a href="/publicaciones/{a["slug"]}/">{escape(a["title"])}</a></h3><p>{escape(a["description"])}</p><p class="taxonomy-meta">Etiquetas: '+", ".join(f'<a href="/etiquetas/{s}/">{escape(tag_by_slug[s]["name"])}</a>' for s in a["tags"])+f'</p><a href="/publicaciones/{a["slug"]}/">Leer investigación <span aria-hidden="true">→</span></a></article>'
            for a in sorted(items,key=lambda x:x["title"].casefold()))
        catalog=f'{CATALOG}<section class="taxonomy-category-list container" aria-labelledby="all-category-posts"><div class="section-heading"><p class="eyebrow">Archivo completo · {len(items)} publicaciones</p><h2 id="all-category-posts">Todas las investigaciones de esta vitrina</h2><p>El catálogo se actualiza automáticamente cuando se publica una nueva investigación.</p></div><div class="taxonomy-grid">{cards}</div></section>'
        if CATALOG in html:
            html=re.sub(re.escape(CATALOG)+r".*?</section>",catalog,html,count=1,flags=re.S)
        else:
            start=html.find('<div class="category-publications">')
            next_section=html.find('<section class="intro-section',start+1) if start>=0 else -1
            if start>=0 and next_section>=0:
                close=html.rfind("</div>",start,next_section)
                if close>=0: html=html[:close]+catalog+"\n"+html[close:]
                else: html=html.replace("</main>",catalog+"</main>",1)
            else: html=html.replace("</main>",catalog+"</main>",1)
        html=add_ticker(html,ticker)
        page.write_text(html,encoding="utf-8")
    TAG_ROOT.mkdir(exist_ok=True)
    index_items=[]
    for tag in used:
        members=[a for a in articles if tag["slug"] in a["tags"]]
        cards="".join(f'<article class="taxonomy-card"><h2><a href="/publicaciones/{a["slug"]}/">{escape(a["title"])}</a></h2><p>{escape(a["description"])}</p><p class="taxonomy-meta"><a href="{a["category"]}">{escape(a["category_name"] or "Categoría")}</a></p></article>' for a in members)
        body=f'<p class="eyebrow">Archivo temático · {len(members)} investigaciones</p><h1>{escape(tag["name"])}</h1><p class="hero-lead">{escape(tag["description"])}</p><div class="taxonomy-grid">{cards}</div><p><a href="/etiquetas/">Explorar todas las etiquetas</a></p>'
        folder=TAG_ROOT/tag["slug"];folder.mkdir(parents=True,exist_ok=True)
        page=page_shell(f'{tag["name"]} | La Tienda de Antigüedades',tag["description"],f'/etiquetas/{tag["slug"]}/',body)
        page=page.replace("<!-- TAXONOMY_TICKER_SLOT -->",ticker)
        (folder/"index.html").write_text(page,encoding="utf-8")
        index_items.append(f'<li><a href="/etiquetas/{tag["slug"]}/">{escape(tag["name"])}</a> <span>({len(members)})</span><p>{escape(tag["description"])}</p></li>')
    index_body='<p class="eyebrow">Índice de navegación</p><h1>Explorar por etiquetas</h1><p class="hero-lead">Un vocabulario temático para recorrer las investigaciones por nombres, culturas, ideas y preguntas compartidas.</p><ul class="taxonomy-tag-index">'+"".join(index_items)+"</ul>"
    index_page=page_shell("Etiquetas e índices temáticos | La Tienda de Antigüedades","Explorá todas las etiquetas y archivos temáticos de las investigaciones de La Tienda de Antigüedades.","/etiquetas/",index_body).replace("<!-- TAXONOMY_TICKER_SLOT -->",ticker)
    (TAG_ROOT/"index.html").write_text(index_page,encoding="utf-8")
    for page in sorted(ROOT.rglob("*.html")):
        if ".git" in page.parts or "reports" in page.parts or page.is_relative_to(TAG_ROOT): continue
        html=page.read_text(encoding="utf-8")
        if TICKER not in html:
            html=add_ticker(html,ticker,page==ROOT/"index.html")
            page.write_text(html,encoding="utf-8")
    print(f"Taxonomía generada: {len(articles)} publicaciones, {len(category_map)} categorías, {len(used)} etiquetas.")
if __name__=="__main__": main()

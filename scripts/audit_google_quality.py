#!/usr/bin/env python3
"""Auditor liviano de señales técnicas/editoriales para el sitio estático IMYP.

No asigna puntuaciones de Google ni impone un mínimo de palabras. Genera
señales para revisión humana: metadatos, estructura, imágenes y enlaces.
"""
from collections import Counter
from html import unescape
from pathlib import Path
from urllib.parse import urlsplit, unquote
import re

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://imagenesypostales.com"
REPORT = ROOT / "reports" / "google-search-quality-audit.md"

def text_only(value):
    value = re.sub(r"(?is)<script\b.*?</script>|<style\b.*?</style>", " ", value)
    value = re.sub(r"(?s)<[^>]+>", " ", value)
    return re.sub(r"\s+", " ", unescape(value)).strip()

def meta_content(html, name):
    patterns = (
        rf'<meta\s+name=["\']{re.escape(name)}["\']\s+content=["\']([^"\']*)["\']',
        rf'<meta\s+content=["\']([^"\']*)["\']\s+name=["\']{re.escape(name)}["\']',
    )
    for pattern in patterns:
        match = re.search(pattern, html, re.I)
        if match:
            return unescape(match.group(1)).strip()
    return ""

def canonical(html):
    match = re.search(r'<link\s+rel=["\']canonical["\']\s+href=["\']([^"\']+)', html, re.I)
    if not match:
        match = re.search(r'<link\s+href=["\']([^"\']+)["\']\s+rel=["\']canonical["\']', html, re.I)
    return unescape(match.group(1)).strip() if match else ""

def internal_target(href):
    parsed = urlsplit(href)
    if parsed.scheme or parsed.netloc:
        if parsed.netloc and parsed.netloc.lower() not in {"imagenesypostales.com", "www.imagenesypostales.com"}:
            return None
        path = unquote(parsed.path)
    else:
        path = unquote(parsed.path)
    if not path or path == "/":
        return ROOT / "index.html"
    if not path.startswith("/"):
        return None
    relative = path.lstrip("/")
    if relative.endswith("/"):
        return ROOT / relative / "index.html"
    candidate = ROOT / relative
    return candidate if candidate.suffix else candidate / "index.html"

def inspect(path):
    html = path.read_text(encoding="utf-8")
    found = re.search(r"(?is)<main\b[^>]*>(.*?)</main>", html)
    main = found.group(1) if found else ""
    t = re.search(r"(?is)<title[^>]*>(.*?)</title>", html)
    title = text_only(t.group(1)) if t else ""
    description = meta_content(html, "description")
    canon = canonical(html)
    h1s = [text_only(x) for x in re.findall(r"(?is)<h1\b[^>]*>(.*?)</h1>", main)]
    images = re.findall(r"(?is)<img\b[^>]*>", main)
    missing_alt = [img for img in images if not re.search(r"\balt\s*=", img, re.I)]
    hrefs = re.findall(r'''(?is)<a\b[^>]*href\s*=\s*["']([^"']+)["']''', main)
    broken = []
    for href in hrefs:
        if href.startswith(("mailto:", "tel:", "javascript:", "#")):
            continue
        target = internal_target(href)
        if target is not None and not target.exists():
            broken.append(href)
    words = len(text_only(main).split())
    is_post = "publicaciones/" in path.as_posix()
    article_schema = bool(re.search(r'"@type"\s*:\s*"(Article|BlogPosting)"', html))
    sources = bool(re.search(r"(?is)<h[23][^>]*>[^<]*(fuentes|referencias|bibliografía)", main))
    issues = []
    if not title: issues.append(("CRÍTICO", "Falta <title>."))
    if not description: issues.append(("CRÍTICO", "Falta meta description."))
    if not canon or not canon.startswith(BASE + "/"): issues.append(("CRÍTICO", "Canonical ausente o fuera del dominio."))
    if len(h1s) != 1: issues.append(("CRÍTICO", f"Se esperaba un H1 principal; encontrados: {len(h1s)}."))
    if missing_alt: issues.append(("REVISAR", f"{len(missing_alt)} imagen(es) sin atributo alt."))
    if broken: issues.append(("REVISAR", f"Enlaces internos no resueltos: {', '.join(broken[:5])}."))
    if is_post and not article_schema: issues.append(("REVISAR", "Publicación sin datos estructurados Article/BlogPosting."))
    if is_post and not sources: issues.append(("REVISAR", "No se detectó una sección de fuentes/referencias; comprobar manualmente."))
    if title and len(title) > 70: issues.append(("REVISAR", "Título largo para revisar su presentación; no es un límite de Google."))
    if description and len(description) > 180: issues.append(("REVISAR", "Descripción larga para revisar su presentación; no es un límite de Google."))
    return {"path": path.relative_to(ROOT).as_posix(), "title": title, "description": description, "canonical": canon,
            "words": words, "images": len(images), "internal_links": len(hrefs), "issues": issues}

def main():
    pages = sorted(p for p in ROOT.rglob("*.html") if ".git" not in p.parts and "reports" not in p.parts)
    results = [inspect(p) for p in pages]
    titles = Counter(r["title"].casefold() for r in results if r["title"])
    descriptions = Counter(r["description"].casefold() for r in results if r["description"])
    canonicals = Counter(r["canonical"] for r in results if r["canonical"])
    duplicate_titles = [t for t, n in titles.items() if n > 1]
    duplicate_descriptions = [d for d, n in descriptions.items() if n > 1]
    duplicate_canonicals = [u for u, n in canonicals.items() if n > 1]
    lines = ["# Auditoría de calidad de búsqueda · Imágenes y Postales", "",
             f"- Páginas HTML revisadas: {len(results)}",
             f"- Páginas con incidencias: {sum(bool(r['issues']) for r in results)}",
             "- El recuento de palabras es informativo: no existe un mínimo universal de Google.", ""]
    if duplicate_titles:
        lines += ["## Títulos duplicados", *[f"- {t}" for t in duplicate_titles], ""]
    if duplicate_descriptions:
        lines += ["## Meta descriptions duplicadas", *[f"- {d}" for d in duplicate_descriptions], ""]
    if duplicate_canonicals:
        lines += ["## Canonicals duplicados", *[f"- {u}" for u in duplicate_canonicals], ""]
    lines += ["## Detalle por página", ""]
    for r in results:
        lines += [f"### {r['path']}",
                  f"- Palabras en contenido principal: {r['words']} · Imágenes: {r['images']} · Enlaces internos: {r['internal_links']}",
                  f"- Title: {r['title'] or 'FALTA'}",
                  f"- Meta description: {r['description'] or 'FALTA'}"]
        lines += [f"- **{level}:** {message}" for level, message in r["issues"]]
        if not r["issues"]:
            lines.append("- Sin alertas automáticas.")
        lines.append("")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Auditoría terminada: {len(results)} páginas. Informe: {REPORT.relative_to(ROOT)}")
    print(f"Alertas: {sum(len(r['issues']) for r in results)}. Revisar el informe; no es una puntuación de Google.")

if __name__ == "__main__":
    main()

# Aplicación de las Google Search Quality Rater Guidelines

**Referencia:** Search Quality Rater Guidelines, documento fechado el 10 de diciembre de 2026 y compartido para este proyecto.

## Cómo interpretar estas pautas
Las directrices de evaluadores ayudan a entender qué características hacen útil, confiable y satisfactorio un resultado. No son una lista de factores de ranking ni una garantía de posiciones. La estrategia del sitio combina estas pautas con las políticas oficiales de Google Search y la observación de Search Console.

## Estándar editorial obligatorio
1. Cada página tiene un propósito claro para el lector.
2. El contenido principal debe resolver la pregunta con esfuerzo, precisión, contexto y originalidad.
3. No se publican páginas creadas solo para capturar keywords ni variaciones superficiales de otras URLs.
4. La IA puede asistir, pero toda publicación requiere investigación, verificación, edición y responsabilidad editorial.
5. Se identifican fuentes y se separan hechos documentados, tesis de autores, hipótesis y reflexión editorial.
6. Los títulos describen con precisión lo que el contenido realmente demuestra.
7. Las citas son exactas, breves y atribuibles. No se inventan autorías, páginas ni referencias.
8. Se evitan afirmaciones científicas, históricas o de salud sin respaldo adecuado.
9. La navegación, los anuncios y los elementos secundarios no deben obstaculizar el contenido principal.
10. El sitio explica quién responde editorialmente por el contenido y cómo solicitar correcciones.

## SEO técnico y experiencia
- HTML principal rastreable sin depender de JavaScript.
- Un H1 claro por página, título y descripción únicos, canonical correcto.
- Enlaces internos descriptivos y contextuales.
- Texto alternativo útil para imágenes informativas; alt vacío solo para imágenes decorativas.
- Sitemap con URLs canónicas indexables y lastmod fiel a cambios reales.
- Mobile-first, accesibilidad, estabilidad visual y rendimiento.
- Datos estructurados válidos y coherentes con el contenido visible.

## Cómo priorizamos contenido
Trends, Search Console y otras fuentes de demanda sirven para descubrir necesidades. Antes de crear una URL, revisar intención de búsqueda, contenido existente, diferencia real que aportará la nueva página, fuentes disponibles, encaje temático y posibilidad de enlazado contextual.

No se establece un mínimo fijo de palabras. La extensión depende de la intención y de lo necesario para responderla bien.

## Control de calidad
Ejecutar:

```bash
python scripts/audit_google_quality.py
python scripts/sync_site_seo.py
```

El auditor informa problemas técnicos y señales para revisión. No puede determinar por sí solo la veracidad, originalidad sustantiva ni calidad humana de un texto. Toda publicación necesita revisión editorial.

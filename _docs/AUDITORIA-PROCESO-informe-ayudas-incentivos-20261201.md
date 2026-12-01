# Auditoría de proceso — Informe "La Patagonia también respira"

**Fecha:** 01/12/2026
**Firma:** J. Martineau
**Nota:** `20261201-propio-ayudas-incentivos-patagonia` (ES/EN/PT/ZH)
**Commits:** `9763a30` (informe) · `1f66a96` (fix selector de idiomas)
**Propósito de este documento:** dejar registro completo del proceso para que una sesión de Claude haga auditoría posterior y evalúe qué salió bien y qué se puede mejorar.

---

## 1. Objetivo

Publicar un informe propio de Marto (sección INFORMES) titulado **"La Patagonia también respira: ayudas e incentivos productivos vigentes en la región"**: un listado de 27 programas (13 Argentina + 14 Chile, Aysén/Magallanes) con links oficiales, en 4 idiomas, con rotación correcta y respetando las reglas del sitio.

## 2. Entradas provistas por Marto

- **Texto crudo** de la nota (27 ítems numerados, con cifras, fechas y links, en Markdown con `**` sueltos).
- **3 imágenes** (JPG de banco de imágenes), descritas por Marto porque la sesión **no tenía visión** (modelo sin soporte de imágenes):
  - `images-2.jpg` → empresario contento → **portada**
  - `images.jpg` → estudiante sonriente → cuerpo (sección Becas)
  - `images-3.jpg` → grupo de trabajadores → cuerpo (sección Empleo)
- **Firma:** J. Martineau. **OK** a las correcciones propuestas.
- **Pedido editorial posterior:** revisar todas las convocatorias 2026 ya vencidas y apuntar a 2027.

## 3. Pipeline ejecutado (paso a paso)

1. **Imágenes:** `magick` → webp. Portada `fotos/ayudas-incentivos-empresario.webp` (1200×639, desde 738×393), cuerpo `...-becas-estudiante.webp` (1000×688) y `...-trabajadores.webp` (1000×650). *Nota: upscaled desde originales chicos (539–738px).*
2. **`_scripts/publicar_ayudas_incentivos.py`** (nuevo): contiene ES/EN/PT/ZH íntegros + la entrada `propios.json`. Al correrlo:
   - Inserta el nuevo informe en `propios.json[0]`.
   - Mueve el más antiguo (`20260824-propio-santa-cruz-construccion`) a `propios_historial.json[0]`.
3. **`_scripts/_gen_variantes_ayudas_incentivos.py`** (nuevo): genera las 4 páginas `notas/20261201-propio-ayudas-incentivos-patagonia*.html` vía `actualizar_noticias.generar_paginas_og()` + `traducir_multiidioma.update_switcher_and_hreflang()` + `pool_variantes.pool_idioma()` (patrón de los informes anteriores, sin API).
4. **`autor-j-martineau.html`**: se insertó la nueva `firma-card` al inicio de la grilla "Informes firmados".
5. **`actualizar_sitemap()`**: regeneró `sitemap.xml` (quedó en 1374 notas + 26 páginas estáticas; las 4 variantes incluidas).
6. **Preview:** se abrió localmente `notas/...html` con `open`; Marto pidió el reframing a 2027 y dio OK.
7. **Commit + push** (`git push origin main`, sin token, regla de Marto).

## 4. Decisiones editoriales aplicadas

- Limpieza de `**` de Markdown sobrantes (ítems 7, 8, 16, 23, 27).
- Título sin el "(con links oficiales)" → *"La Patagonia también respira: ayudas e incentivos productivos vigentes en la región"*.
- **Ítem 23** (Digitaliza tu Almacén): se eliminó la cifra "superior a $92 millones" (inconsistente: 23 × hasta $3M = $69M máx). Se conservó lo verificable.
- **Links:** los dominios dados se hicieron clickeables con `https://`. Los 3 sin URL (Becas Newmont, Ley 19.640, FOGANEU) quedaron como texto plano — **no se inventaron URLs**.
- **Reframing a 2027 (pedido de Marto):** los ítems con convocatorias 2026 ya vencidas (1, 2, 3 becas PAE/YPF y 8 Río Negro) pasaron de citar la fecha pasada a *"convocatoria anual / próxima edición 2027"*, **sin fechas exactas inventadas** (aún no anunciadas). Cierre de nota: "vigentes o de convocatoria anual" (antes "durante 2026").
- Firma **J. Martineau**, tag `💰 Ayudas & Incentivos`, categoría `economia|produccion`, país `argentina|chile`.

## 5. Problemas encontrados y resolución

### 5.1 Repo local muy atrasado + `git reset --hard` bloqueado
- Al momento de commitear, el local estaba **59 commits detrás** de `origin/main` (Actions de vuelos/mareas/noticias/imágenes corren cada pocas horas).
- El remoto **no** había tocado `propios.json`, `propios_historial.json` ni `autor-j-martineau.html`, pero **sí** `sitemap.xml`.
- `git reset --hard origin/main` fue **denegado** por el classifier de permisos ("Irreversible Local Destruction").
- **Resolución segura:** `git stash push` → `git merge --ff-only origin/main` → `git stash pop`.
- Conflicto esperable solo en `sitemap.xml` (estado `UU`): se resolvió **regenerándolo** con `actualizar_sitemap()` sobre el estado ya actualizado, luego `git add sitemap.xml` y `git stash drop`.
- **Lección:** cumplir la regla de `feedback_workflow` (fetch + comparar con `origin/main` ANTES de editar) desde el inicio; esta vez se integró a posteriori.

### 5.2 Bug en `_scripts/traducir_multiidioma.py` (selector de idiomas sin estilo)
- Marto detectó que los botones de idioma salían **sin el estilo píldora** (igual al resto de informes).
- Causa: la guarda `if ".lang-switcher" not in html` era **demasiado amplia** — el bloque `gp-tap` del template ya referencia `.lang-switcher a::after`, así que la condición daba `False` y el `SWITCHER_CSS` (píldora) nunca se inyectaba. Afectaba a toda nota nueva multiidioma.
- **Fix aplicado:** chequear la regla real `"lang-switcher{display" not in html`.
- Se regeneraron las 4 páginas (borrar antes, porque `generar_paginas_og` tiene guard `os.path.exists` que no sobrescribe).

### 5.3 Imágenes en baja resolución
- Las 3 fotos venían en 539–738px (por debajo del estándar 1600px). Se upscalearon a 1200px (portada) / 1000px (cuerpo). Marto fue advertido y las aceptó igual → la portada quedará algo blanda en pantallas grandes. **Queda pendiente** reemplazar por versiones de mayor resolución si Marto las consigue.

## 6. Estado final

- `propios.json`: 7 activos, el nuevo en `[0]`.
- `propios_historial.json`: `[0]` = `20260824-propio-santa-cruz-construccion`.
- 4 páginas `notas/*.html` con switcher píldora + hreflang + `gp-lang-banner` + "También te puede interesar".
- `autor-j-martineau.html`: nueva card al inicio.
- `sitemap.xml`: incluye las 4 variantes.
- Working tree limpio salvo `GUIAS/` y `NOTICIERO_GP/` (carpetas locales de Marto, **ajenas a esta tarea**, no se committean).

## 7. Checklist para el auditor

- [ ] Verificar en vivo las 4 URLs (ES/EN/PT/ZH) y que el selector muestre estilo píldora (activo en verde).
- [ ] Verificar que `hreflang` apunte a las 4 variantes + `x-default` (zh usa `zh-Hans`).
- [ ] Confirmar que no quedan fechas de convocatorias 2026 vencidas en los ítems.
- [ ] Revisar links: varios son dominios genéricos (`argentina.gob.ar`, `sercotec.cl`, `corfo.cl`, `chileatiende.cl`) y 3 ítems no tienen URL — validar con Marto si quiere URLs exactas.
- [ ] Confirmar que el fix de `traducir_multiidioma.py` no produce doble inyección del CSS en notas que ya lo tenían (idempotencia por `lang-switcher{display`).
- [ ] Verificar rotación: `propios.json` con 7 activos y `propios_historial.json[0]` = santa-cruz.
- [ ] Evaluar reemplazo de las 3 fotos por versiones ≥1600px.
- [ ] Nota: existen stashes viejos `stash@{1..6}` preexistentes a esta sesión; no fueron tocados.

## 8. Reglas del sitio respetadas (verificación cruzada)

- Preview local + OK de Marto **antes** de publicar ([[feedback_preview_antes_de_publicar_informes]]) ✓
- Push `git push origin main`, sin token ([[feedback_workflow]]) ✓
- No inventar datos/cifras; conservar los de Marto ([[feedback_notas_fieles_a_la_fuente]]) ✓
- Rotación INFORMES: máx 7, el más viejo a historial ([[project_patagoniaglobal]]) ✓
- No imprimir fecha visible en la nota (solo `datePublished` en JSON-LD) ✓
- Sin fotos de políticos / sin marcas de agua (fotos genéricas de banco) ✓
